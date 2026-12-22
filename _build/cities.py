"""Страницы городов со своим текстом.

С главной берём только то, что обязано совпадать: шапку с ценами и калькулятор.
Остальное написано для города отдельно, чтобы поиск не считал страницу копией главной.
Цены подставляются из шапки главной: {ип} {кр} {оп} {вкр}.
"""
import copy, json, re

BASE_CHANNEL = r'fast_kursach(?!\w)'  # общий канал, но не fast_kursach_nsk


def _row(abbr, order, h, p, term, price):
    return f"""      <a href="#order" class="row" data-order="{order}">
        <span class="abbr">{abbr}</span>
        <div><h3>{h}<span class="ny-badge sale-pct">−50%</span></h3><p>{p}</p></div>
        <span class="term">{term}</span>
        <span class="cost">от {price} <small>₽</small></span>
        <span class="arr" aria-hidden="true">→</span>
      </a>
"""


NSK_MAIN = """<main>
<section id="prices">
  <div class="wrap">
    <div class="sec-head">
      <h2>Цены для Новосибирска</h2>
      <p>Мы начали работать в Новосибирске недавно, а учебные работы пишем уже три года. Ниже минимальные цены. Свою вы узнаете от куратора до предоплаты, и потом она не вырастет.</p>
    </div>
    <div class="pricelist">
""" + _row('КР', 'Курсовая работа', 'Курсовая', 'С расчётами, чертежом или анализом организации, как того требует ваша кафедра.', 'до 2 дней', '{кр}') \
 + _row('ВКР', 'Диплом / ВКР', 'Диплом', 'Сумма зависит от объёма и расчётов. Дату записываем в переписке до предоплаты.', 'по договорённости', '{вкр}') \
 + _row('ОП', 'Отчёт по практике', 'Практика', 'Отчёт под место, где вы были, и программу практики.', 'до 2 дней', '{оп}') \
 + _row('ИП', 'Индивидуальный проект', 'Проект для первого курса и школы', 'Письменная часть, продукт и подготовка к защите.', 'до 2 дней', '{ип}') + """    </div>
    <p class="also">Нужен реферат, контрольная или слайды? Напишите, посчитаем отдельно.<span class="sale-line"> <span class="sale-end">До 25 декабря</span> на все работы скидка <span class="sale-num">50%</span>.</span></p>
  </div>
</section>

<section id="city">
  <div class="wrap">
    <div class="sec-head">
      <h2>Где вы учитесь</h2>
      <p>Курсовая в техническом вузе и курсовая в медицинском похожи только титульным листом. Найдите своё место и откройте страницу предмета: там темы и список того, что прислать куратору.</p>
    </div>
    <div class="terms">
      <div class="term-item"><h3>НГТУ НЭТИ</h3><p>Расчётная часть, схемы, программный код. Смотрите <a href="/kursovaya-po-elektrosnabzheniyu/">электроснабжение</a>, <a href="/kursovaya-po-informatike/">программирование</a> и <a href="/kursovaya-po-metrologii/">метрологию</a>.</p></div>
      <div class="term-item"><h3>Сибстрин</h3><p>Здесь многое решают исходные данные: район строительства, размеры, материалы. Есть страницы про <a href="/kursovaya-po-stroitelstvu/">курсовую</a> и <a href="/diplom-po-stroitelstvu/">диплом по строительству</a>.</p></div>
      <div class="term-item"><h3>СГУПС</h3><p>Перевозки, склад, экономика транспорта. Ближе всего <a href="/kursovaya-po-logistike/">логистика</a>.</p></div>
      <div class="term-item"><h3>СибГУТИ</h3><p>Сети, <a href="/kursovaya-po-bazam-dannyh/">базы данных</a>, <a href="/kursovaya-po-informacionnoy-bezopasnosti/">защита информации</a>. Сразу напишите, на каком языке и в какой программе сдаёте.</p></div>
      <div class="term-item"><h3>НГУЭУ</h3><p><a href="/kursovaya-po-ekonomike/">Экономика</a>, <a href="/kursovaya-po-buhuchetu/">бухучёт</a>, <a href="/kursovaya-po-upravleniyu-personalom/">персонал</a>. Почти всегда нужна реальная организация с отчётностью за несколько лет.</p></div>
      <div class="term-item"><h3>НГПУ</h3><p>Конспекты занятий, методики, опыт на базе практики: <a href="/kursovaya-po-pedagogike/">педагогика</a>, <a href="/kursovaya-po-psihologii/">психология</a>, <a href="/kursovaya-po-logopedii/">логопедия</a>.</p></div>
      <div class="term-item"><h3>НГАУ</h3><p>Технологические карты и расчёт агрегатов мы делаем, фото таких работ есть ниже. Подробнее на странице <a href="/kursovaya-po-agronomii/">агрономии</a>.</p></div>
      <div class="term-item"><h3>СГУГиТ</h3><p>Участки, межевание, кадастровая стоимость. Вам сюда: <a href="/kursovaya-po-zemleustroystvu/">землеустройство и кадастры</a>.</p></div>
      <div class="term-item"><h3>НГУ, НГМУ и другие</h3><p>Тему лучше сначала показать куратору. Если предмет не наш, он так и скажет, деньги до этого не нужны.</p></div>
      <div class="term-item"><h3>Колледжи и техникумы</h3><p>Чаще всего просят проект на первом курсе, потом <a href="/kursovaya-po-avtomobilyam/">автомобили</a>, <a href="/kursovaya-po-povarskomu-delu/">поварское дело</a>, <a href="/kursovaya-po-sestrinskomu-delu/">сестринское дело</a> и отчёты с практики.</p></div>
    </div>
    <p class="also">Остальные дисциплины собраны в <a href="/predmety/"><b>списке предметов</b></a>. Мы независимый сервис, с вузами и колледжами города не связаны.</p>
  </div>
</section>

<section id="local">
  <div class="wrap prose">
    <h2>Темы на новосибирском материале</h2>
    <p>Если кафедра разрешает выбирать, берите объект в своём городе. До него можно доехать, сфотографировать, посчитать людей в очереди. И на защите проще отвечать про то, что видели сами. Несколько вариантов:</p>
    <ul>
      <li>Логистика: доставка между правым и левым берегом Оби, сравнение двух маршрутов по времени и топливу.</li>
      <li>Маркетинг: чем отличаются вывески и акции кофеен у метро «Площадь Ленина» и в Академгородке.</li>
      <li>Менеджмент: очередь в столовой вашего вуза, замеры в перерыв и предложение по расстановке касс.</li>
      <li>Экология: состояние берега Обского моря у городского пляжа.</li>
      <li>Строительство: теплопотери жилого дома при новосибирской зиме.</li>
    </ul>
    <h3>Откуда взять цифры и книги</h3>
    <p>Показатели по области публикует <a href="https://54.rosstat.gov.ru/" target="_blank" rel="noopener">Новосибирскстат</a>: население, зарплаты, торговля, число организаций. Отчётность конкретной фирмы ищите в сервисе ГИР БО налоговой службы. А за книгами и диссертациями можно сходить в <a href="https://www.spsl.nsc.ru/" target="_blank" rel="noopener">ГПНТБ СО РАН</a> на Восход, 15. Условия записи посмотрите на сайте библиотеки.</p>
  </div>
</section>

<!--calc-->
<section id="works">
  <div class="wrap">
    <div class="sec-head">
      <h2>Как выглядят наши работы</h2>
      <p>Снимки из нашего общего канала, в Новосибирске мы только начинаем. Имена и учебные заведения на снимках закрыты. Нажмите на фото, откроются остальные листы.</p>
    </div>
    <!--@works ids=51,36,54,42-->
    <p class="works-note">Ещё фото лежат в разделе <a href="/primery-rabot/">«Примеры работ»</a>.</p>
  </div>
</section>

<section id="reviews">
  <div class="wrap">
    <div class="sec-head">
      <h2>Что пишут после сдачи</h2>
      <p>Канал с отзывами у нас один на все города. Слова клиентов не правим, у каждого отзыва есть ссылка на оригинал.</p>
    </div>
    <!--@reviews ids=24,19,47,25-->
    <a class="all-rv" href="https://t.me/otziv_revenge" target="_blank" rel="noopener">Открыть канал с отзывами <span aria-hidden="true">→</span></a>
  </div>
</section>

<section id="how">
  <div class="wrap">
    <div class="sec-head">
      <h2>Заказ без встреч</h2>
      <p>Ехать никуда не надо. От задания до готового файла всё проходит в переписке.</p>
    </div>
    <div class="steps">
      <div class="step"><div class="step-num">шаг 1</div><h3>Пишете, что задали</h3><p>Предмет, тема, дата. Методичку можно сфотографировать, если файла нет.</p></div>
      <div class="step"><div class="step-num">шаг 2</div><h3>Договариваемся</h3><p>Куратор называет сумму и день. Подходит, тогда переводите 30%.</p></div>
      <div class="step"><div class="step-num">шаг 3</div><h3>Мы пишем</h3><p>Попросите план или первую главу заранее, чтобы показать преподавателю.</p></div>
      <div class="step"><div class="step-num">шаг 4</div><h3>Смотрите и доплачиваете</h3><p>Остальные 70% после того, как открыли файл и всё проверили.</p></div>
    </div>
    <div class="template">
      <div>
        <h3>Называйте время по Новосибирску</h3>
        <p>Разница с Москвой четыре часа, и «к утру» у всех разное. Пишите прямо: сдаю в четверг в 10:15 по Новосибирску. Со срочной работой считайте от трёх часов: договорились в 9:00, значит, раньше полудня файла не будет.</p>
        <button class="btn btn-line btn-sm" id="copyTpl" type="button">Скопировать образец</button>
      </div>
<pre id="tpl">Город: Новосибирск
Вуз или колледж, курс:
Что нужно и тема:
Сдаю (день и час по Новосибирску):
Сколько страниц:
Какой процент оригинальности:
Методичка: приложу / нет</pre>
    </div>
  </div>
</section>

<section id="guarantee">
  <div class="wrap prose">
    <h2>На что можно рассчитывать</h2>
    <p>Замечания преподавателя по исходному заданию правим бесплатно вплоть до защиты, но не дольше 30 дней после сдачи. Не успели к сроку по своей вине? Вернём предоплату или сделаем скидку, решать вам. Оценку не обещаем, её ставит преподаватель. Возврат и отмена расписаны в <a href="/usloviya/">условиях</a>, они одинаковые для всех городов.</p>
    <p>Реквизиты присылает куратор <a href="https://t.me/Revengefs" target="_blank" rel="noopener">@Revengefs</a>. Канал для Новосибирска один: <a href="{url}" target="_blank" rel="noopener">{label}</a>. Если деньги просит кто-то с похожим ником, сначала напишите куратору.</p>
  </div>
</section>

<section id="faq">
  <div class="wrap">
    <div class="sec-head"><h2>Спрашивают из Новосибирска</h2></div>
    <div class="faq">
<!--faq-->    </div>
  </div>
</section>

<section id="order"><span id="zayavka"></span>
  <div class="wrap">
    <div class="order">
      <div>
        <h2>Заявка из Новосибирска</h2>
        <p class="lead">Город подставится сам, указывать его не нужно. Ответим за 10–30 минут, ночью тоже.</p>
        <div class="contacts">
          <a href="https://t.me/Revengefs" target="_blank" rel="noopener">@Revengefs <small>куратор</small></a>
          <a href="{url}" target="_blank" rel="noopener">{label} <small>канал для Новосибирска</small></a>
        </div>
      </div>
      <!--@qform qo-->
    </div>
  </div>
</section>
</main>
"""

