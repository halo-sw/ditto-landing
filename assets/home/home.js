/* ditto.place 첫 화면 동작 (2026-12-23): 디토 아이콘 꾹 누르기, 기능 둘러보기, 디토 스튜디오 티저 */
(function () {
  'use strict';
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var T = JSON.parse($('#t').textContent), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ga(n, p) { try { if (typeof gtag === 'function') gtag('event', n, p || {}); } catch (e) {} }

  /* 상단 메뉴바: 모양은 예전 랜딩의 섬 메뉴, 항목은 이 페이지의 구역. 지금 보는 곳을 메뉴에 표시한다 */
  function mark() {
    var y = innerHeight * .45, k = -1;      // 지금 화면 가운데를 지나는 구역 (맨 위에서는 '메뉴'라고 둔다)
    ['#platter', '#screens', '#studio'].forEach(function (s, i) { var r = $(s).getBoundingClientRect(); if (r.top < y && r.bottom > y) k = i + 1; });
    $$('#tabs a').forEach(function (a, i) { if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  addEventListener('scroll', mark, { passive: true });
  (function () {
    var RM = calm, clamp = function (x) { return Math.max(0, Math.min(1, x)); };
    var box = $('#xIsl'), btn = $('#xIslT'), label = $('#xIslL'), panel = $('#xIslP'); if (!box || !btn || !panel) return;
    var links = $$('#tabs a'), pic = $('.x-isl-pic', panel), open = false, tm = 0;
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
      clearTimeout(tm); tm = setTimeout(function () { label.textContent = open ? T.close : name(); }, RM ? 0 : open ? 250 : 620);
    }
    links.forEach(function (a, i) {
      a.style.setProperty('--i', i);
      if (a.dataset.e) a.insertAdjacentHTML('beforeend', '<i lang="en">' + a.dataset.e + '</i>');
      a.addEventListener('pointerenter', function () { if (open) preview(a); });
      a.addEventListener('focus', function () { if (open) preview(a); });
      a.addEventListener('click', function () { set(false); });
    });
    btn.addEventListener('click', function () { set(!open); });
    addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) { set(false); btn.focus(); } });
    document.addEventListener('pointerdown', function (e) { if (open && !box.contains(e.target)) set(false); });
    var tick = false; addEventListener('scroll', function () { if (tick) return; tick = true; requestAnimationFrame(function () { tick = false; if (!open) { var n = name(); if (label.textContent !== n) label.textContent = n; } }); }, { passive: true });
    panel.inert = true;
    $$('.x-isl-more a').forEach(function (x) { x.addEventListener('click', function () { set(false); }); });
    /* 마지막 판이 화면 위까지 올라오면 메뉴바를 숨긴다: 제목과 붙고, 받기 버튼도 이미 있다 */
    new IntersectionObserver(function (e) { document.documentElement.classList.toggle('in-end', e[0].isIntersecting); }, { rootMargin: '0px 0px -80% 0px' }).observe($('.end'));
    new IntersectionObserver(function (e) { document.documentElement.classList.toggle('at-end', e[0].isIntersecting); }).observe($('.foot'));
  })();

  /* 첫 화면: 마우스가 지나간 자리에 디토 오브제가 말랑하게 튀어나온다. 한 번에 셋까지(젤리 둘, 레트로 하나), 레트로는 나와서 작동한다.
     가만히 두면 하트 둘레에서 천천히. 로고, 하트, 글과는 겹치지 않는다 */
  (function () {
    var hero = $('.hero'), lay = $('.trail'), mark = $('.mark'), b = $('.heart'), kinds = [].slice.call($('#tr').content.children), J = kinds.filter(function (k) { return k.dataset.b === undefined; }), R = kinds.filter(function (k) { return k.dataset.b !== undefined; }), i = 0, lx = null, ly = 0, moved = -1e9, seen = true, lit = 0, root = document.documentElement, on = [], turn = 0;
    new IntersectionObserver(function (e) { root.classList.toggle('at-top', e[0].isIntersecting); }, { rootMargin: '-60px 0px 0px' }).observe(mark);
    function free(x, y, r) {
      var H = hero.getBoundingClientRect(), m = mark.getBoundingClientRect(), h = b.getBoundingClientRect(), t = $('.hero-t').getBoundingClientRect(), W = H.width;
      if (x < r + 6 || x > W - r - 6 || y < r + 6 || y > H.height - r - 6) return false; x += H.left; y += H.top;
      if (x > m.left - r && x < m.right + r && y < m.bottom + r) return false;                                                     // 로고
      if (Math.pow((x - h.left - h.width / 2) / (h.width / 2 + r * .72), 2) + Math.pow((y - h.top - h.height * .46) / (h.height / 2 + r * .72), 2) < 1) return false;     // 하트
      var c = $('.inks').getBoundingClientRect(); if (c.width && y > c.top - r - 4 && Math.abs(x - c.left - c.width / 2) < c.width / 2 + r) return false;   // 색 고르기
      if (y > t.top - r && Math.abs(x - t.left - t.width / 2) < t.width / 2 + r) return false;
      return !on.some(function (o) { return Math.hypot(o.x - x + H.left, o.y - y + H.top) < (o.r + r) * .92; });
    }
    function size(k) { var sm = innerWidth < 760; return k.dataset.b !== undefined ? (sm ? 100 : Math.min(208, innerWidth * .14)) : (sm ? 72 : Math.min(140, innerWidth * .095)); }
    function gone(o) {
      if (o.out) return; o.out = 1; on = on.filter(function (q) { return q !== o; }); clearInterval(o.t);
      if (calm) return o.el.remove();
      o.el.animate([{ transform: 'none', opacity: 1 }, { transform: 'scale(1.14,.86)', opacity: 1, offset: .4 }, { transform: 'scale(.1)', opacity: 0 }], { duration: 260, easing: 'ease-in', fill: 'forwards' }).onfinish = function () { o.el.remove(); };
    }
    function kind(n) { var c = Math.floor(n / 3), q = n % 3; return !R.length || q < 2 && J.length ? J[(c * 2 + q) % J.length] : R[c % R.length]; }   // 젤리 둘에 제품 하나씩
    function put(x, y, dx, dy, ms) {
      if (!kinds.length) return false;
      var k = kind(i), w = size(k), retro = k.dataset.b !== undefined; if (!free(x, y, w / 2)) return false; i++; [0, 1, 2].forEach(function (q) { var g = kind(i + q); new Image().src = (g.src || g.firstChild.src); });   // 다음 셋은 미리 받아 둔다
      var full = on.filter(function (o) { return o.retro === retro; }); if (full.length >= (retro ? 1 : 2)) gone(full[0]);
      var el = document.createElement('div'), n = k.cloneNode(true), o = { el: el, x: x, y: y, r: w / 2, retro: retro }, tilt = Math.max(-14, Math.min(14, dx * .4)); el.className = 'tw'; el.style.cssText = 'left:' + x + 'px;top:' + y + 'px;width:' + w + 'px;height:' + w + 'px;margin:' + -w / 2 + 'px'; el.appendChild(n); lay.appendChild(el); on.push(o);
      if (calm) return true;
      el.animate([{ transform: 'translate(' + -dx + 'px,' + -dy + 'px) scale(.1) rotate(' + -tilt * 2 + 'deg)', opacity: 0 }, { transform: 'translate(0,-10px) scale(.88,1.18) rotate(' + tilt + 'deg)', opacity: 1, offset: .38 }, { transform: 'scale(1.14,.86) rotate(' + tilt * .3 + 'deg)', offset: .6 }, { transform: 'translate(0,-5px) scale(.96,1.05)', offset: .8 }, { transform: 'none' }], { duration: 620, easing: 'ease-out' });
      if (retro) { var g = 0, act = function () { n.classList.toggle('go', ++g % 2 === 1); n.animate([{ transform: 'none' }, { transform: 'scale(1.06,.93)' }, { transform: 'translateY(-4%) scale(.97,1.04) rotate(-2deg)' }, { transform: 'none' }], { duration: 420, easing: 'ease-out' }); }; o.t = setInterval(act, 780); }
      setTimeout(function () { gone(o); }, ms); b.style.setProperty('--lit', 1); clearTimeout(lit); lit = setTimeout(function () { b.style.setProperty('--lit', 0); }, 500); b.dispatchEvent(new Event('nudge')); return true;
    }
    if (calm) { [[.12, .30], [.86, .30], [.14, .70]].forEach(function (q) { put(hero.clientWidth * q[0], hero.clientHeight * q[1], 0, 0, 0); }); return; }
    hero.addEventListener('pointermove', function (e) {
      var H = hero.getBoundingClientRect(), m = mark.getBoundingClientRect(), x = e.clientX - H.left, y = e.clientY - H.top;
      mark.style.setProperty('--mx', (e.clientX - m.left).toFixed() + 'px'); mark.style.setProperty('--my', (e.clientY - m.top).toFixed() + 'px'); if (e.pointerType !== 'mouse') return; moved = performance.now();
      if (lx === null) { lx = x; ly = y; return; }
      var dx = x - lx, dy = y - ly, d = Math.hypot(dx, dy); if (d < 150 || e.buttons) return; if (put(x, y, dx / d * 40, dy / d * 40, 2600)) { lx = x; ly = y; } else if (d > 260) { lx = x; ly = y; }
    });
    new IntersectionObserver(function (e) { seen = e[0].isIntersecting; }).observe(hero);
    function idle() {   // 하트 둘레의 정해진 자리를 돌아가며
      if (!seen || document.hidden || performance.now() - moved < 2200) return; var W = hero.clientWidth, H = hero.clientHeight, t = hero.getBoundingClientRect().top, h = b.getBoundingClientRect(), M = mark.getBoundingClientRect(), q;
      if (W < 1000) { var r = W < 760 ? 46 : 78, up = (M.bottom + h.top) / 2 - t, dn = Math.min(h.bottom - t + 8, $('.inks').getBoundingClientRect().top - t - r - 6); q = [[r + 10, up], [W - r - 10, dn], [W - r - 10, up], [r + 10, dn]]; }
      else { var l = (h.left + 0) / 2; q = [[l * .92, H * .30], [W - l * .80, H * .62], [l * .62, H * .72], [W - l * .98, H * .24]]; }
      for (var k = 0; k < 4; k++) { var a = q[(turn + k) % 4]; if (put(a[0], a[1], 0, 26, 4300)) { turn += k + 1; return; } }
      i++;   // 자리에 안 들어가는 오브제는 건너뛴다
    }
    [500, 900, 1300].forEach(function (m) { setTimeout(idle, m); }); setInterval(idle, 1450);
  })();

  /* 디토 아이콘: 앱과 같은 1.5초. 다 누르면 두 바퀴 돌고 작은 하트가 퍼진다. 하트는 실제 3D 모델(heart3d.js) */
  (function () {
    var b = $('.heart'), h = $('.hint'), ht = $('span', h), cv = $('canvas', b), H = window.HEART3D && HEART3D(cv), HOLD = 1500, t0 = 0, hold = false, timer = 0, ox = 0, oy = 0;
    var seen = true, raf = 0, last = 0, p = 0, press = 0, spin = null, mx = 0, my = 0, tx = 0, ty = 0, tw = 0, twv = 0, sq = 0, sqv = 0, pry = null, box = $('.inks'), dots = $$('button', box), names = null, ink = null, from = null, lv = 1;
    if (H) b.classList.add('on3d');
    /* 글 대신 보여 주는 안내: 하트가 저절로 꾹 눌리며 빛나고, 다 차면 한 바퀴 돈다. 몇 번 보여 주거나 직접 눌러 보면 멈춘다 */
    var demo = 0, shown = 0, near = false, next = performance.now() + 3200;
    function teach(n) {
      if (demo) { var d = (n - demo) / HOLD; if (d < 0) return 0; if (d < 1) { b.style.setProperty('--p', d); return .25 + d * .75; } stop(); next = n + 5200; go(1, 1300, false); sqv -= 1.4; return 0; }
      if (n > next && shown < 4 && !near && !spin) { shown++; demo = n; }
      return 0;
    }
    function stop() { demo = 0; b.style.setProperty('--p', 0); }
    b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'touch') return; near = true; if (demo) stop(); });
    b.addEventListener('pointerleave', function () { near = false; next = Math.max(next, performance.now() + 2500); });
    /* 눈에는 보이지 않고 화면을 소리로 듣는 분에게만 읽힌다 */
    function say(s) { ht.textContent = s; }
    function back(ms) { clearTimeout(timer); timer = setTimeout(function () { say(T.hold); }, ms); }
    function go(turns, ms, grow) { spin = { a: turns * Math.PI * 2, ms: ms, t: performance.now(), grow: grow }; }
    function frame(n) {
      raf = 0; var dt = Math.min(.04, (n - (last || n)) / 1000), s = n / 1000; last = n;
      if (hold) { p = Math.min(1, (n - t0) / HOLD); b.style.setProperty('--p', p); if (p >= 1) { hold = false; p = 0; b.style.setProperty('--p', 0); pop(); } }
      var tch = hold ? 0 : teach(n); press += ((hold ? .25 + p * .75 : tch) - press) * Math.min(1, dt * 9); mx += (tx - mx) * Math.min(1, dt * 6); my += (ty - my) * Math.min(1, dt * 6);
      var ry = -.05 + .20 * Math.sin(s * .9) + mx * .5 - press * .42, rx = .20 + .06 * Math.sin(s * .7) + my * .28 + press * .10, z = 1 - press * .12, sh = Math.max(0, press - .55) * .05;
      if (spin) { var q = Math.min(1, (n - spin.t) / spin.ms), e = 1 - Math.pow(1 - q, 3.4); ry += spin.a * (e - 1); z *= spin.grow ? .4 + .6 * Math.min(1, e * 1.05) : 1 + .1 * Math.sin(q * Math.PI); if (q >= 1) { spin = null; pry = null; } }
      // 젤리: 도는 속도만큼 뒤틀렸다가 출렁이며 돌아온다
      var v = pry === null || !dt ? 0 : (ry - pry) / dt; pry = ry;
      twv += ((Math.max(-.5, Math.min(.5, v * .045)) - tw) * 170 - twv * 11) * dt; tw += twv * dt; sqv += (-sq * 260 - sqv * 9) * dt; sq += sqv * dt;
      lv = Math.min(1, lv + dt / .85);
      H.draw({ ink: ink, from: from, lv: lv * lv * (3 - 2 * lv), ry: ry, rx: rx, rz: .02 * Math.sin(s * .8) + sh * Math.sin(s * 46), sx: z * (1 + sq + press * .07), sy: z * (1 - sq - press * .07), tw: tw, t: s });
      if (seen) raf = requestAnimationFrame(frame);
    }
    function still() { if (H) H.draw({ ink: ink, ry: -.04, rx: .22, t: 1 }); }
    /* 속 액체 색 고르기: 고르면 한 바퀴 돌며 새 색이 아래에서 차오르고, 아래쪽 작은 하트들도 같은 색이 된다. 이 기기에만 기억한다 */
    var small = $$('img.mini').filter(function (m) { return !b.contains(m); }), old = small.map(function (m) { return m.getAttribute('src'); }), pen = null;
    function paint(k, w, h) {      // 같은 3D 모델로 작은 그림을 찍는다
      if (!pen) { pen = document.createElement('canvas'); pen.h3 = HEART3D(pen); }
      if (!pen.h3) return ''; pen.h3.draw({ w: w, h: h, pad: 1.06, ink: k, ry: -.04, rx: .22, t: 1 }); return pen.toDataURL();
    }
    function pick(d, first) {
      if (!first && d.getAttribute('aria-pressed') === 'true') { if (!calm) { sqv -= 1.6; } return; }
      names = d.dataset.ink.split(','); if (lv > .4) from = ink; ink = HEART3D_INK(names); lv = first || calm ? 1 : 0;
      dots.forEach(function (x) { x.setAttribute('aria-pressed', x === d); }); box.style.setProperty('--i', dots.indexOf(d)); [b, box].forEach(function (x) { x.style.setProperty('--glow', d.dataset.glow); });
      if (!first && !calm && box.animate) box.animate([{ scale: '1' }, { scale: '1.12 .92', offset: .4 }, { scale: '1' }], { duration: 380, easing: 'ease-out', pseudoElement: '::before' });
      if (hop) hop(ink, d.dataset.glow);
      if (d === dots[0]) small.forEach(function (m, i) { m.src = old[i]; });
      else { var u = paint(ink, 720, 460); if (u) small.forEach(function (m) { m.src = u; }); }
      if (first) return; try { localStorage.setItem('ditto-heart', dots.indexOf(d)); } catch (e) {} ga('heart_color', { color: d.getAttribute('aria-label') });
      if (calm) still(); else { go(1, 1200, false); sqv -= 1.6; }
    }
    /* 디토 카드의 하트: 올리면 통통 튀고, 누르면 한 바퀴 돌며 다른 색으로 */
    var hop = H && (function () {
      var c = $('.hop'), v = $('canvas', c), sh = $('i', c), G = null, over = false, on = false, raf = 0, last = 0, y = 0, vy = 0, rest = 0, sq = 0, sqv = 0, a = 0, k = null, was = null, lv = 1, cur = 0;
      function draw(s) { var e = lv * lv * (3 - 2 * lv); G.draw({ pad: 1.77, ink: k, from: was, lv: e, ry: -.04 + a, rx: .22 - Math.min(.12, y * .002), sx: 1 + sq, sy: 1 - sq, t: s }); v.style.transform = 'translateY(' + (-y).toFixed(1) + 'px)'; sh.style.transform = 'scale(' + (1 - Math.min(.45, y * .008)).toFixed(3) + ')'; }
      function tick(n) {
        raf = 0; var dt = Math.min(.033, (n - (last || n)) / 1000); last = n;
        if (y > 0 || vy > 0) { vy -= 1900 * dt; y += vy * dt; if (y <= 0) { y = 0; sqv += Math.min(5, -vy * .010); vy = 0; rest = .09; } }
        else if (over) { rest -= dt; if (rest <= 0) { vy = 390; sqv -= 2.2; } }
        sqv += (-sq * 420 - sqv * 13) * dt; sq += sqv * dt; sq = Math.max(-.2, Math.min(.2, sq)); a += -a * Math.min(1, dt * 4.6); lv = Math.min(1, lv + dt / .6);
        draw(n / 1000);
        if (on && (over || y > 0 || vy > 0 || Math.abs(sq) + Math.abs(sqv) * .05 > .003 || Math.abs(a) > .004 || lv < 1)) raf = requestAnimationFrame(tick); else last = 0;
      }
      function wake() { if (G && on && !raf) raf = requestAnimationFrame(tick); }
      function set(ink, glow, slow) { was = slow ? k : null; k = ink; lv = slow ? 0 : 1; c.style.setProperty('--glow', glow); }
      c.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch' && !calm) { over = true; rest = 0; wake(); } }); c.addEventListener('pointerleave', function () { over = false; });
      c.addEventListener('click', function () {
        if (!G) return; var i = Math.floor(Math.random() * (dots.length - 1)); if (i >= cur) i++; cur = i; var d = dots[i];
        set(HEART3D_INK(d.dataset.ink.split(',')), d.dataset.glow, !calm); ga('heart_card', { color: d.getAttribute('aria-label') });
        if (calm) return draw(1); a = -Math.PI * 2; vy = Math.sqrt(2 * 1900 * Math.max(6, 46 - y)); y = Math.max(y, .1); sqv -= 2.4; wake();
      });
      new IntersectionObserver(function (e) { on = e[0].isIntersecting; if (on && !G) { G = HEART3D(v); if (G) { c.classList.add('on3d'); draw(1); } } wake(); }, { rootMargin: '120px' }).observe(c);
      addEventListener('resize', function () { if (G && !raf) draw(1); });
      return function (ink, glow) { cur = dots.findIndex(function (d) { return d.getAttribute('aria-pressed') === 'true'; }); set(ink, glow); if (G && !raf) draw(1); };
    })();
    if (H) { box.hidden = false; dots.forEach(function (d) { $('img', d).src = paint(HEART3D_INK(d.dataset.ink.split(',')), 176, 113); }); var sv = 0; try { sv = +localStorage.getItem('ditto-heart') || 0; } catch (e) {} pick(dots[sv] || dots[0], true); dots.forEach(function (d) { d.addEventListener('click', function () { pick(d); }); });
      box.addEventListener('keydown', function (e) { var m = { ArrowRight: 1, ArrowLeft: -1 }[e.key], i = dots.indexOf(document.activeElement); if (!m || i < 0) return; e.preventDefault(); var d = dots[(i + m + dots.length) % dots.length]; d.focus(); pick(d); }); }
    if (H && !calm) {
      go(1.5, 1900, true); raf = requestAnimationFrame(frame);
      new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen && !raf) { last = 0; pry = null; raf = requestAnimationFrame(frame); } }).observe(b);
      if (matchMedia('(hover: hover)').matches) $('.hero').addEventListener('pointermove', function (e) { var r = b.getBoundingClientRect(); tx = Math.max(-1, Math.min(1, (e.clientX - r.left - r.width / 2) / innerWidth * 2)); ty = Math.max(-1, Math.min(1, (e.clientY - r.top - r.height / 2) / innerHeight * 2)); });
    } else { still(); addEventListener('resize', still); }
    /* 3D를 그리지 않을 때(움직임 줄이기, WebGL 없는 기기)는 시간만 잰다 */
    function plain(n) { if (!hold) return; p = Math.min(1, (n - t0) / HOLD); b.style.setProperty('--p', p); if (p < 1) return requestAnimationFrame(plain); hold = false; b.style.setProperty('--p', 0); pop(); }
    function down() { if (hold) return; stop(); shown = 9; hold = true; load(); p = 0; clearTimeout(timer); say(T.holding); t0 = performance.now(); if (!H || calm) requestAnimationFrame(plain); }
    function up() { if (!hold) return; hold = false; p = 0; b.style.setProperty('--p', 0); sqv += .9; say(T.early); back(2200); }
    function pop() {
            say(T.done); back(3200); ga('hero_ditto');
      try { if (navigator.vibrate) navigator.vibrate([18, 40, 26]); } catch (e) {}
      if (calm) return;
      if (H) { go(2, 2100, false); sqv -= 2.4; }
      jelly();
    }

    /* 젤리 스티커들이 하트에서 튀어나와 첫 화면 바닥에 말랑하게 떨어지고, 조금 있다 하나씩 뽁 사라진다 */
    var lay = $('.bits'), kinds = [].slice.call($('#bit').content.children), J = [], jf = 0, jl = 0, turnOf = 0, ready = false;
    function load() { if (ready || calm) return; ready = true; kinds.forEach(function (k) { new Image().src = k.src; }); }
    function jelly() {
      if (!kinds.length) return;
      var B = b.getBoundingClientRect(), A = lay.getBoundingClientRect(), n = innerWidth < 760 ? 9 : 14, x0 = B.left - A.left + B.width / 2, y0 = B.top - A.top + B.height * .45, big = Math.min(1, .62 + innerWidth / 3600);
      for (var i = 0; i < n; i++) {
        var el = kinds[turnOf++ % kinds.length].cloneNode(), u = (i + .5) / n * 2 - 1, s = (70 + Math.random() * 44) * big; el.style.width = s + 'px'; lay.appendChild(el);
        J.push({ el: el, s: s, x: x0 + u * B.width * .22, y: y0, vx: u * (A.width * .30 + 120) * (.75 + Math.random() * .5), vy: -(780 + Math.random() * 420) * (1.08 - Math.abs(u) * .3), a: Math.random() * 60 - 30, va: (Math.random() - .5) * 620, q: -.35, vq: 0, wait: i * 22, floor: 4 + Math.random() * 26, end: 2500 + i * 110 + Math.random() * 120, age: 0 });
      }
      if (!jf) { jl = 0; jf = requestAnimationFrame(fall); }
    }
    function fall(n) {
      var dt = Math.min(.034, (n - (jl || n)) / 1000), W = lay.clientWidth, H = lay.clientHeight; jl = n;
      J = J.filter(function (o) {
        o.age += dt * 1000; if (o.age < o.wait) { o.el.style.opacity = 0; return true; }
        o.vy += 2300 * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.a += o.va * dt;
        var g = H - o.s * .45 - o.floor, r = o.s / 2;
        if (o.y > g) { o.y = g; if (o.vy > 90) { o.vq += Math.min(9, o.vy / 130); o.vy *= -.52; o.va = -o.va * .45 + o.vx * .25; } else o.vy = 0; o.vx *= .72; }
        if (o.vy === 0) { o.vx *= .9; o.va *= .86; o.a += (Math.round(o.a / 360) * 360 - o.a) * Math.min(1, dt * 7); }       // 멈추면 오뚝이처럼 바로 선다
        if (o.x < r && o.vx < 0 || o.x > W - r && o.vx > 0) { o.vx *= -.6; o.vq += 2; }
        o.vq += (-o.q * 420 - o.vq * 10) * dt; o.q += o.vq * dt;                                                               // 눌렸다 펴지는 젤리
        var left = o.end - o.age, z = Math.min(1, (o.age - o.wait) / 140), p = left < 200 ? (left > 110 ? 1 + (200 - left) / 90 * .22 : 1.22 * Math.max(0, left / 110)) : 1, q = Math.max(-.4, Math.min(.42, o.q));
        if (left <= 0) { o.el.remove(); return false; }
        o.el.style.opacity = 1; o.el.style.transform = 'translate(' + (o.x - r) + 'px,' + (o.y - r + q * r * .7) + 'px) scale(' + (z * p * (1 + q)) + ',' + (z * p * (1 - q)) + ') rotate(' + o.a + 'deg)';
        return true;
      });
      jf = J.length ? requestAnimationFrame(fall) : 0;
    }
    addEventListener('load', function () { setTimeout(load, 1500); });
    b.addEventListener('pointerdown', function (e) { if (e.button) return; ox = e.clientX; oy = e.clientY; try { b.setPointerCapture(e.pointerId); } catch (x) {} down(); });
    b.addEventListener('pointermove', function (e) { if (hold && Math.hypot(e.clientX - ox, e.clientY - oy) > 24) up(); });
    ['pointerup', 'pointercancel', 'blur'].forEach(function (n) { b.addEventListener(n, up); });
    b.addEventListener('nudge', function () { if (!hold && !spin) sqv -= .7; });
    b.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    b.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (!e.repeat) down(); } });
    b.addEventListener('keyup', function (e) { if (e.key === ' ' || e.key === 'Enter') up(); });
  })();

  /* 주파수 파형: 앱의 DotMatrixWave(DittoTab.swift)를 그대로 옮김. 17열 9행, 봉우리 위로 파동이 흐르고 끝 점은 반달처럼 차오른다.
     단계 0 고요함, 1 선명함, 2 곧 열림(빛이 1.6초로 숨 쉰다), 3 열림(모든 열이 한 박자) */
  var WAVE = (function () {
    var HALF = [-1, -1, 0, 0, 2, 0, 1, 0, 3, 0, 1, 0, 2, 0, 0, -1, -1], NX = 17, NY = 9, MID = 4, PI2 = Math.PI * 2;
    var rgb = function (h) { var n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
    var mix = function (a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }, css = function (c, a) { return 'rgba(' + c.map(Math.round).join() + ',' + (a === undefined ? 1 : a) + ')'; };
    var PAL = [['#8E919E', '#7A7E8C', '#A3A6B2', '#6E7280'], ['#2BC4A8', '#1FB59A', '#4FD6BE', '#23A894', '#3CCFB5'], ['#5A5BF2', '#4B4FD8', '#6366F1', '#4446D0', '#6E70F5'], ['#D3B0FF', '#C79BFF', '#AA4AF4', '#E2BDFF', '#B98CFF']].map(function (p) { return p.map(rgb); });
    var PINK = rgb('#FA97E2'), LILAC = rgb('#C79BFF'), WHITE = [255, 255, 255], BLACK = [0, 0, 0];
    function tint(st, x, r, breath, t) {
      var seed = (x * 7 + r * 13) % 11, drift = .5 + .5 * Math.sin(t * PI2 / (5 + seed % 4) + seed * 1.3), P = PAL[st], i = seed % P.length, c = mix(P[i], P[(i + 1) % P.length], drift * .85), u = x / (NX - 1);
      return st === 3 ? mix(c, PINK, Math.max(0, u - .6) * .9) : st === 2 ? mix(c, LILAC, u * .5 * breath) : c;
    }
    function tall(st, x, t, sig, grow) {
      if (HALF[x] < 0) return -1; var h = HALF[x] * grow; if (calm) return h;
      var m = [[.6, .9, 3.4], [.8 + .4 * sig, 1.1, 3 - 1.2 * sig], [1.25, 1.3, 1.6], [.9, 0, 2.2]][st], u = x / (NX - 1), ph = t / m[2] - u * m[1];
      return Math.max(0, h + m[0] * (.68 * Math.sin(PI2 * ph) + .32 * Math.sin(PI2 * (ph * 2.3 + u * .7))));
    }
    // o: a, b 단계를 k만큼 섞는다. sig 세기(0~1), grow 봉우리 크기, kick 누른 순간의 튐
    // SPEED: 앱 시계보다 빠르게 (12-23 사용자 '좀 느린 것 같다')
    var SPEED = 1.9;
    return function (cv, t, o) {
      t *= SPEED;
      var c = cv.getContext('2d'), W = cv.clientWidth, H = cv.clientHeight, d = Math.min(3, devicePixelRatio || 1), pad; if (!W) return;
      if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
      c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); pad = W * (+cv.dataset.p || 0); c.translate(pad, pad); W -= pad * 2; H -= pad * 2;      // 가장자리 여백 = 빛이 잘리지 않게
      var gx = W / NX, gy = H / NY, R = Math.min(gx, gy) * .42, breath = calm ? .5 : .5 + .5 * Math.sin(t * PI2 / 1.6), near = (o.a === 2 ? 1 - o.k : 0) + (o.b === 2 ? o.k : 0), hs = [], x, r;
      for (x = 0; x < NX; x++) { var A = tall(o.a, x, t, o.sig, o.grow), B = tall(o.b, x, t, o.sig, o.grow); hs.push(A < 0 ? -1 : A + (B - A) * o.k + (o.kick || 0) * (.6 + .6 * Math.sin(x * 1.7 + t * 9))); }
      function each(f) { for (x = 0; x < NX; x++) for (r = 0; r < NY; r++) f(x, r, gx * (x + .5), gy * (r + .5), R * (.34 + .66 * (1 - Math.abs(r - MID) / MID)), hs[x] < 0 ? 0 : Math.max(0, Math.min(1, hs[x] - Math.abs(r - MID) + 1))); }
      function col() { return mix(tint(o.a, x, r, breath, t), tint(o.b, x, r, breath, t), o.k); }
      if (near > .01) each(function (_, __, X, Y, q, l) { if (!l) return; var g = R * 4.4, G = c.createRadialGradient(X, Y, 0, X, Y, g), k = col(); [[0, .30], [.25, .24], [.5, .11], [.75, .03], [1, 0]].forEach(function (s) { G.addColorStop(s[0], css(k, (.18 + .42 * breath) * l * near * s[1])); }); c.fillStyle = G; c.beginPath(); c.arc(X, Y, g, 0, 7); c.fill(); });
      c.fillStyle = 'rgba(0,0,0,.08)'; c.beginPath(); each(function (_, __, X, Y, q, l) { if (l < .98) { c.moveTo(X + q, Y); c.arc(X, Y, q, 0, 7); } }); c.fill();
      each(function (_, y, X, Y, q, l) {
        if (l <= .02) return; var k = col(), G = css(k); if (q >= 3) { G = c.createLinearGradient(X - q, Y - q, X + q, Y + q); G.addColorStop(0, css(mix(k, WHITE, .42))); G.addColorStop(.5, css(k)); G.addColorStop(1, css(mix(k, BLACK, .12))); }      // 앱처럼 작은 점은 단색
        c.fillStyle = G; if (l >= .98) { c.beginPath(); c.arc(X, Y, q, 0, 7); c.fill(); return; }
        c.save(); c.beginPath(); c.arc(X, Y, q, 0, 7); c.clip(); c.beginPath(); c.arc(X, Y + (1 - l) * q * 2 * (y < MID ? 1 : -1), q, 0, 7); c.fill(); c.restore();      // 가운데 쪽부터 반달처럼 차오른다
      });
    };
  })();

  /* 소개 카드의 주파수: 앱의 '라이브 주파수' 카드 그대로. 네 단계를 지나 열리면 친구 신청 버튼으로 바뀐다 */
  (function () {
    var cv = $('canvas.freq'), card = $('.live'), HOLD = [1, 1.3, 1.7, 3.6], FADE = .45, st = 0, at = 0, seen = false, raf = 0, last = 0; if (!cv) return;
    function draw(n) {
      raf = 0; { last = n; var t = n / 1000; if (!at) at = t; var k = Math.max(0, Math.min(1, (t - at - HOLD[st]) / FADE)); if (k >= 1) { st = (st + 1) % 4; at = t; k = 0; }
        card.classList.toggle('ask', !calm && st === 3 && t - at > 1.2 && t - at < HOLD[3] - .1);
        WAVE(cv, t, calm ? { a: 3, b: 3, k: 0, sig: 1, grow: 1 } : { a: st, b: (st + 1) % 4, k: k * k * (3 - 2 * k), sig: .7, grow: 1 }); }
      if (seen && !calm) raf = requestAnimationFrame(draw);
    }
    new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen && !raf) { at = 0; raf = requestAnimationFrame(draw); } }).observe(cv);
  })();

  /* 기능 둘러보기: 탭을 누르면 장면이 처음부터 다시 움직인다. 저절로 넘어가다가, 사용자가 고르면 멈춘다 */
  (function () {
    var s = $('.tour'), tabs = $$('[role=tab]', s), ps = $$('.tp', s), LEN = [7200, 5400, 6400, 6400, 5800], n = tabs.length, i = 0, left = LEN[0], last = 0, seen = false, auto = !calm, raf = 0;
    function go(k, hand) {
      i = (k + n) % n; left = LEN[i];
      tabs.forEach(function (b, m) { b.setAttribute('aria-selected', m === i); b.tabIndex = m === i ? 0 : -1; }); ps.forEach(function (p, m) { p.classList.toggle('on', m === i); });
      if (hand) auto = false;
      var row = tabs[0].parentNode; row.scrollTo({ left: tabs[i].offsetLeft - row.offsetLeft - (row.clientWidth - tabs[i].offsetWidth) / 2, behavior: calm ? 'auto' : 'smooth' });
    }
    function tick(t) { raf = 0; if (!seen || !auto) return; var hold = s.matches('.tps:hover') || !!s.querySelector('.tps:hover,.tb :focus-visible'); if (!hold) left -= Math.min(100, t - (last || t)); last = t; if (left <= 0) go(i + 1); raf = requestAnimationFrame(tick); }
    tabs.forEach(function (b, m) {
      b.addEventListener('click', function () { go(m, true); ga('tour_tab', { tab: m }); });
      b.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); go(i + d, true); tabs[i].focus(); } });
    });
    // 화면에 들어올 때 장면을 처음부터
    new IntersectionObserver(function (e) { var was = seen; seen = e[0].isIntersecting; if (seen && !was) { ps[i].classList.remove('on'); void s.offsetWidth; left = LEN[i]; ps[i].classList.add('on'); last = 0; if (auto && !raf) raf = requestAnimationFrame(tick); } }, { threshold: .25 }).observe($('.tps', s));
  })();

  /* 디토 스튜디오 티저: 화면에 들어오면 위젯이 흐린 편집 화면 위로 떠오른다 */
  // 보이는 동안 카드 색이 핸들 색으로 천천히 바뀐다 (동작 줄이기에서는 그대로)
  (function () {
    var c = $('.st-c'), w = $('.st-w'), n = 0, id = 0, calm = matchMedia('(prefers-reduced-motion:reduce)');
    new IntersectionObserver(function (e) {
      var on = e[e.length - 1].isIntersecting; clearInterval(id); id = 0;
      if (on) { c.classList.add('on'); if (!calm.matches) id = setInterval(function () { w.dataset.c = n = (n + 1) % 5; }, 2400); }
    }, { threshold: .4 }).observe(c);
  })();

  /* 하단 문장: 짝이 맞는 동사와 명사가 제자리에서 차례로 바뀐다(듣는 → 찍은, 노래를 → 사진을). 읽을 틈을 준 뒤 글자 셋이 오브제로 튀어 올랐다가 돌아온다(wabi.ai 방식).
     글자에 마우스를 올리면 그 글자가 오브제로, 문장을 누르면 다음 문장으로 */
  (function () {
    var h = $('.end h2'), x = $('.x', h), S = JSON.parse(h.dataset.set).map(function (s) { return [s[0].split(' '), s[1]]; }), i = 0, last = {}, id = [], seen = false, C = [], W = [];
    var later = function (f, t) { id.push(setTimeout(f, t)); }, clear = function () { id.forEach(clearTimeout); id = []; };
    function fill(b, s) {                                                   // 낱말 칸에 글자마다 칸을 만들고 제 너비를 재어 둔다
      b.dataset.t = s; b.textContent = ''; s.split('').forEach(function (g) { var c = document.createElement('span'), t = document.createElement('i'); c.className = 'ch'; t.textContent = g; c.appendChild(t); b.appendChild(c); });
      C = [].slice.call(x.querySelectorAll('.ch')); size();
    }
    function size() { var f = parseFloat(getComputedStyle(h).fontSize); C.forEach(function (c) { c.style.setProperty('--w', (c.firstChild.offsetWidth / f).toFixed(4) + 'em'); }); }
    function still() { W.forEach(function (b, k) { b.className = 'sl'; b.style.width = ''; if (b.dataset.t !== S[i][0][k]) fill(b, S[i][0][k]); }); }   // 바뀌다 멈췄으면 지금 문장으로 맞춘다
    x.textContent = ''; S[0][0].forEach(function (s, k) { if (k) x.appendChild(document.createTextNode(' ')); var b = document.createElement('span'); b.className = 'sl'; x.appendChild(b); W.push(b); fill(b, s); });
    function on(c, ms) {
      if (!S[i][1].length) return;
      clearTimeout(c.off); if (c.classList.contains('on')) last[c.dataset.o] = performance.now(); else {
        var now = performance.now(), use = C.filter(function (q) { return q.classList.contains('on'); }).sort(function (a, b) { return last[a.dataset.o] - last[b.dataset.o]; });
        var u = S[i][1].filter(function (q) { return !last[q] || now - last[q] > 2000; }).sort(function (a, b) { return (last[a] || 0) - (last[b] || 0); })[0];
        if (!u) return; if (use.length > 2) { clearTimeout(use[0].off); use[0].classList.remove('on'); }   // 글이 읽히게 한 번에 셋까지
        last[u] = now; c.dataset.o = u;                                        // 2초 안에 나온 그림은 쉬고, 가장 오래전에 나온 것부터
        var im = c.querySelector('img') || c.appendChild(new Image()); im.alt = ''; im.src = u; c.style.setProperty('--r', (Math.random() * 16 - 8).toFixed(1) + 'deg'); im.offsetWidth; c.classList.add('on');
      }
      if (ms) c.off = setTimeout(function () { c.classList.remove('on'); }, ms);
    }
    function pick() {                                                       // 바뀌는 낱말에서만, 서로 붙지 않은 글자를 셋까지 섞어 고른다
      var a = C.map(function (_, k) { return k; }).filter(function (k) { var w = W.indexOf(C[k].parentNode); return S.some(function (q) { return q[0][w] !== S[0][0][w]; }); }), best = [];
      for (var t = 0; t < 12 && best.length < 3; t++) { var o = []; a.sort(function () { return Math.random() - .5; }).forEach(function (k) { if (o.length < 3 && o.every(function (q) { return Math.abs(q - k) > 1; })) o.push(k); }); if (o.length > best.length) best = o; }   // 자리를 잘못 뽑아 둘만 나오는 일이 없게
      return best;
    }
    function beat(d) { later(function () { pick().forEach(function (k, q) { var c = C[k]; later(function () { on(c, 850); }, q * 85); }); }, d); later(next, d + 2100); }
    function swap(b, s) {                                                   // 낱말 하나: 위로 빠지고, 칸 너비가 맞춰지며 새 낱말이 아래에서 올라온다
      b.style.width = b.offsetWidth + 'px'; b.classList.add('out');
      later(function () { var a = b.style.width; b.className = 'sl pre'; b.style.width = ''; fill(b, s); var z = b.offsetWidth; b.style.width = a; b.offsetWidth; b.className = 'sl'; b.style.width = z + 'px'; later(function () { b.style.width = ''; }, 440); }, 170);
    }
    function next() {
      clear(); still(); C.forEach(function (c) { clearTimeout(c.off); c.classList.remove('on'); }); i = (i + 1) % S.length; var q = 0;
      W.forEach(function (b, k) { var s = S[i][0][k]; if (s !== b.dataset.t) later(function () { swap(b, s); }, 140 * q++); }); beat(1500);
    }
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(size); if (calm) return;
    new IntersectionObserver(function (e) { var v = e[e.length - 1].isIntersecting; if (v === seen) return; seen = v; clear(); still(); if (v) beat(900); }, { threshold: .5 }).observe(h);
    new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { o.disconnect(); S.forEach(function (s) { s[1].forEach(function (u) { new Image().src = u; }); }); } }, { rootMargin: '1200px 0px' }).observe(h);
    document.addEventListener('visibilitychange', function () { clear(); still(); if (!document.hidden && seen) beat(900); });
    x.addEventListener('pointerover', function (e) { var c = e.pointerType === 'mouse' && e.target.closest('.ch'); if (c) on(c, 850); });
    h.addEventListener('click', next);
  })();
})();

/* 친구에게 링크 보내기: 휴대폰은 공유 창, 안 되면 복사 */
(() => {
  const b = document.querySelector('.send'); if (!b) return; const s = b.firstElementChild, t0 = s.textContent; let k;
  b.addEventListener('click', async () => {
    const url = b.dataset.url;
    if (navigator.share && matchMedia('(pointer:coarse)').matches) { try { await navigator.share({ title: document.title, url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
    try { await navigator.clipboard.writeText(url); s.textContent = b.dataset.sent; } catch (e) { s.textContent = url; }
    clearTimeout(k); k = setTimeout(() => { s.textContent = t0; }, 2400);
  });
})();
