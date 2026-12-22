#!/usr/bin/env python3
"""Сборка сайта из _src/ в готовые index.html.

Каждая страница лежит в _src/pages/<путь>.html (вложенные папки через "__"):
  <!--meta {...} -->   title, description, og_title, og_description, scripts
  <!--ld {...} -->     JSON-LD страницы
  дальше тело страницы (<header>, <main>).
Общие части (head, меню, подвал, cookies) собираются здесь.

В теле можно ставить вставки:
  <!--@works N-->         сетка реальных примеров работ (N штук, без числа все)
  <!--@works ids=1,2-->   выбранные посты
  <!--@reviews N-->       отзывы из канала

Городские версии главной описаны в _build/cities.py, канал города задаётся в
_src/config.json (cities). Пока канал пустой, страница города не публикуется.

Запуск: python3 _build/build.py   (из корня репозитория)
"""
import glob, hashlib, html, json, os, re, datetime

import sys
sys.dont_write_bytecode = True
import cities, plan, predmety, raboty

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
SITE = 'https://xn----7sbeb3byaekfefme3j9b.xn--p1ai'
CURATOR = 'https://t.me/Revengefs'
# дата по Москве; SITE_DATE=2027-03-10 показывает, каким сайт будет в этот день
TODAY = os.environ.get('SITE_DATE') or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).date().isoformat()
SALE_END = '2026-12-31'  # после этой даты скидка уходит и из кода страниц
MONTHS = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь']