NSK_FAQ = [
    ('Нужно ли встречаться в Новосибирске?',
     'Нет. Задание, методичку и готовый файл пересылаем в переписке, оплата дистанционная.'),
    ('Моего вуза или колледжа нет в списке, возьмётесь?',
     'Скорее всего да. Список неполный, а оформляем мы по методичке, которую вы пришлёте. Напишите предмет и тему, куратор ответит, берём или нет.'),
    ('Если сдавать завтра утром, успеете?',
     'Срочная курсовая занимает от трёх часов, но это зависит от объёма и предмета. Работу с чертежами за ночь обещать не станем, пока не увидим задание. За срочность есть доплата.'),
    ('У вас есть работы для новосибирских вузов?',
     'В городе мы начали недавно, поэтому на странице фото из общего канала. По ним видно, как мы оформляем и считаем.'),
    ('Преподаватель проверяет на антиплагиат, что делать?',
     'Напишите нужный процент и название системы вместе с заявкой. Требования у кафедр разные, и это влияет на цену.'),
]

CITIES = {
    'novosibirsk': {
        'name': 'Новосибирск',
        'link': 'Курсовая в Новосибирске',
        'meta': {
            'title': 'Курсовая на заказ в Новосибирске от {кр} ₽, срочно от 3 часов | Курсовая-быстро.рф',
            'description': 'Курсовые, дипломы и отчёты по практике для студентов НГТУ, НГУЭУ, СГУПС, Сибстрина и колледжей Новосибирска. По вашей методичке, без встреч, предоплата 30%.',
            'og_title': 'Курсовая на заказ в Новосибирске от {кр} ₽',
            'og_description': 'Для вузов и колледжей Новосибирска: по вашей методичке, без встреч, предоплата 30%, правки до защиты.',
            'priority': '0.9',
        },
        'main': NSK_MAIN,
        'faq': NSK_FAQ,
        'hero': [
            ('Курсовая работа на заказ от {кр} ₽ для колледжа и вуза, срок от 3 часов', 'Курсовая работа на заказ в Новосибирске от {кр} ₽, срок от 3 часов'),
            ('Отзывы клиентов и фото готовых работ', 'Отзывы и фото работ'),
            ('Пишем по вашей методичке, гарантия до защиты, предоплата 30%. Куратор отвечает за 10–30 минут, даже ночью.',
             'Для вузов и колледжей Новосибирска, по методичке вашей кафедры. Всё решаем в переписке.'),
        ],
    },
}


