/* ditto.place 첫 화면 동작 (2026-12-23): 디토 아이콘 꾹 누르기, 앱 화면 넘기기, 안드로이드 알림 신청 */
(function () {
  'use strict';
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var T = JSON.parse($('#t').textContent), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ga(n, p) { try { if (typeof gtag === 'function') gtag('event', n, p || {}); } catch (e) {} }

  /* 상단 메뉴바: 예전 랜딩의 섬 메뉴 그대로. 지금 보는 곳을 메뉴에 표시한다 */
  var scene = function () {}, at = 0;
  function mark() {
    var y = innerHeight * .45, r = function (s) { return $(s).getBoundingClientRect(); }, c = r('#platter'), s = r('#screens'), k = -1;
    if (s.top < y && s.bottom > y) k = at === 4 ? 2 : at === 1 ? 1 : at === 0 ? 0 : -1; else if (c.top < y && s.top >= y) k = 0;
    $$('#tabs a').forEach(function (a, i) { if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  addEventListener('scroll', mark, { passive: true });
  (function () {
    var RM = calm, clamp = function (x) { return Math.max(0, Math.min(1, x)); };
    var box = $('#xIsl'), btn = $('#xIslT'), label = $('#xIslL'), panel = $('#xIslP'); if (!box || !btn || !panel) return;
    var links = $$('a', panel), pic = $('.x-isl-pic', panel), glyph = $('path', btn), open = false, tm = 0, gh = 0, gw = 0, graf = 0;
    function gpath(hp, wp) {            // 버튼 속 그림은 상자의 모양을 그대로 따라 한다
      var w = 16 + 4 * wp, h = 10 + 10 * hp, x = (22 - w) / 2, y = (22 - h) / 2, t = (hp + wp) / 2, r = Math.min(w, h) / 2 - t * 2.4, c = r * (0.55 + 0.3 * t);
      return 'M' + (x + r) + ' ' + y + 'H' + (x + w - r) + 'C' + (x + w - r + c) + ' ' + y + ' ' + (x + w) + ' ' + (y + r - c) + ' ' + (x + w) + ' ' + (y + r) + 'V' + (y + h - r)
        + 'C' + (x + w) + ' ' + (y + h - r + c) + ' ' + (x + w - r + c) + ' ' + (y + h) + ' ' + (x + w - r) + ' ' + (y + h) + 'H' + (x + r) + 'C' + (x + r - c) + ' ' + (y + h) + ' ' + x + ' ' + (y + h - r + c) + ' ' + x + ' ' + (y + h - r)
        + 'V' + (y + r) + 'C' + x + ' ' + (y + r - c) + ' ' + (x + r - c) + ' ' + y + ' ' + (x + r) + ' ' + y + 'Z';
    }
    function tween() {
      cancelAnimationFrame(graf); var t0 = performance.now(), h0 = gh, w0 = gw, to = open ? 1 : 0, dh = RM ? 0 : open ? 0 : 450, dw = RM ? 0 : open ? 250 : 200, D = RM ? 1 : 360;
      var ez = function (x) { x = clamp(x); return x * x * (3 - 2 * x); };
      (function f(now) { var e = now - t0; gh = h0 + (to - h0) * ez((e - dh) / D); gw = w0 + (to - w0) * ez((e - dw) / D); glyph.setAttribute('d', gpath(gh, gw)); if (e < Math.max(dh, dw) + D) graf = requestAnimationFrame(f); })(t0);
    }
    function name() { var a = links.filter(function (l) { return l.getAttribute('aria-current') === 'true'; })[0]; return a ? a.firstChild.textContent : T.menu; }
    function preview(a) {
      if (!a || !pic) return;
      links.forEach(function (link) { link.classList.toggle('hot', link === a); });
      var im = $('img', pic);
      if (!im || im.getAttribute('src') === a.dataset.img) return;
      $('source', pic).srcset = a.dataset.img.replace('.webp', '-narrow.webp');
      im.src = a.dataset.img;
      if (!RM && im.animate) im.animate([{opacity:0.55},{opacity:1}], {duration:150});
    }
    function set(v) {
      if (open === v) return;
      if (v) preview(links.find(function (a) { return a.getAttribute('aria-current') === 'true'; }) || links[0]);
      open = v; box.classList.toggle('open', v); btn.setAttribute('aria-expanded', v); panel.inert = !v;
      clearTimeout(tm); tm = setTimeout(function () { label.textContent = open ? T.close : name(); }, RM ? 0 : open ? 250 : 620); tween();
    }
    links.forEach(function (a, i) {
      a.style.setProperty('--i', i);
      if (a.dataset.e) a.insertAdjacentHTML('beforeend', '<i lang="en">' + a.dataset.e + '</i>');
      a.addEventListener('pointerenter', function () { if (open) preview(a); });
      a.addEventListener('focus', function () { if (open) preview(a); });
      a.addEventListener('click', function () { set(false); if (a.dataset.go) scene(+a.dataset.go); });
    });
    btn.addEventListener('click', function () { set(!open); });
    addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) { set(false); btn.focus(); } });
    document.addEventListener('pointerdown', function (e) { if (open && !box.contains(e.target)) set(false); });
    var tick = false; addEventListener('scroll', function () { if (tick) return; tick = true; requestAnimationFrame(function () { tick = false; if (!open) { var n = name(); if (label.textContent !== n) label.textContent = n; } }); }, { passive: true });
    panel.inert = true; glyph.setAttribute('d', gpath(0, 0));
  })();

  /* 디토 아이콘: 앱과 같은 1.5초. 다 누르면 입체로 두 바퀴 돌고 작은 하트가 퍼진다 (앱 디토 완료 화면과 같은 회전) */
  (function () {
    var b = $('.heart'), j = $('.jelly'), h = $('.hint'), ht = $('span', h), HOLD = 1500, t0 = 0, raf = 0, timer = 0, ox = 0, oy = 0, spin = null;
    /* 앞면을 복제해 뒷면을 만들고, 그 사이를 얇은 하트로 채워 두께를 준다 */
    (function () {
      var t = $('.turn', j), f = $('.face', t), k = f.cloneNode(true), N = 26, D = b.offsetWidth * .075;
      for (var i = 0; i < N; i++) { var c = document.createElement('i'), z = (i / (N - 1) - .5) * 2; c.className = 'cut'; c.style.transform = 'translateZ(' + (z * D / 2) + 'px) scale(' + (.945 + .055 * Math.sqrt(1 - z * z * .9)) + ')'; t.insertBefore(c, f); }
      f.style.transform = 'translateZ(' + (D / 2 + .5) + 'px) scale(.965)'; k.style.transform = 'rotateY(180deg) translateZ(' + (D / 2 + .5) + 'px) scale(.965)'; t.appendChild(k);
    })();
    function turn(frames, ms, ease) { if (spin) spin.cancel(); spin = j.animate(frames, { duration: ms, easing: ease }); }
    if (!calm) turn([{ transform: 'scale(.55,.55) rotateY(-540deg)', opacity: 0 }, { opacity: 1, offset: .2 }, { transform: 'scale(1,1) rotateY(0deg)', opacity: 1 }], 1700, 'cubic-bezier(.16,.84,.3,1)');
    function say(s) { ht.textContent = s; h.classList.toggle('ok', s === T.done); }
    function back(ms) { clearTimeout(timer); timer = setTimeout(function () { say(T.hold); }, ms); }
    function set(p) { h.style.setProperty('--p', p); if (!calm) j.style.transform = p ? 'scale(' + (1 - p * .06) + ',' + (1 - p * .06) + ') rotateY(' + (-p * 26) + 'deg)' : ''; }
    function tick(n) {
      var p = Math.min(1, (n - t0) / HOLD); set(p);
      if (p < 1) { raf = requestAnimationFrame(tick); return; }
      raf = 0; pop();
    }
    function down() { if (raf) return; if (spin) spin.cancel(); clearTimeout(timer); say(T.holding); t0 = performance.now(); raf = requestAnimationFrame(tick); }
    function up() { if (!raf) return; cancelAnimationFrame(raf); raf = 0; settle(); say(T.early); back(2200); }
    function settle() {
      var from = j.style.transform; set(0); j.style.transform = '';
      if (!calm && from) turn([{ transform: from }, { transform: 'scale(1,1) rotateY(0deg)' }], 420, 'ease-out');
    }
    function pop() {
      say(T.done); back(3200); set(0); j.style.transform = ''; ga('hero_ditto');
      try { if (navigator.vibrate) navigator.vibrate([18, 40, 26]); } catch (e) {}
      if (calm) return;
      turn([{ transform: 'scale(.94,.94) rotateY(-26deg)' }, { transform: 'scale(1.08,1.08) rotateY(360deg)', offset: .42 }, { transform: 'scale(1,1) rotateY(720deg)' }], 1900, 'cubic-bezier(.2,.75,.25,1)');
      var W = b.offsetWidth;
      for (var i = 0; i < 22; i++) {
        var d = $('#bit').content.firstElementChild.cloneNode(true), a = -Math.PI * (.06 + .88 * (i + Math.random() * .7) / 22), r = W * (.34 + Math.random() * .3), s = .5 + Math.random() * 1.1;
        d.querySelector('g').setAttribute('fill', ['#AA4AF4', '#C27BF8', '#F58FDD', '#7A66DE'][i % 4]);
        var x = Math.cos(a) * r * 1.15, y = Math.sin(a) * r, z = (Math.random() * 60 - 30) + 'deg'; b.appendChild(d);
        d.animate([{ transform: 'translate(0,0) scale(.2)', opacity: 1 }, { transform: 'translate(' + x * .8 + 'px,' + y + 'px) scale(' + s + ') rotate(' + z + ')', opacity: 1, offset: .5, easing: 'ease-in' }, { transform: 'translate(' + x + 'px,' + (y * .72) + 'px) scale(' + s * .8 + ') rotate(' + z + ')', opacity: 0 }], { duration: 1000 + Math.random() * 500, easing: 'cubic-bezier(.1,.8,.3,1)', fill: 'forwards' }).onfinish = (function (el) { return function () { el.remove(); }; })(d);
      }
    }
    b.addEventListener('pointerdown', function (e) { if (e.button) return; ox = e.clientX; oy = e.clientY; try { b.setPointerCapture(e.pointerId); } catch (x) {} down(); });
    b.addEventListener('pointermove', function (e) { if (raf && Math.hypot(e.clientX - ox, e.clientY - oy) > 24) up(); });
    ['pointerup', 'pointercancel', 'blur'].forEach(function (n) { b.addEventListener(n, up); });
    b.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    b.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (!e.repeat) down(); } });
    b.addEventListener('keyup', function (e) { if (e.key === ' ' || e.key === 'Enter') up(); });
  })();

  /* 앱 화면 넘기기 */
  (function () {
    var s = $('.scn'), sets = $$('.st', s), dots = $$('.dots button', s), n = dots.length, i = 0, x = null, y = 0;
    function go(k) {
      i = at = (k + n) % n;
      sets.forEach(function (g) { [].forEach.call(g.children, function (c, m) { c.classList.toggle('on', m === i); }); });
      dots.forEach(function (d, m) { d.setAttribute('aria-current', m === i); });
      [i + 1, i - 1].forEach(function (m) { var im = $$('.ph img', s)[(m + n) % n]; if (im) im.loading = 'eager'; });
      dispatchEvent(new Event('scroll'));   // 메뉴바의 지금 위치도 함께 바꾼다
    }
    scene = go;
    dots.forEach(function (d, m) { d.addEventListener('click', function () { go(m); }); });
    $('.prev', s).addEventListener('click', function () { go(i - 1); }); $('.next', s).addEventListener('click', function () { go(i + 1); });
    s.addEventListener('touchstart', function (e) { x = e.touches[0].clientX; y = e.touches[0].clientY; }, { passive: true });
    s.addEventListener('touchend', function (e) { if (x === null) return; var dx = e.changedTouches[0].clientX - x, dy = e.changedTouches[0].clientY - y; x = null; if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy) * 1.4) go(i + (dx < 0 ? 1 : -1)); }, { passive: true });
  })();

  /* 안드로이드 알림 신청 (서버 join_android_waitlist, 아카이브 랜딩과 같은 함수) */
  (function () {
    var d = $('.and'), f = $('form', d), em = $('[type=email]', d), ok = $('[type=checkbox]', d), go = $('.go', d), m = $('.msg', d), busy = false;
    var SB = 'https://lisqekczixwzshmpewzq.supabase.co', KEY = 'sb_publishable_wZhXPAWXra62J60VkWJlhQ_2OPv-Zpf';
    var valid = function () { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(em.value.trim()); };
    function check() { go.disabled = busy || !(valid() && ok.checked); }
    function open(e) { if (e) e.preventDefault(); ga('android_waitlist_open'); d.showModal(); }
    em.addEventListener('input', function () { m.textContent = ''; check(); }); ok.addEventListener('change', check);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); if (busy || !valid() || !ok.checked) return;
      busy = true; check(); go.textContent = T.sending; var mail = em.value.trim();
      fetch(SB + '/rest/v1/rpc/join_android_waitlist', { method: 'POST', headers: { apikey: KEY, Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_email: mail, p_consent: true }) })
        .then(function (r) { return r.json().catch(function () { return null; }).then(function (j) { if (!r.ok) throw new Error((j && j.message) || r.status); return j; }); })
        .then(function (r) {
          var was = !!(r && r.already); ga('android_waitlist_join', { already: was });
          f.innerHTML = '<h2 tabindex="-1"></h2><p></p><p class="mail"></p><div class="row"><button type="button" class="go"></button></div>';
          $('h2', f).textContent = was ? T.already : T.joined; $('p', f).textContent = T.joinedSub; $('.mail', f).textContent = mail;
          var c = $('.go', f); c.textContent = T.ok; c.addEventListener('click', function () { d.close(); }); c.focus();
        }, function (er) { busy = false; go.textContent = T.join; check(); m.textContent = /invalid_email/.test(er && er.message) ? T.badMail : T.fail; });
    });
    $('.no', d).addEventListener('click', function () { d.close(); });
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
    $$('[data-and]').forEach(function (b) { b.addEventListener('click', open); });
    /* 안드로이드 휴대폰에서는 App Store 대신 알림 신청을 앞세운다 */
    if (/Android/i.test(navigator.userAgent)) {
      $$('a.pill, .gnb .cta').forEach(function (a) { a.removeAttribute('aria-label'); a.textContent = a.classList.contains('cta') ? T.andShort : T.andLong; a.href = '#'; a.setAttribute('role', 'button'); a.addEventListener('click', open); });
      $$('.act [data-and]').forEach(function (b) { b.hidden = true; });
    }
  })();
})();
