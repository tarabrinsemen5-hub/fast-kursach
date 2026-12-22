"""Городские версии главной страницы.

Берём готовую главную (_src/pages/index.html) и меняем в ней то, что зависит от города:
заголовки, канал, блок про город и часть вопросов. Цены, скидка, примеры и отзывы общие.
Если текст главной изменился и замена не нашлась, сборка остановится с ошибкой.
"""
import copy, json, re

BASE_CHANNEL = r'fast_kursach(?!\w)'  # общий канал, но не fast_kursach_nsk

NSK_BLOCK = '''<section id="city" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head">
      <h2>Для студентов Новосибирска</h2>
      <p>Работаем дистанционно: ехать никуда не нужно, всё решается в переписке, готовый файл приходит туда же.</p>
    </div>
    <div class="terms">
      <div class="term-item"><h3>Вузы</h3><p>НГУ, НГТУ НЭТИ, НГУЭУ, СГУПС, СибГУТИ, НГПУ, Сибстрин, СГУГиТ, НГАУ, НГМУ. Вашего нет в списке? Всё равно пишите.</p></div>
      <div class="term-item"><h3>Колледжи и техникумы</h3><p>Индивидуальные проекты для первого курса, курсовые, отчёты по учебной и производственной практике.</p></div>
      <div class="term-item"><h3>Требования кафедры</h3><p>Даже в одном вузе кафедры оформляют работы по-разному. Пришлите свою методичку, и мы сделаем по ней.</p></div>
      <div class="term-item"><h3>Срок по местному времени</h3><p>Указывайте день и час сдачи по Новосибирску. Город куратор увидит в заявке.</p></div>
    </div>
    <p class="also">Мы независимый сервис и не связаны с администрацией учебных заведений.</p>
  </div>
</section>

'''

NSK_FAQ = [
    ('Нужно ли встречаться в Новосибирске?',
     'Нет. Тему, методичку и готовую работу передаём в переписке, оплата тоже дистанционная. Встречаться и куда-то ехать не нужно.'),
    ('Мой вуз или колледж вам подойдёт?',
     'Да, подойдёт любой в Новосибирске и области. Нам важна методичка: пришлите её файлом, и куратор скажет цену и срок.'),
]

CITIES = {
    'novosibirsk': {
        'name': 'Новосибирск',
        'link': 'Курсовая в Новосибирске',
        'meta': {
            'title': 'Курсовая на заказ в Новосибирске от 2000 ₽, срочно от 3 часов | Курсовая-быстро.рф',
            'description': 'Курсовые, индивидуальные проекты, отчёты по практике и дипломы на заказ для студентов вузов и колледжей Новосибирска. По вашей методичке, от 3 часов, предоплата 30%.',
            'og_title': 'Курсовая на заказ в Новосибирске от 2000 ₽',
            'og_description': 'Для вузов и колледжей Новосибирска: по вашей методичке, от 3 часов, предоплата 30%, гарантия до защиты.',
            'priority': '0.9',
        },
        # цена на главной -> цена в городе
        'prices': {'1000': '1500', '1500': '2000', '2500': '3500'},
        'block': NSK_BLOCK,
        'faq': NSK_FAQ,
        'text': [
            ('Считаем по минимальным ценам из канала.', 'Считаем по минимальным ценам для Новосибирска.'),
            ('Курсовая работа на заказ от 2000 ₽ для колледжа и вуза, срок от 3 часов', 'Курсовая работа на заказ в Новосибирске от 2000 ₽, срок от 3 часов'),
            ('Цены не поменялись, а качество улучшилось', 'Цены на работы в Новосибирске'),
            ('для студентов любых колледжей, вузов и университетов. Итог', 'для студентов вузов, колледжей и техникумов Новосибирска. Итог'),
            (' · <a href="/proekt-bgk/"><b>проект для студентов БГК</b></a>', ''),
            ('Сверху свежие. Каждый отзыв', 'Сверху свежие. Канал с отзывами общий для всех городов. Каждый отзыв'),
            ('Условия из закреплённых постов канала @fast_kursach. Полностью,', 'Условия одинаковые для всех городов. Полностью,'),
            ('Не переводите деньги людям, которых нет в закреплённых постах канала <a href="https://t.me/fast_kursach" target="_blank" rel="noopener">@fast_kursach</a>.',
             'Наш канал для Новосибирска: <a href="{url}" target="_blank" rel="noopener">{label}</a>.'),
            ('<a href="https://t.me/fast_kursach" target="_blank" rel="noopener">@fast_kursach <small>канал</small></a>',
             '<a href="{url}" target="_blank" rel="noopener">{label} <small>канал для Новосибирска</small></a>'),
        ],
    },
}


def _reprice(s, table):
    """Меняет цены главной на цены города за один проход, чтобы 1000 -> 1500 не стало 2000."""
    def one(m):
        if m[2] not in table:
            raise SystemExit(f'город: для цены {m[2]} на главной не задана цена города')
        return m[1] + table[m[2]]
    s = re.sub(r'((?:от|От) |"price": "|data-price=")(\d{4})(?=[ "])', one, s)
    # калькулятор до запуска скрипта: курсовая и 30% от неё
    base = int(re.search(r'class="chip on" type="button" data-price="(\d+)"', s)[1]) if 'id="price"' in s else 0
    s = re.sub(r'(id="price">от )[\d ]+(?= ₽)', lambda m: m[1] + f'{base:,}'.replace(',', ' '), s)
    return re.sub(r'(id="pre">от )[\d ]+(?= ₽)', lambda m: m[1] + str(round(base * .3)), s)


def build(key, channel, meta, ld, body):
    c = CITIES[key]
    nick = channel.rstrip('/').split('/')[-1]
    # у закрытого канала вместо ника приглашение вида t.me/+abc
    label = 'Telegram-канал' if nick.startswith('+') or 'joinchat' in channel else '@' + nick

    def swap(s, old, new):
        if s.count(old) != 1:
            raise SystemExit(f'{key}: на главной не нашлось ровно одно место для замены: {old[:60]}')
        return s.replace(old, new)

    if c.get('prices'):
        body, ld = _reprice(body, c['prices']), _reprice(ld, c['prices'])
    for old, new in c['text']:
        body = swap(body, old, new.replace('{url}', channel).replace('{label}', label))
    body = swap(body, '<section id="calc"', c['block'] + '<section id="calc"')
    qa = ''.join(f'      <div class="qa"><button type="button">{q}<span class="pm">+</span></button><div class="ans"><div><p>{a}</p></div></div></div>\n' for q, a in c['faq'])
    body = swap(body, '    <div class="faq">\n', '    <div class="faq">\n' + qa)
    if re.search(BASE_CHANNEL, body):
        raise SystemExit(f'{key}: в тексте осталась ссылка на общий канал')

    m = copy.deepcopy(meta)
    m.update(c['meta'], path=f'/{key}/', city=c['name'], channel=channel)

    g = json.loads(ld)
    for node in g['@graph']:
        if node['@type'] == 'Organization':
            node['sameAs'].append(channel)
        elif node['@type'] == 'Service':
            node['name'] = 'Курсовая работа на заказ в городе ' + c['name']
            node['areaServed'] = {'@type': 'City', 'name': c['name']}
        elif node['@type'] == 'FAQPage':
            node['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in c['faq']] + node['mainEntity']
    return m, json.dumps(g, ensure_ascii=False, indent=1), body