def _prices(body):
    out = {}
    for key, href in (('ип', 'individualnyy-proekt'), ('кр', 'kursovaya-rabota'), ('оп', 'otchet-po-praktike'), ('вкр', 'diplom-vkr')):
        m = re.search(rf'<li><a href="/{href}/"><span>[^<]*</span><b>от (\d+) ₽</b>', body)
        if not m:
            raise SystemExit(f'город: в шапке главной не нашлась цена {href}')
        out['{' + key + '}'] = m.group(1)
    return out


def build(key, channel, meta, ld, body):
    c = CITIES[key]
    nick = channel.rstrip('/').split('/')[-1]
    # у закрытого канала вместо ника приглашение вида t.me/+abc
    label = 'Telegram-канал' if nick.startswith('+') or 'joinchat' in channel else '@' + nick
    prices = _prices(body)

    def fill(s):
        for a, b in {**prices, '{url}': channel, '{label}': label}.items():
            s = s.replace(a, b)
        return s

    hero = body[:body.index('<main>')]
    for old, new in c['hero']:
        old = fill(old)
        if hero.count(old) != 1:
            raise SystemExit(f'{key}: в шапке главной не нашлось ровно одно место для замены: {old[:60]}')
        hero = hero.replace(old, fill(new))
    calc = re.search(r'<section id="calc".*?</section>\n', body, re.S).group(0)
    qa = ''.join(f'      <div class="qa"><button type="button">{q}<span class="pm">+</span></button><div class="ans"><div><p>{a}</p></div></div></div>\n' for q, a in c['faq'])
    body = hero + fill(c['main']).replace('<!--calc-->\n', calc).replace('<!--faq-->', qa)
    if re.search(BASE_CHANNEL, body):
        raise SystemExit(f'{key}: в тексте осталась ссылка на общий канал')

    m = copy.deepcopy(meta)
    m.update({k: fill(v) for k, v in c['meta'].items()}, path=f'/{key}/', city=c['name'], channel=channel)

    g = json.loads(ld)
    for node in g['@graph']:
        if node['@type'] == 'Organization':
            node['sameAs'].append(channel)
        elif node['@type'] == 'Service':
            node['name'] = 'Курсовая работа на заказ в городе ' + c['name']
            node['areaServed'] = {'@type': 'City', 'name': c['name']}
        elif node['@type'] == 'FAQPage':
            node['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in c['faq']]
    return m, json.dumps(g, ensure_ascii=False, indent=1), body
