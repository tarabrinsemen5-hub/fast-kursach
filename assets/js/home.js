/* Главная: первый экран, калькулятор, заявка. */
const CURATOR = 'Revengefs';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement;

const priceEl = document.getElementById('price'), preEl = document.getElementById('pre'), noteEl = document.getElementById('priceNote'), refEl = document.getElementById('ref');
let base = +document.querySelector('#typeChips .on').dataset.price, urgent = false, shown = base;   // у городов свои цены
const fmtR = v => v.toLocaleString('ru-RU') + ' ₽';
function calc() {
  const nyOn = root.classList.contains('ny') && !root.classList.contains('ny-after');
  const off = Math.max(refEl.checked ? 10 : 0, nyOn ? +(root.getAttribute('data-sale') || 0) : 0);   // скидки не складываются, берём большую
  const target = Math.round(base * (1 - off / 100));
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
