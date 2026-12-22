/* ditto.place 첫 화면 동작 (2026-12-23): 디토 아이콘 꾹 누르기, 앱 화면 넘기기, 안드로이드 알림 신청 */
(function () {
  'use strict';
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var T = JSON.parse($('#t').textContent), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ga(n, p) { try { if (typeof gtag === 'function') gtag('event', n, p || {}); } catch (e) {} }

  /* 상단 메뉴바: 예전 랜딩의 섬 메뉴 그대로. 지금 보는 곳을 메뉴에 표시한다 */
  var scene = function () {}, at = 0;
  function mark() {
    var y = innerHeight * .45, r = function (s) { return $(s).getBoundingClientRect(); }, c = r('#platter'), q = r('#frequency'), s = r('#screens'), k = -1;
    if (s.top < y && s.bottom > y) k = [0, 1, -1, -1, 2][at]; else if (q.top < y && q.bottom > y) k = 2; else if (c.top < y && q.top >= y) k = 0;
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

  /* 하트 두께: 앞면을 복제해 뒷면을 만들고, 그 사이를 얇은 하트로 채운다 */
  function thick(j, w) {
    var t = $('.turn', j), f = $('.face', t), k = f.cloneNode(true), N = 26, D = w * .075;
    for (var i = 0; i < N; i++) { var c = document.createElement('i'), z = (i / (N - 1) - .5) * 2; c.className = 'cut'; c.style.transform = 'translateZ(' + (z * D / 2) + 'px) scale(' + (.945 + .055 * Math.sqrt(1 - z * z * .9)) + ')'; t.insertBefore(c, f); }
    f.style.transform = 'translateZ(' + (D / 2 + .5) + 'px) scale(.965)'; k.style.transform = 'rotateY(180deg) translateZ(' + (D / 2 + .5) + 'px) scale(.965)'; t.appendChild(k);
  }

  /* 디토 아이콘: 앱과 같은 1.5초. 다 누르면 입체로 두 바퀴 돌고 작은 하트가 퍼진다 (앱 디토 완료 화면과 같은 회전) */
  (function () {
    var b = $('.heart'), j = $('.jelly'), h = $('.hint'), ht = $('span', h), HOLD = 1500, t0 = 0, raf = 0, timer = 0, ox = 0, oy = 0, spin = null;
    thick(j, b.offsetWidth);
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

  /* 이럴 때 써요: 보이는 동안 7초마다 다음 상황으로. 직접 누르면 멈춘다 */
  (function () {
    var box = $('.tabs'), tabs = $$('button', box), i = 0, timer = 0, auto = !calm, seen = false;
    function show(k, focus) {
      i = (k + tabs.length) % tabs.length;
      tabs.forEach(function (b, m) { var on = m === i; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; $('#up' + m).hidden = !on; });
      var b = tabs[i], x = b.offsetLeft - (box.clientWidth - b.offsetWidth) / 2; if (box.scrollWidth > box.clientWidth) box.scrollTo({ left: x, behavior: calm ? 'auto' : 'smooth' });
      if (focus) b.focus(); run();
    }
    function run() { clearTimeout(timer); box.classList.toggle('auto', auto && seen); if (auto && seen) timer = setTimeout(function () { show(i + 1); }, 7000); }
    function pick(k, f) { auto = false; show(k, f); }
    tabs.forEach(function (b, m) { b.addEventListener('click', function () { pick(m); ga('use_case', { n: m + 1 }); }); });
    box.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); pick(i + d, true); } });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (s) { var v = s[0].isIntersecting; if (v === seen) return; seen = v; if (v) show(i); else run(); }, { threshold: .35 }).observe($('#use'));
  })();

  /* 젤리 스티커: 끌어서 옮긴다 */
  $$('.stk').forEach(function (s) {
    var x = 0, y = 0, sx, sy, on = false;
    s.addEventListener('pointerdown', function (e) { on = true; sx = e.clientX - x; sy = e.clientY - y; s.classList.add('hold'); try { s.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
    s.addEventListener('pointermove', function (e) { if (!on) return; x = e.clientX - sx; y = e.clientY - sy; s.style.setProperty('--x', x + 'px'); s.style.setProperty('--y', y + 'px'); });
    ['pointerup', 'pointercancel'].forEach(function (n) { s.addEventListener(n, function () { if (!on) return; on = false; s.classList.remove('hold'); if (!calm) s.animate([{ transform: 'none' }, { transform: 'scale(1.12,.86)' }, { transform: 'scale(.94,1.08)' }, { transform: 'none' }], { duration: 480, easing: 'ease-out' }); }); });
  });

  /* 우리가 바라는 것: 넘기는 만큼 하트가 돌고, 큰 글은 화면 위아래 끝에서 흐려진다 */
  (function () {
    var w = $('.why'), j = $('.jelly', w), L = $$('.why-t span', w), tick = false; thick(j, $('.big', w).offsetWidth);
    if (calm) return;
    function f() {
      tick = false; var r = w.getBoundingClientRect(), H = innerHeight; if (r.top > H || r.bottom < 0) return;
      j.style.transform = 'rotateY(' + (-r.top / (r.height - H) * 720) + 'deg)';
      L.forEach(function (s) { var b = s.getBoundingClientRect(), d = Math.abs((b.top + b.height / 2) / H - .5), v = Math.max(0, d - .3) * 60; s.style.filter = v > .3 ? 'blur(' + Math.min(14, v).toFixed(1) + 'px)' : ''; });
    }
    addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(f); } }, { passive: true }); f();
  })();

  /* 주파수: 교류를 누를수록 점이 켜지고 색이 바뀐다. 기준은 앱과 같다 (10점, 서로 다른 4일) */
  (function () {
    var w = $('.fq'), cv = $('canvas', w), c = cv.getContext('2d'), nm = $('.fq-s b', w), ln = $('.fq-s span', w), dl = $('.fq-d', w), box = $('.fq-b', w), bs = $$('button', box);
    var PAL = [['#8E919E', '#A5A3B4'], ['#2BC4A8', '#7BE5CF'], ['#5A5BF2', '#A79BFF'], ['#AA4AF4', '#FA97E2']], NX = 21, NY = 9, PK = [2, 6, 10, 14, 18], HT = [.45, .75, 1, .8, .5];
    var pts = 0, n = 0, day = 1, st = 0, lv = .16, to = .16, hit = 0, seen = false, raf = 0, done = false, one = document.createElement('button');
    one.type = 'button'; one.className = 'one';
    function mix(a, b, t) { var p = function (h, i) { return parseInt(h.substr(i, 2), 16); }; return 'rgb(' + [1, 3, 5].map(function (i) { return Math.round(p(a, i) + (p(b, i) - p(a, i)) * t); }).join() + ')'; }
    function draw(now) {
      var W = cv.clientWidth, d = Math.min(2, devicePixelRatio || 1), g = W / NX, H = g * NY, t = now / 1000, P = PAL[st];
      if (cv.width !== Math.round(W * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
      c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); lv += (to - lv) * (calm ? 1 : .06); hit *= .94;
      for (var x = 0; x < NX; x++) {
        var h = .12; PK.forEach(function (k, i) { h = Math.max(h, HT[i] * Math.max(0, 1 - Math.abs(x - k) / 2.4)); });
        h = Math.min(1, h * lv * (st === 3 ? 1.05 + .12 * Math.sin(t * 3) : 1 + .3 * Math.sin(t * 2 + x * .7)) + hit * .3 * Math.max(0, Math.sin(x * .9 + t * 9)));
        for (var y = 0; y < NY; y++) {
          var on = Math.max(0, Math.min(1, h * 5 - Math.abs(y - 4) + .5)), X = (x + .5) * g, Y = (y + .5) * g;
          c.globalAlpha = 1; c.fillStyle = '#2C2536'; c.beginPath(); c.arc(X, Y, g * .3, 0, 7); c.fill();
          if (on > .02) { c.globalAlpha = on; c.fillStyle = mix(P[0], P[1], .5 + .5 * Math.sin(x * .5 + y * .4 + t * .9)); c.beginPath(); c.arc(X, Y, g * (.3 + .06 * on), 0, 7); c.fill(); c.globalAlpha = on * .5; c.fillStyle = '#fff'; c.beginPath(); c.arc(X - g * .1, Y - g * .12, g * .07, 0, 7); c.fill(); }
        }
      }
      raf = seen && !calm ? requestAnimationFrame(draw) : 0;
    }
    function put(m) {
      st = pts >= 10 && n >= 4 ? 3 : pts >= 7 ? 2 : pts >= 4 ? 1 : 0; to = Math.max(.16, Math.min(1, pts / 10)); w.style.setProperty('--fc', PAL[st][1]);
      nm.textContent = done ? T.friend : T.stage[st]; ln.textContent = done ? '' : T.line[st]; dl.textContent = m ? T.day.replace('%d', day) + ', ' + m : T.day.replace('%d', day);
      if (st === 3 || done) { one.textContent = done ? T.again : T.send; if (!one.parentNode) { var had = box.contains(document.activeElement); box.replaceChildren(one); if (had) one.focus({ preventScroll: true }); } }
      else if (one.parentNode) box.replaceChildren.apply(box, bs);
      if (calm) requestAnimationFrame(draw);
    }
    bs.forEach(function (b, i) { b.addEventListener('click', function () { pts += +b.dataset.p; if (n) day += 1 + (n % 3); n++; hit = 1; put(T.act[i]); }); });
    one.addEventListener('click', function () { if (done) { done = false; pts = n = 0; day = 1; } else { done = true; hit = 1.6; ga('freq_friend'); } put(''); });
    new IntersectionObserver(function (s) { seen = s[0].isIntersecting; if (seen && !raf) raf = requestAnimationFrame(draw); }).observe(cv);
    put('');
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
