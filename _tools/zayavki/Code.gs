/**
 * Приём заявок с сайта курсовая-быстро.рф.
 * Заявка приходит владельцу в Telegram от его бота и записывается в Google-таблицу.
 *
 * Настройка: Проект → Настройки проекта → Свойства скрипта:
 *   BOT_TOKEN  — токен бота от @BotFather
 *   CHAT_ID    — заполнится сам после запуска функции setup()
 * Инструкция: README.md рядом с этим файлом.
 */

var SHEET_NAME = 'Заявки';

function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    if (d.website) return json_({ ok: true }); // ловушка для ботов

    var contact = String(d.contact || '').slice(0, 120).trim();
    if (!contact) return json_({ ok: false, error: 'no contact' });

    // не больше 3 заявок с одного контакта за 10 минут
    var cache = CacheService.getScriptCache(), key = 'c_' + contact.toLowerCase().replace(/\W/g, '');
    var n = Number(cache.get(key) || 0);
    if (n >= 3) return json_({ ok: true });
    cache.put(key, String(n + 1), 600);

    // общий лимит: не больше 30 заявок в час, чтобы бот со сменой контактов не завалил Telegram
    var total = Number(cache.get('total') || 0);
    if (total >= 30) return json_({ ok: true });
    cache.put('total', String(total + 1), 3600);

    var f = function (v, max) { return String(v || '').slice(0, max || 300).trim(); };
    var row = {
      time: Utilities.formatDate(new Date(), 'Europe/Moscow', 'dd.MM.yyyy HH:mm'),
      type: f(d.type, 60), subject: f(d.subject), deadline: f(d.deadline, 40), comment: f(d.comment, 500),
      messenger: f(d.messenger, 20), contact: contact, page: f(d.page, 100), ny: d.ny ? 'да' : '', sale: Number(d.sale) || 0
    };

    sendTelegram_(row);
    saveRow_(row);
    return json_({ ok: true });
  } catch (err) {
    console.error(err);
    return json_({ ok: false, error: 'server' });
  }
}

function sendTelegram_(r) {
  var p = PropertiesService.getScriptProperties();
  var token = p.getProperty('BOT_TOKEN'), chat = p.getProperty('CHAT_ID');
  if (!token || !chat) throw new Error('BOT_TOKEN или CHAT_ID не заданы');
  var lines = [
    '🆕 Заявка с сайта · ' + r.time,
    '',
    '📄 ' + r.type + (r.ny ? ' (новогодняя скидка ' + (r.sale || 10) + '%)' : ''),
    '📚 ' + (r.subject || 'предмет не указан'),
    '⏰ Срок: ' + r.deadline
  ];
  if (r.comment) lines.push('📝 ' + r.comment);
  lines.push('', '💬 Ответить в ' + r.messenger + ': ' + r.contact);
  var link = contactLink_(r.messenger, r.contact);
  if (link) lines.push(link);
  lines.push('', 'Страница: ' + r.page);
  UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/sendMessage', {
    method: 'post', contentType: 'application/json', muteHttpExceptions: false,
    payload: JSON.stringify({ chat_id: chat, text: lines.join('\n'), disable_web_page_preview: true })
  });
}

/* ссылка, по которой можно сразу открыть чат с клиентом */
function contactLink_(m, c) {
  var digits = c.replace(/\D/g, '');
  if (digits.length === 11 && digits[0] === '8') digits = '7' + digits.slice(1);
  if (m === 'Telegram') {
    var nick = c.replace(/^@|^https?:\/\/t\.me\//, '');
    if (/^[A-Za-z][A-Za-z0-9_]{3,}$/.test(nick)) return 'https://t.me/' + nick;
    if (digits.length >= 10) return 'https://t.me/+' + digits;
  }
  if (m === 'WhatsApp' && digits.length >= 10) return 'https://wa.me/' + digits;
  if (m === 'ВКонтакте') {
    var vk = c.match(/^(?:https?:\/\/)?(?:m\.)?vk\.(?:com|ru)\/([A-Za-z0-9_.]+)$/);
    return vk ? 'https://vk.com/' + vk[1] : '';
  }
  if ((m === 'Звонок' || m === 'MAX') && digits.length >= 10) return 'tel:+' + digits;
  return '';
}

/* таблица не должна выполнять присланный текст как формулу (=, +, -, @ в начале) */
function safeCell_(v) {
  v = String(v);
  return /^[=+\-@\t\r]/.test(v) ? "'" + v : v;
}

function saveRow_(r) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) return; // скрипт создан не из таблицы, тогда просто без записи
  var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) sh.appendRow(['Время (МСК)', 'Работа', 'Предмет и тема', 'Срок', 'Комментарий', 'Мессенджер', 'Контакт', 'Страница', 'Скидка НГ']);
  sh.appendRow([r.time, r.type, r.subject, r.deadline, r.comment, r.messenger, r.contact, r.page, r.ny].map(safeCell_));
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

/** Запустите один раз после того, как написали боту /start: сохранит ваш CHAT_ID и пришлёт проверочное сообщение. */
function setup() {
  var p = PropertiesService.getScriptProperties(), token = p.getProperty('BOT_TOKEN');
  if (!token) throw new Error('Сначала добавьте свойство BOT_TOKEN');
  var res = JSON.parse(UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/getUpdates').getContentText());
  var msgs = (res.result || []).filter(function (u) { return u.message; });
  if (!msgs.length) throw new Error('Бот не видит сообщений. Откройте бота в Telegram, нажмите «Старт» и запустите setup() ещё раз');
  var chat = msgs[msgs.length - 1].message.chat.id;
  p.setProperty('CHAT_ID', String(chat));
  UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/sendMessage', {
    method: 'post', contentType: 'application/json',
    payload: JSON.stringify({ chat_id: chat, text: '✅ Готово. Сюда будут приходить заявки с сайта.' })
  });
  Logger.log('CHAT_ID = ' + chat);
}

/** Проверка без сайта: пришлёт тестовую заявку. */
function testLead() {
  doPost({ postData: { contents: JSON.stringify({ type: 'Курсовая', subject: 'Экономика, тест', deadline: 'Завтра', messenger: 'WhatsApp', contact: '+7 900 000-00-00', page: '/test' }) } });
}
