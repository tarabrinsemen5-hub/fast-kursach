/* Общий скрипт всех страниц: меню, новогодний слой, снег, cookies, галерея работ, появление блоков. */
(function () {
  var root = document.documentElement;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  root.classList.add('js');

  /* ---------- меню ---------- */
  var nav = document.getElementById('nav'), burger = document.getElementById('burger');
  function setMenu(open) {
    root.classList.toggle('menu-open', open);
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
  }
  if (burger) {
    burger.addEventListener('click', function () { setMenu(!root.classList.contains('menu-open')); });
    document.querySelectorAll('#mmenu a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
  }
  if (nav && !nav.hasAttribute('data-solid')) {
    var onScroll = function () { nav.classList.toggle('solid', scrollY > 40); };
    addEventListener('scroll', onScroll, { passive: true }); requestAnimationFrame(onScroll);
  }

  /* ---------- Новый год: с 1 декабря по 14 января по московскому времени ---------- */
  var msk = new Date(Date.now() + (new Date().getTimezoneOffset() + 180) * 60000);
  var m = msk.getMonth(), d = msk.getDate();
  var season = (m === 11) || (m === 0 && d <= 14) || /[?&]ny\b/.test(location.search);
  // скидка: −50% по 25 декабря включительно, потом −10% до 31 декабря
  var sale = m === 11 && msk.getFullYear() === 2026 ? (d <= 25 ? 50 : 10) : 0, saleEnd = d <= 25 ? 25 : 31;
  root.setAttribute('data-sale', sale);
  if (sale) {
    document.querySelectorAll('.sale-pct').forEach(function (e) { e.textContent = '−' + sale + '%'; });
    document.querySelectorAll('.sale-num').forEach(function (e) { e.textContent = sale + '%'; });
    document.querySelectorAll('.sale-end').forEach(function (e) { e.textContent = 'До ' + saleEnd + ' декабря'; });
  }
  if (season) {
    root.classList.add('ny', 'bar');
    var promo = document.getElementById('promo');
    if (promo) {
      if (sale) {
        var left = saleEnd - d;
        var word = left % 10 === 1 && left % 100 !== 11 ? 'день' : (left % 10 >= 2 && left % 10 <= 4 && (left % 100 < 10 || left % 100 >= 20) ? 'дня' : 'дней');
        promo.querySelector('[data-left]').textContent = left === 0 ? 'последний день' : 'ещё ' + left + ' ' + word;
      } else {
        promo.innerHTML = '<b>' + (m === 11 ? 'С наступающим!' : 'С Новым годом!') + '</b><span class="hide-s">Работаем и в праздники, отвечаем за 10–30 минут</span><a href="https://t.me/Revengefs" target="_blank" rel="noopener">Написать куратору</a>';
      }
    }
    if (!sale) root.classList.add('ny-after');
    garland();
    document.querySelectorAll('[data-snow]').forEach(snow);
  } else {
    // сезонные полосы: [с месяц.день, по месяц.день, заголовок, текст, ссылка]
    var md = (m + 1) * 100 + d, strip = [
      [115, 210, 'Сессия и пересдачи', 'Горит срок? Срочные работы от 3 часов', '/kursovaya-srochno/'],
      [315, 414, 'Защита проектов', 'Поможем с индивидуальным проектом и речью', '/individualnyy-proekt/'],
      [415, 531, 'Сезон курсовых и дипломов', 'Заказывайте заранее: срочные работы стоят дороже', '/predmety/'],
      [601, 710, 'Летняя практика', 'Оформим отчёт по программе вашего колледжа или вуза', '/otchet-po-praktike/']
    ].filter(function (s) { return md >= s[0] && md <= s[1]; })[0], line = document.getElementById('promo');
    if (strip && line) {
      root.classList.add('bar');
      line.innerHTML = '<b>' + strip[2] + '</b><span class="hide-s">' + strip[3] + '</span><a href="' + strip[4] + '">Подробнее</a>';
    }
  }

  function garland() {
    if (!nav) return;
    var g = document.createElement('div'); g.className = 'garland'; g.setAttribute('aria-hidden', 'true');
    var W = Math.max(innerWidth, 320), seg = W < 600 ? 60 : 90, n = Math.ceil(W / seg);
    var path = 'M0 2', bulbs = '', cls = ['b1', 'b2', 'b3', 'b4'];
    for (var i = 0; i < n; i++) {
      var x0 = i * seg, x1 = x0 + seg;
      path += ' Q' + (x0 + seg / 2) + ' 22 ' + x1 + ' 2';
      [0.25, 0.5, 0.75].forEach(function (t, k) {
        var x = x0 + seg * t, y = (1 - t) * (1 - t) * 2 + 2 * (1 - t) * t * 22 + t * t * 2; // точка на кривой Безье
        var c = cls[(i * 3 + k) % 4];
        bulbs += '<ellipse class="b ' + c + '" style="--d:' + (((i * 3 + k) % 7) * 0.33).toFixed(2) + 's" cx="' + x.toFixed(1) + '" cy="' + (y + 5).toFixed(1) + '" rx="3.2" ry="4.6"/>';
      });
    }
    g.innerHTML = '<svg viewBox="0 0 ' + W + ' 34" preserveAspectRatio="none"><path class="wire" d="' + path + '"/>' + bulbs + '</svg>';
    nav.appendChild(g);
  }

  /* снег на canvas: мало частиц, стоп при уходе со страницы и вне экрана */
  function snow(host) {
    if (reduce) return;
    var c = document.createElement('canvas'); c.className = 'snow'; c.setAttribute('aria-hidden', 'true');
    host.appendChild(c);
    var ctx = c.getContext('2d'), dpr = Math.min(devicePixelRatio || 1, 2), W, H, flakes = [], visible = true, raf;
    var density = +(host.getAttribute('data-snow') || 1);
    function size() {
      W = host.clientWidth; H = host.clientHeight; c.width = W * dpr; c.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var want = Math.round(W * H / 9000 * density);
      while (flakes.length < want) flakes.push(make(true));
      flakes.length = want;
    }
    function make(any) {
      var r = Math.random() * 2.2 + 0.6;
      return { x: Math.random() * W, y: any ? Math.random() * H : -10, r: r, v: 0.25 + r * 0.28, s: Math.random() * 6.28, a: 0.35 + Math.random() * 0.5 };
    }
    var t = 0;
    function tick() {
      t += 0.01; ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < flakes.length; i++) {
        var f = flakes[i];
        f.y += f.v; f.x += Math.sin(t + f.s) * 0.35;
        if (f.y > H + 6) flakes[i] = make(false);
        ctx.globalAlpha = f.a; ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fillStyle = '#fff'; ctx.fill();
      }
      raf = visible && !document.hidden ? requestAnimationFrame(tick) : 0;
    }
    function resume() { if (!raf && visible && !document.hidden) raf = requestAnimationFrame(tick); }
    size(); addEventListener('resize', size);
    document.addEventListener('visibilitychange', resume);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; resume(); }).observe(host);
    resume();
  }


  /* ---------- быстрая заявка: форма на странице и всплывающая панель ---------- */
  var CUR = 'Revengefs';
  function chipVal(form, g) { var b = form.querySelector('[data-group="' + g + '"] .on'); return b ? b.getAttribute('data-v') : ''; }
  function copy(t) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(t).catch(function () {});
    var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) {} a.remove();
  }
  /* бумажный самолётик: вылетает из кнопки и улетает вверх вправо, потом показываем подтверждение */
  function flyPlane(from, done) {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches || !Element.prototype.animate) { done(); return; }
    var r = from.getBoundingClientRect(), x0 = r.left + r.width / 2, y0 = r.top + r.height / 2;
    var x1 = innerWidth + 60, y1 = -60, cx = x0 + (x1 - x0) * .35, cy = y0 + 70;
    var d = 'M' + x0 + ' ' + y0 + ' Q' + cx + ' ' + cy + ' ' + x1 + ' ' + y1;
    var wrap = document.createElement('div');
    wrap.innerHTML = '<svg class="plane-trail" aria-hidden="true"><defs><mask id="planeMask" maskUnits="userSpaceOnUse"><path d="' + d + '" stroke="#fff" stroke-width="8" fill="none"/></mask></defs><path d="' + d + '" mask="url(#planeMask)"/></svg>' +
      '<div class="plane"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M22 2 2.6 9.6c-.8.3-.8 1.4 0 1.7l6.1 2.3 2.3 6.1c.3.8 1.4.8 1.7 0z"/><path fill="rgba(0,0,0,.28)" d="M22 2 8.7 13.6l2.3 6.1z"/></svg></div>';
    var trail = wrap.firstChild, plane = wrap.lastChild, reveal = trail.querySelector('mask path'), path = trail.lastChild;
    document.body.appendChild(trail); document.body.appendChild(plane);
    var len = path.getTotalLength(), frames = [], n = 30, dur = 1250, ease = 'cubic-bezier(.45,0,.35,1)';
    for (var i = 0; i <= n; i++) {
      var t = i / n, p = path.getPointAtLength(len * t), q = path.getPointAtLength(Math.min(len, len * t + 2)), o = path.getPointAtLength(Math.max(0, len * t - 2));
      if (t === 1) q = { x: p.x + (p.x - o.x), y: p.y + (p.y - o.y) };
      var ang = Math.atan2(q.y - p.y, q.x - p.x) * 180 / Math.PI + 45; // у иконки нос смотрит вправо вверх
      var sc = t < .12 ? .6 + t * 3.4 : 1 - (t - .12) * .45;
      frames.push({ transform: 'translate(' + p.x + 'px,' + p.y + 'px) rotate(' + ang + 'deg) scale(' + sc + ')', opacity: t > .85 ? (1 - t) / .15 : 1, offset: t });
    }
    reveal.style.strokeDasharray = len;
    reveal.animate([{ strokeDashoffset: len }, { strokeDashoffset: 0 }], { duration: dur, easing: ease, fill: 'forwards' });
    trail.animate([{ opacity: 1, offset: .75 }, { opacity: 0 }], { duration: dur + 400, fill: 'forwards' });
    plane.animate(frames, { duration: dur, easing: ease, fill: 'forwards' }).onfinish = function () {
      plane.remove(); setTimeout(function () { trail.remove(); }, 450);
    };
    setTimeout(done, dur * .62);
  }

  document.querySelectorAll('[data-qform]').forEach(function (form) {
    form.addEventListener('click', function (e) {
      var c = e.target.closest('.chip'); if (!c) return;
      c.parentNode.querySelectorAll('.chip').forEach(function (x) { x.classList.remove('on'); x.setAttribute('aria-pressed', 'false'); });
      c.parentNode.parentNode.classList.remove('err');
      c.classList.add('on'); c.setAttribute('aria-pressed', 'true');
    });
    form.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', c.classList.contains('on')); });
    var again = form.querySelector('[data-again]');
    if (again) again.addEventListener('click', function () { form.querySelector('.qf-ok').classList.remove('show'); });
    var contact = form.contact;
    form.querySelector('[data-group="messenger"]').addEventListener('click', function (e) {
      var c = e.target.closest('.chip'); if (c) contact.placeholder = c.getAttribute('data-ph');
    });
    contact.addEventListener('input', function () { contact.parentNode.classList.remove('err'); contact.removeAttribute('aria-invalid'); });
    var t0 = Date.now();
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var type = chipVal(form, 'type'), dl = chipVal(form, 'deadline'), msg = chipVal(form, 'messenger');
      if (!dl) { var g = form.querySelector('[data-group="deadline"]'); g.classList.remove('need'); void g.offsetWidth; g.classList.add('need'); g.parentNode.classList.add('err'); g.querySelector('.chip').focus(); return; }
      var subj = form.subject.value.trim(), com = form.comment.value.trim(), ny = root.classList.contains('ny') && !root.classList.contains('ny-after');
      var endpoint = root.getAttribute('data-lead');
      var goal = function (n) { if (window.ym) try { ym(114808650, 'reachGoal', n); } catch (e2) {} };

      if (endpoint) {
        var box = contact.parentNode, val = contact.value.trim();
        box.classList.remove('err'); contact.removeAttribute('aria-invalid');
        if (val.replace(/\D/g, '').length < 5 && !/[a-zа-я_]{3,}/i.test(val)) { void box.offsetWidth; box.classList.add('err'); contact.setAttribute('aria-invalid', 'true'); contact.focus(); return; }
        form.querySelector('.qf-fail').hidden = true;
        if (form.website.value || Date.now() - t0 < 2500) return; // боты
        var btn = form.querySelector('.qf-send'); btn.disabled = true; btn.classList.add('busy');
        var city = root.getAttribute('data-city'), work = type + (city ? ', ' + city : '');
        var data = { type: ny ? work + ' (новогодняя скидка ' + root.getAttribute('data-sale') + '%)' : work, subject: subj, deadline: dl, comment: com, messenger: msg, contact: val, ny: false, sale: ny ? +root.getAttribute('data-sale') : 0, page: location.pathname, ref: document.referrer.slice(0, 200) };
        // самолётик улетает сразу, заявка уходит параллельно: Apps Script отвечает 2–6 секунд
        form.querySelector('[data-where]').textContent = msg === 'Звонок' ? 'или позвонит' : 'в ' + msg;
        var ok = form.querySelector('.qf-ok'), failed = false;
        var showFail = function () {
          failed = true; ok.classList.remove('show');
          var fail = form.querySelector('.qf-fail'), a = fail.querySelector('[data-tg]');
          a.href = 'https://t.me/' + CUR + '?text=' + encodeURIComponent(tgText());
          fail.hidden = false; a.focus();
          goal('lead_fail');
        };
        flyPlane(btn, function () { if (!failed) ok.classList.add('show'); btn.disabled = false; btn.classList.remove('busy'); });
        var ctl = window.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
        fetch(endpoint, { method: 'POST', keepalive: true, signal: ctl && ctl.signal, headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(data) })
          .then(function (r) { return r.json(); })
          .then(function (r) { if (!r || !r.ok) throw new Error(r && r.error || 'fail'); goal('lead_sent'); })
          .catch(showFail)
          .then(function () { clearTimeout(timer); });
        return;
      }
      openTg();

      function tgText() {
        var lines = ['Здравствуйте! Заявка с сайта.', '', 'Работа: ' + type, 'Предмет и тема: ' + (subj || 'напишу в чате'), 'Срок: ' + dl];
        if (root.getAttribute('data-city')) lines.push('Город: ' + root.getAttribute('data-city'));
        if (com) lines.push('Ещё: ' + com);
        if (ny) lines.push('Новогодняя скидка ' + root.getAttribute('data-sale') + '%');
        lines.push('', 'Методичку пришлю следующим сообщением.');
        return lines.join('\n');
      }
      function openTg() {
        var text = tgText();
        window.open('https://t.me/' + CUR + '?text=' + encodeURIComponent(text), '_blank', 'noopener');
        copy(text);
        root.removeAttribute('data-lead'); // показать текст «Telegram открывается»
        form.querySelector('.qf-ok').classList.add('show');
        goal('quick_order');
      }
    });
  });

  var sheetEl = document.getElementById('qsheet'), lastFocus;
  function openSheet(preset) {
    lastFocus = document.activeElement;
    sheetEl.hidden = false; root.style.overflow = 'hidden';
    requestAnimationFrame(function () { sheetEl.classList.add('open'); });
    if (preset) {
      var b = sheetEl.querySelector('[data-group="type"] [data-v="' + preset + '"]'); if (b) b.click();
    }
    setTimeout(function () { var f = sheetEl.querySelector('input[name=subject]'); if (f && matchMedia('(pointer:fine)').matches) f.focus(); else sheetEl.querySelector('.sheet-x').focus(); }, 60);
  }
  function closeSheet() {
    sheetEl.classList.remove('open'); root.style.overflow = '';
    setTimeout(function () { sheetEl.hidden = true; }, 250);
    if (lastFocus) lastFocus.focus();
  }
  if (sheetEl) {
    document.addEventListener('click', function (e) {
      var q = e.target.closest('[data-quick]'); if (!q) return;
      e.preventDefault(); setMenu && burger && setMenu(false); openSheet(q.getAttribute('data-quick'));
    });
    sheetEl.addEventListener('click', function (e) { if (e.target === sheetEl || e.target.closest('[data-close]')) closeSheet(); });
    addEventListener('keydown', function (e) { if (e.key === 'Escape' && !sheetEl.hidden) closeSheet(); });
  }

  /* нижняя панель на телефоне: появляется после первого экрана, прячется у формы заявки */
  var bar = document.getElementById('mobBar');
  if (bar) {
    var forms = [].slice.call(document.querySelectorAll('#zayavka, #order'));
    var upd = function () {
      var hero = document.querySelector('.hero, .page-hero'), cta = document.querySelector('.hero [data-quick]'), past;
      if (cta) { var c = cta.getBoundingClientRect(); past = !(c.top < innerHeight - 20 && c.bottom > 70); }
      else past = !hero || hero.getBoundingClientRect().bottom < innerHeight * .35;
      var atForm = forms.some(function (f) { var r = f.getBoundingClientRect(); return r.top < innerHeight * .85 && r.bottom > 80; });
      bar.classList.toggle('show', past && !atForm);
    };
    addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
  }

  /* ---------- уведомление о cookies и Метрике ---------- */
  var ck = document.getElementById('cookie');
  try {
    if (ck && !localStorage.getItem('ck-ok')) {
      // показываем после первого экрана, чтобы не закрывать кнопку заявки
      var showCk = function () { if (scrollY > innerHeight * .6) { ck.classList.add('show'); removeEventListener('scroll', showCk); } };
      addEventListener('scroll', showCk, { passive: true });
      ck.querySelector('button').addEventListener('click', function () { localStorage.setItem('ck-ok', '1'); ck.classList.remove('show'); });
    }
  } catch (e) {}

  /* ---------- плавное появление блоков ---------- */
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.sec-head, .pricelist, .calc, .facts, .works, .reviews, .steps, .terms, .faq, .order, .prose > h2').forEach(function (el) { el.classList.add('rise'); io.observe(el); });
  }

  /* ---------- галерея примеров ---------- */
  var lb, cur, idx = 0;
  function openLb(card) {
    if (!lb) {
      lb = document.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
      lb.innerHTML = '<div class="lb-top"><span class="lb-cap"></span><span><a class="lb-link" target="_blank" rel="noopener">пост в канале ↗</a> &nbsp; <button type="button" data-x>Закрыть ✕</button></span></div><div class="lb-stage"><img alt=""></div><div class="lb-nav"><button type="button" data-p>← Назад</button><span class="lb-i" style="align-self:center;color:var(--dim);font-size:14px"></span><button type="button" data-n>Дальше →</button></div>';
      document.body.appendChild(lb);
      lb.addEventListener('click', function (e) {
        if (e.target === lb || e.target.hasAttribute('data-x')) close();
        if (e.target.hasAttribute('data-p')) show(idx - 1);
        if (e.target.hasAttribute('data-n')) show(idx + 1);
      });
      addEventListener('keydown', function (e) {
        if (!lb.classList.contains('open')) return;
        if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(idx - 1); if (e.key === 'ArrowRight') show(idx + 1);
      });
    }
    cur = card; lb.classList.add('open'); root.style.overflow = 'hidden';
    lb.querySelector('.lb-cap').textContent = card.getAttribute('data-title');
    lb.querySelector('.lb-link').href = card.getAttribute('data-post');
    show(0); lb.querySelector('[data-x]').focus();
  }
  function show(i) {
    var imgs = cur.getAttribute('data-imgs').split('|'); idx = (i + imgs.length) % imgs.length;
    var img = lb.querySelector('.lb-stage img'); img.src = imgs[idx]; img.alt = cur.getAttribute('data-title') + ', фото ' + (idx + 1);
    lb.querySelector('.lb-i').textContent = imgs.length > 1 ? (idx + 1) + ' / ' + imgs.length : '';
    lb.querySelectorAll('[data-p],[data-n]').forEach(function (b) { b.style.visibility = imgs.length > 1 ? 'visible' : 'hidden'; });
  }
  function close() { lb.classList.remove('open'); root.style.overflow = ''; if (cur) cur.focus(); }
  document.querySelectorAll('.work').forEach(function (w) { w.addEventListener('click', function () { openLb(w); }); });
})();