def ver(path):
    with open(os.path.join(ROOT, path.lstrip('/')), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def esc(s):
    return html.escape(s, quote=True)


CONFIG = json.load(open(os.path.join(SRC, 'config.json')))
works = json.load(open(os.path.join(SRC, 'works.json')))
reviews = json.load(open(os.path.join(SRC, 'reviews.json')))


def live_cities():
    return [k for k, v in CONFIG.get('cities', {}).items() if v.get('channel')]


def works_html(arg):
    arg = (arg or '').strip()
    items = works[::-1]
    if arg.startswith('ids='):
        ids = [int(x) for x in arg[4:].split(',')]
        items = [w for i in ids for w in works if w['id'] == i]
    elif arg:
        # по умолчанию показываем разные предметы, а не три одинаковых поста подряд
        seen, picked = set(), []
        for w in items:
            key = w['title']
            if key in seen: continue
            seen.add(key); picked.append(w)
        rest = [w for w in items if w not in picked]
        items = (picked + rest)[:int(arg)]
    out = ['<div class="works">']
    for w in items:
        f0 = w['files'][0]
        imgs = '|'.join(f['src'] for f in w['files'])
        y, m = int(w['date'][:4]), int(w['date'][5:7])
        n = f'<span class="n">{len(w["files"])} фото</span>' if len(w['files']) > 1 else ''
        out.append(
            f'<button type="button" class="work" data-title="{esc(w["title"])}" data-imgs="{imgs}" data-post="https://t.me/otziv_revenge/{w["id"]}">'
            f'<span class="pic"><img src="{f0["thumb"]}" alt="{esc(w["title"])}: {esc(w["desc"])}" loading="lazy" decoding="async" width="480" height="600"></span>{n}'
            f'<span class="cap"><b>{esc(w["title"])}</b><span>{esc(w["desc"])} · {MONTHS[m - 1]} {y}</span></span></button>')
    out.append('</div>')
    return '\n'.join(out)


def reviews_html(arg):
    arg = (arg or '').strip()
    if arg.startswith('ids='):
        items = [r for i in arg[4:].split(',') for r in reviews if r['id'] == int(i)]
    else:
        items = reviews[:int(arg)] if arg else reviews
    out = ['<div class="reviews">']
    for r in items:
        y, m = int(r['date'][:4]), int(r['date'][5:7])
        out.append(f'<figure class="rv"><blockquote>{esc(r["text"])}</blockquote><figcaption><time datetime="{r["date"]}">{MONTHS[m - 1]} {y}</time>'
                   f'<a href="https://t.me/otziv_revenge/{r["id"]}" target="_blank" rel="noopener">в канале ↗</a></figcaption></figure>')
    out.append('</div>')
    return '\n'.join(out)


def expand(body):
    body = body.replace('<!--@plan-->\n', plan.cards(TODAY) if CONFIG.get('plan') else '')
    if TODAY > SALE_END:
        body = re.sub(r'<span class="ny-badge sale-pct">[^<]*</span>', '', body)
        body = re.sub(r'<span class="sale-line">.*?</span>\.</span>', '', body)
        body = re.sub(r'\s*<div class="calc-ny">.*?</div>', '', body)
    body = re.sub(r'<!--@raboty (\w+)-->\n', lambda m: raboty.links(m.group(1)) if CONFIG.get('raboty') else '', body)
    body = re.sub(r'<!--@qform ([\w-]+)-->', lambda m: qform(m.group(1)), body)
    body = re.sub(r'<!--@works ?([^>]*?)-->', lambda m: works_html(m.group(1)), body)
    body = body.replace('<header class="page-hero">', '<header class="page-hero" data-snow="0.6">')
    body = re.sub(r'<!--@reviews ?([^>]*?)-->', lambda m: reviews_html(m.group(1)), body)
    return body


TYPES = ['Курсовая', 'Индивидуальный проект', 'Отчёт по практике', 'Диплом / ВКР', 'Реферат', 'Другое']
DEADLINES = ['Сегодня', 'Завтра', 'В течение недели', 'Позже']


MESSENGERS = [('Telegram', '@ник или номер телефона'), ('WhatsApp', '+7 900 000-00-00'), ('ВКонтакте', 'Ссылка на страницу, например vk.com/id123'), ('MAX', '+7 900 000-00-00'), ('Звонок', '+7 900 000-00-00')]


def qform(uid, typ='Курсовая', subject=''):
    """Короткая заявка: тип, предмет, срок, контакт.
    Если в _src/config.json задан lead_endpoint, заявка уходит владельцу (бот в Telegram),
    иначе открывается чат с куратором с готовым текстом."""
    t = ''.join(f'<button type="button" class="chip{" on" if x == typ else ""}" data-v="{esc(x)}">{esc(x)}</button>' for x in TYPES)
    d = ''.join(f'<button type="button" class="chip" data-v="{esc(x)}">{esc(x)}</button>' for x in DEADLINES)
    m = ''.join(f'<button type="button" class="chip{" on" if i == 0 else ""}" data-v="{esc(x)}" data-ph="{esc(ph)}">{esc(x)}</button>' for i, (x, ph) in enumerate(MESSENGERS))
    return f'''<form class="qform" data-qform novalidate>
  <fieldset class="qf-row"><legend>Что нужно</legend><div class="chips" data-group="type">{t}</div></fieldset>
  <div class="inp"><input id="{uid}-s" name="subject" value="{esc(subject)}" placeholder="Экономика, тема про себестоимость" autocomplete="off"><label for="{uid}-s">Предмет и тема</label></div>
  <fieldset class="qf-row"><legend>Когда сдавать</legend><div class="chips" data-group="deadline">{d}</div><p class="qf-err" id="{uid}-de">Выберите срок, чтобы куратор сразу назвал цену</p></fieldset>
  <div class="inp"><input id="{uid}-c" name="comment" placeholder="Объём, антиплагиат, презентация, речь" autocomplete="off"><label for="{uid}-c">Что ещё важно <small>(можно пропустить)</small></label></div>
  <fieldset class="qf-row qf-contact"><legend>Где вам удобнее ответить</legend><div class="chips" data-group="messenger">{m}</div></fieldset>
  <div class="inp qf-contact"><input id="{uid}-k" name="contact" placeholder="@ник или номер телефона" autocomplete="tel" inputmode="text" aria-describedby="{uid}-ke"><label for="{uid}-k">Ваш контакт</label><p class="qf-err" id="{uid}-ke">Укажите ник или номер телефона, иначе куратор не сможет ответить</p></div>
  <input class="qf-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
  <button class="btn btn-primary qf-send" type="submit"><span class="qf-lead">Отправить заявку</span><span class="qf-busy">Отправляем…</span><span class="qf-tg">Отправить куратору в Telegram</span></button>
  <p class="agree qf-lead">Куратор напишет вам в выбранный мессенджер, обычно за 10–30 минут, даже ночью. Нажимая кнопку, вы соглашаетесь на обработку контакта по <a href="/politika/">политике конфиденциальности</a>.</p>
  <p class="agree qf-tg">Откроется Telegram с готовым текстом заявки, останется нажать «Отправить» и приложить методичку. Отвечаем за 10–30 минут, даже ночью.</p>
  <div class="qf-fail" role="alert" hidden><b>Заявка не отправилась</b><p>Связь с сервером прервалась. Отправьте ту же заявку куратору в Telegram, текст уже готов.</p><a class="btn btn-primary btn-sm" data-tg href="{CURATOR}" target="_blank" rel="noopener">Открыть Telegram с заявкой</a></div>
  <div class="qf-ok" role="status"><div>
    <div class="qf-lead"><div class="ok-ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div><b>Ваша заявка передана куратору</b><p>Ожидайте скорого ответа: куратор напишет вам <span data-where></span>, обычно за 10–30 минут. Подготовьте методичку, её попросят первой.</p></div>
    <div class="qf-tg"><b>Telegram открывается</b><p>Текст заявки уже скопирован. Если чат не открылся, напишите <a href="{CURATOR}" target="_blank" rel="noopener">@Revengefs</a> и вставьте текст.</p></div>
    <button type="button" class="btn btn-line btn-sm" data-again>Новая заявка</button></div></div>
</form>'''


def quick_section(meta):
    return f'''<section class="quick" id="zayavka">
  <div class="wrap">
    <div class="quick-box">
      <div class="quick-text">
        <h2>Заявка за минуту</h2>
        <p>Выберите тип работы и срок, напишите предмет и как с вами связаться. Куратор посчитает цену и ответит, обычно за 10–30 минут.</p>
        <p class="quick-alt">Удобнее написать самому? <a href="{CURATOR}" target="_blank" rel="noopener">@Revengefs</a></p>
      </div>
      {qform('qp', meta.get('order_type', 'Курсовая'), meta.get('order_subject', ''))}
    </div>
  </div>
</section>'''


def sheet(meta):
    return f'''<div class="sheet" id="qsheet" role="dialog" aria-modal="true" aria-labelledby="qsheet-h" hidden>
  <div class="sheet-panel">
    <div class="sheet-head"><b id="qsheet-h">Быстрая заявка</b><button type="button" class="sheet-x" data-close aria-label="Закрыть">✕</button></div>
    {qform('qs', meta.get('order_type', 'Курсовая'), meta.get('order_subject', ''))}
  </div>
</div>'''


PROMO = '' if TODAY > SALE_END else '<b class="sale-pct">−50%</b><span><span class="hide-s">Новогодняя скидка </span>на все работы</span><span data-left class="hide-s"></span>'


def nav(home):
    p = '' if home else '/'
    links = [('prices', 'Цены'), ('works', 'Примеры'), ('reviews', 'Отзывы'), ('how', 'Как заказать'), ('faq', 'Вопросы')]
    top = ''.join(f'<a href="{p}#{a}">{t}</a>' for a, t in links)
    mob = ''.join(f'<a href="{p}#{a}">{t}</a>' for a, t in [('prices', 'Цены'), ('calc', 'Калькулятор'), ('works', 'Примеры работ'), ('reviews', 'Отзывы'), ('how', 'Как заказать'), ('guarantee', 'Гарантии'), ('faq', 'Вопросы')])
    if not home:
        top = top.replace(f'<a href="/#faq">Вопросы</a>', '<a href="/stati/">Статьи</a>')
        mob += '<a href="/stati/">Статьи</a>'
    solid = '' if home else ' solid" data-solid="1'
    return f'''<a class="skip" href="#main">К содержанию</a>
<div class="promo" id="promo" role="region" aria-label="Объявление">{PROMO}<a href="{CURATOR}" target="_blank" rel="noopener">Написать куратору</a></div>
<nav class="nav{solid}" id="nav">
  <div class="wrap">
    <a href="{'#top' if home else '/'}" class="logo">Fast<i>Kursach</i><small>курсовые, дипломы и&nbsp;отчёты</small></a>
    <div class="nav-links">{top}</div>
    <div class="nav-right">
      <a href="{CURATOR}" target="_blank" rel="noopener" class="btn btn-line btn-sm nav-tg"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M21.4 4.3 18.3 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.3.3-.5.5-1 .5l.3-4.7 8.6-7.8c.4-.3-.1-.5-.6-.2L6.5 13 2 11.6c-1-.3-1-1 .2-1.5l17.8-6.9c.8-.3 1.6.2 1.4 1.1z"/></svg>Telegram</a>
      <a href="#zayavka" class="btn btn-primary btn-sm" data-quick>Оставить заявку</a>
      <button class="burger" id="burger" type="button" aria-label="Открыть меню" aria-expanded="false" aria-controls="mmenu"><span></span><span></span></button>
    </div>
  </div>
  <div class="mmenu" id="mmenu"><div class="wrap">{mob}<a href="#zayavka" class="btn btn-primary" data-quick>Оставить заявку</a><a href="{CURATOR}" target="_blank" rel="noopener" class="btn btn-line">Написать в Telegram</a></div></div>
</nav>'''


FOOTER = '''<footer>
  <div class="wrap">
    <div class="foot">
      <div>
        <div class="logo">Fast<i>Kursach</i></div>
        <p>Курсовые, ИП, дипломы и отчёты по практике для студентов колледжей и вузов.</p>
        <p class="foot-h">Услуги</p>
        <nav class="services" aria-label="Услуги">
          <a href="/kursovaya-rabota/">Курсовая работа</a>
          <a href="/individualnyy-proekt/">Индивидуальный проект</a>
          <a href="/otchet-po-praktike/">Отчёт по практике</a>
          <a href="/kursovaya-srochno/">Курсовая срочно</a>
          <a href="/proekt-bgk/">Проект для БГК</a>
          <a href="/diplom-vkr/">Купить дипломную работу (ВКР)</a>
          <a href="/referat/">Реферат и доклад</a>
          <a href="/prezentaciya/">Презентация и речь</a>
          <a href="/kontrolnaya-rabota/">Контрольная и эссе</a>
          <a href="/kursovaya-biysk/">Курсовая в Бийске</a>
          <!--@cities-->
          <a href="/primery-rabot/">Примеры работ</a>
        </nav>
        <p class="foot-h">Курсовые по предметам</p>
        <nav class="services" aria-label="Курсовые по предметам">
          <a href="/kursovaya-po-menedzhmentu/">Менеджмент</a>
          <a href="/kursovaya-po-ekonomike/">Экономика</a>
          <a href="/kursovaya-po-buhuchetu/">Бухучёт</a>
          <a href="/kursovaya-po-pravu/">Право</a>
          <a href="/kursovaya-po-pedagogike/">Педагогика</a>
          <a href="/kursovaya-po-psihologii/">Психология</a>
          <a href="/kursovaya-po-informatike/">Информатика</a>
          <a href="/kursovaya-po-tehnologii/">Технология</a>
          <a href="/kursovaya-po-marketingu/">Маркетинг</a>
          <a href="/kursovaya-po-sestrinskomu-delu/">Сестринское дело</a>
          <a href="/predmety/">Все предметы</a>
        </nav>
        <p class="foot-h">Статьи</p>
        <nav class="services" aria-label="Статьи">
          <a href="/stati/kak-oformit-kursovuyu-po-gost/">Оформление курсовой по ГОСТ</a>
          <a href="/stati/struktura-individualnogo-proekta/">Структура индивидуального проекта</a>
          <a href="/stati/kak-napisat-vvedenie-k-kursovoy/">Как написать введение</a>
        </nav>
      </div>
      <div class="links">
        <a href="https://t.me/fast_kursach" target="_blank" rel="noopener">Канал</a>
        <a href="https://t.me/Revengefs" target="_blank" rel="noopener">Куратор</a>
        <a href="https://t.me/otziv_revenge" target="_blank" rel="noopener">Отзывы</a>
        <a href="https://t.me/primer_ip" target="_blank" rel="noopener">Пример ИП</a>
        <a href="https://t.me/shpory_studenta_fk" target="_blank" rel="noopener">Шпаргалки</a>
        <a href="https://t.me/Maksimkaa_4K" target="_blank" rel="noopener">Реклама</a>
        <a href="/usloviya/">Условия работы</a>
        <a href="/politika/">Политика конфиденциальности</a>
      </div>
    </div>
    <p class="fine">Работы предоставляются как образец для самостоятельной подготовки. Решение об использовании материала и соблюдение правил учебного заведения остаются за заказчиком. © 2026 Fast Kursach</p>
  </div>
</footer>'''.replace('© 2026', '© ' + TODAY[:4])

COOKIE = '''<div class="cookie" id="cookie" role="region" aria-label="Уведомление о cookies"><span>Сайт использует cookies и Яндекс Метрику. <a href="/politika/">Подробнее</a></span><br><button class="btn btn-paper btn-sm" type="button">Понятно</button></div>'''

METRIKA = '''<script>
(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id=114808650','ym');
ym(114808650,'init',{ssr:true,webvisor:true,clickmap:true,ecommerce:"dataLayer",referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true});
</script>'''


def page(meta, ld, body):
    home = meta['path'] == '/' or bool(meta.get('city'))
    city = f' data-city="{esc(meta["city"])}"' if meta.get('city') else ''
    channel = meta.get('channel')
    foot = FOOTER.replace('<!--@cities-->', ''.join(f'<a href="/{k}/">{cities.CITIES[k]["link"]}</a>' for k in live_cities()))
    if channel: foot = foot.replace('https://t.me/fast_kursach', channel)
    url = SITE + meta['path']
    css = f'/assets/css/site.css?v={ver("/assets/css/site.css")}'
    scripts = [f'/assets/js/site.js?v={ver("/assets/js/site.js")}'] + [f'{s}?v={ver(s)}' for s in meta.get('scripts', [])]
    pre = meta.get('preload', '')
    title = meta['title']
    if len(title) > 70: title = title.replace(' | Курсовая-быстро.рф', '')  # длинный заголовок поиск обрежет
    noindex = '<meta name="robots" content="noindex">\n' if meta.get('noindex') else ''
    return f'''<!doctype html>
<html lang="ru"{(' data-lead="' + esc(CONFIG['lead_endpoint']) + '"') if CONFIG.get('lead_endpoint') else ''}{city}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta['description'])}">
{noindex}<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/favicon-120.png" type="image/png" sizes="120x120">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=2">
<link rel="canonical" href="{url}">
<meta name="yandex-verification" content="3bacea001df103de">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Курсовая-быстро.рф">
<meta property="og:locale" content="ru_RU">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(meta.get('og_title') or meta['title'])}">
<meta property="og:description" content="{esc(meta.get('og_description') or meta['description'])}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/onest-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/oswald-cyrillic-700-normal.woff2" as="font" type="font/woff2" crossorigin>
{pre}<link rel="stylesheet" href="{css}">
{METRIKA}
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<noscript><div><img src="https://mc.yandex.ru/watch/114808650" style="position:absolute; left:-9999px;" alt=""></div></noscript>
{nav(home)}
{expand(body).strip().replace('<main', '<main id="main" tabindex="-1"', 1).replace('</main>', ('' if home or meta.get('no_quick') else quick_section(meta) + chr(10)) + '</main>')}
{foot}
{sheet(meta)}
<div class="mob-bar" id="mobBar" role="region" aria-label="Быстрый заказ"><a href="#zayavka" class="btn btn-primary" data-quick>Оставить заявку</a><a href="{CURATOR}" target="_blank" rel="noopener" class="btn btn-line mob-tg" aria-label="Написать куратору в Telegram"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M21.9 4.3 18.7 19.4c-.2 1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.3-5 9.2-8.3c.4-.4-.1-.6-.6-.2L6.1 13 1.2 11.5c-1-.3-1.1-1 .2-1.5L20.6 2.6c.9-.3 1.7.2 1.3 1.7z"/></svg></a></div>
{COOKIE}
{''.join(f'<script src="{s}" defer></script>' for s in scripts)}
</body>
</html>
'''


def read_src(path):
    y, m = int(TODAY[:4]), int(TODAY[5:7])
    # учебный год переключается в июле, «в 2026 году» из заголовка про ГОСТ уходит вместе с годом
    s = open(path).read().replace('{{учебный год}}', f'{y}–{y + 1}' if m >= 7 else f'{y - 1}–{y}').replace('{{в 2026 году}}', ' в 2026 году' if y == 2026 else '')
    meta = json.loads(re.search(r'<!--meta\n(.*?)\n-->', s, re.S).group(1))
    ld = re.search(r'<!--ld\n(.*?)\n-->', s, re.S).group(1)
    json.loads(ld)  # проверка, что JSON-LD не сломан
    body = s[s.index('-->', s.index('<!--ld')) + 3:]
    return meta, ld, body


def main():
    lm_path = os.path.join(SRC, 'lastmod.json')
    lastmod = json.load(open(lm_path)) if os.path.exists(lm_path) else {}
    urls = []
    pages = [read_src(p) for p in sorted(glob.glob(os.path.join(SRC, 'pages', '*.html')))]
    base = next(p for p in pages if p[0]['path'] == '/')
    pages += [cities.build(k, CONFIG['cities'][k]['channel'], *base) for k in live_cities()]
    pages += predmety.pages()
    if CONFIG.get('raboty'): pages += raboty.pages()
    if CONFIG.get('plan'): pages += plan.pages(TODAY)
    for meta, ld, body in pages:
        out = page(meta, ld, body)
        rel = meta['path'].strip('/')
        dst = os.path.join(ROOT, rel, 'index.html') if rel else os.path.join(ROOT, 'index.html')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        # дата в sitemap меняется только когда меняется текст страницы
        h = hashlib.md5((json.dumps(meta, sort_keys=True) + ld + expand(body)).encode()).hexdigest()
        rec = lastmod.get(meta['path'])
        if not rec or rec['hash'] != h:
            lastmod[meta['path']] = rec = {'hash': h, 'date': TODAY}
        with open(dst, 'w') as f:
            f.write(out)
        if not meta.get('noindex'):
            urls.append((meta['path'], rec['date'], meta.get('priority', '0.7')))
    json.dump(lastmod, open(lm_path, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    urls.sort(key=lambda u: (-float(u[2]), u[0]))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f'  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>' for p, d, pr in urls]
    sm.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
    print(f'собрано страниц: {len(urls)}')


if __name__ == '__main__':
    main()
