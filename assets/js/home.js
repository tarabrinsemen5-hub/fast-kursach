/* Главная: первый экран, калькулятор, заявка. */
const CURATOR = 'Revengefs';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement;

/* ---------- первый экран: ролик из Блендера и смена подписей ---------- */
(function hero() {
  const video = document.getElementById('heroVideo');
  const conn = navigator.connection || {};
  const small = matchMedia('(max-width: 700px)').matches;
  if (video && !reduce && !conn.saveData && !/2g/.test(conn.effectiveType || '')) {
    const base = small ? '/assets/hero/hero-m' : '/assets/hero/hero';
    video.innerHTML = '<source src="' + base + '.webm" type="video/webm"><source src="' + base + '.mp4" type="video/mp4">';
    video.addEventListener('playing', () => video.classList.add('on'), { once: true });
    video.load();
    const p = video.play(); if (p && p.catch) p.catch(() => {});
  }
  const note = document.getElementById('heroNote'), status = document.getElementById('heroStatus'), clock = document.getElementById('heroClock');
  const steps = [
    [0, 'Кофе остыл, сдавать завтра, а в Word всё ещё 12-я страница из 34.', 'ты снова не спишь', '03:47'],
    [1700, 'За окном гирлянды, у всех праздник, а у вас пояснительная записка.', 'до сдачи 9 часов', '03:52'],
    [3400, 'Напишите куратору тему и срок. Курсовая будет готова к утру, оформленная по методичке.', 'есть решение', '03:53']
  ];
  root.classList.add('ready');
  const t0 = reduce ? 3400 : 0;
  steps.forEach(([at, text, st, time]) => {
    if (at < t0) return;
    setTimeout(() => {
      note.classList.add('swap');
      setTimeout(() => { note.textContent = text; note.classList.remove('swap'); }, at ? 300 : 0);
      status.textContent = st; clock.textContent = time;
      if (at === 3400) root.classList.add('phase-done');
    }, at - t0);
  });
  if (reduce) { const s = steps[2]; note.textContent = s[1]; status.textContent = s[2]; clock.textContent = s[3]; root.classList.add('phase-done'); }
})();

/* ---------- «Мы вам с этим поможем»: буквы по одной ---------- */
(function split(el) {
  if (!el) return;
  let i = 0;
  const walk = node => [...node.childNodes].forEach(n => {
    if (n.nodeType === 3) {
      const f = document.createDocumentFragment();
      const inAcc = n.parentNode.classList && n.parentNode.classList.contains('accent');
      n.textContent.split(/(\s+)/).forEach(word => {
        if (!word) return;
        if (/^\s+$/.test(word)) { f.append(' '); return; }
        const box = inAcc ? document.createDocumentFragment() : document.createElement('span');
        if (!inAcc) box.style.cssText = 'display:inline-block;white-space:nowrap';
        [...word].forEach(ch => { const s = document.createElement('span'); s.className = 'ch'; s.textContent = ch; s.style.setProperty('--i', i++); s.setAttribute('aria-hidden', 'true'); box.append(s); });
        f.append(box);
      });
      n.replaceWith(f);
    } else walk(n);
  });
  walk(el);
})(document.getElementById('help'));

const priceEl = document.getElementById('price'), preEl = document.getElementById('pre'), noteEl = document.getElementById('priceNote'), refEl = document.getElementById('ref');
let base = 1500, urgent = false, shown = 1500;
const fmtR = v => v.toLocaleString('ru-RU') + ' ₽';
function calc() {
  const nyOn = root.classList.contains('ny') && !root.classList.contains('ny-after');
  const target = Math.round(base * (refEl.checked || nyOn ? .9 : 1));
  noteEl.textContent = urgent ? 'Срочный заказ стоит дороже, точную сумму назовёт куратор. Остаток 70% после проверки.' : 'Остаток 70% после того, как вы получите и проверите работу.';
  priceEl.closest('.calc-result').classList.toggle('urgent', urgent);
  priceEl.classList.add('bump'); setTimeout(() => priceEl.classList.remove('bump'), 200);
  const from = shown, t0 = performance.now();
  (function tick(t) {
    const p = Math.min(1, (t - t0) / 450), v = Math.round(from + (target - from) * p);
    priceEl.textContent = 'от ' + fmtR(v); preEl.textContent = 'от ' + fmtR(Math.round(v * .3));
    if (p < 1) requestAnimationFrame(tick); else shown = target;
  })(t0);
}
function chipGroup(id, fn) {
  const g = document.getElementById(id);
  g.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return; g.querySelectorAll('.chip').forEach(c => c.classList.remove('on')); b.classList.add('on'); fn(b); calc(); });
}
chipGroup('typeChips', b => base = +b.dataset.price);
chipGroup('termChips', b => urgent = b.dataset.urgent === '1');
refEl.addEventListener('change', calc); calc();
/* калькулятор и прайс → заявка с уже выбранным типом работы */
const ORDER = document.querySelector('#order [data-qform]');
const TYPE_MAP = { 'Курсовая работа': 'Курсовая' };
function toOrder(type, opts = {}) {
  const b = ORDER.querySelector('[data-group="type"] [data-v="' + (TYPE_MAP[type] || type) + '"]'); if (b) b.click();
  if (opts.urgent) { const d = ORDER.querySelector('[data-group="deadline"] [data-v="Сегодня"]'); if (d) d.click(); }
  if (opts.ref) { const c = ORDER.comment; if (!c.value.includes('пригласил')) c.value = (c.value ? c.value + ', ' : '') + 'меня пригласил клиент (скидка 10%)'; }
  document.getElementById('order').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  setTimeout(() => { if (matchMedia('(pointer:fine)').matches) ORDER.subject.focus({ preventScroll: true }); }, 700);
}
document.getElementById('calcOrder').addEventListener('click', e => {
  e.preventDefault();
  toOrder(document.querySelector('#typeChips .on').dataset.name, { urgent, ref: refEl.checked });
});
document.querySelectorAll('[data-order]').forEach(card => card.addEventListener('click', e => { e.preventDefault(); toOrder(card.dataset.order); }));

async function copyText(t) { try { await navigator.clipboard.writeText(t); return true; } catch { const a = document.createElement('textarea'); a.value = t; document.body.append(a); a.select(); const ok = document.execCommand('copy'); a.remove(); return ok; } }
document.getElementById('copyTpl').addEventListener('click', async e => { await copyText(document.getElementById('tpl').textContent); e.target.textContent = 'Скопировано'; setTimeout(() => e.target.textContent = 'Скопировать шаблон', 1800); });

document.querySelectorAll('.qa button').forEach(b => b.addEventListener('click', () => {
  const qa = b.parentElement, open = qa.classList.contains('open');
  document.querySelectorAll('.qa').forEach(q => q.classList.remove('open')); if (!open) qa.classList.add('open');
}));
