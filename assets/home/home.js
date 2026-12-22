/* ditto.place 첫 화면 동작 (2026-12-23): 디토 아이콘 꾹 누르기, 앱 화면 넘기기, 안드로이드 알림 신청 */
(function () {
  'use strict';
  var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var T = JSON.parse($('#t').textContent), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ga(n, p) { try { if (typeof gtag === 'function') gtag('event', n, p || {}); } catch (e) {} }

  /* 머리말: 내리면 흰 바탕 */
  var top = $('.top'), onTop = function () { top.classList.toggle('on', scrollY > 24); };
  addEventListener('scroll', onTop, { passive: true }); onTop();

  /* 디토 아이콘: 앱과 같은 1.5초. 다 누르면 부풀었다가 작은 하트로 터진다 */
  (function () {
    var b = $('.heart'), j = $('.jelly'), h = $('.hint'), ht = $('span', h), HOLD = 1500, t0 = 0, raf = 0, timer = 0, ox = 0, oy = 0;
    function say(s) { ht.textContent = s; }
    function back(ms) { clearTimeout(timer); timer = setTimeout(function () { say(T.hold); }, ms); }
    function set(p) { h.style.setProperty('--p', p); if (!calm) j.style.transform = 'scale(' + (1 + p * .05) + ',' + (1 + p * .025) + ')'; }
    function tick(n) {
      var p = Math.min(1, (n - t0) / HOLD); set(p);
      if (p < 1) { raf = requestAnimationFrame(tick); return; }
      raf = 0; pop();
    }
    function down() { if (raf) return; clearTimeout(timer); say(T.holding); t0 = performance.now(); raf = requestAnimationFrame(tick); }
    function up() { if (!raf) return; cancelAnimationFrame(raf); raf = 0; settle(); say(T.early); back(2200); }
    function settle() {
      var from = j.style.transform; set(0); j.style.transform = '';
      if (!calm && from) j.animate([{ transform: from }, { transform: 'scale(.98,1.015)' }, { transform: 'none' }], { duration: 420, easing: 'ease-out' });
    }
    function pop() {
      say(T.done); back(3200); set(0); j.style.transform = ''; ga('hero_ditto');
      try { if (navigator.vibrate) navigator.vibrate([18, 40, 26]); } catch (e) {}
      if (calm) return;
      j.animate([{ transform: 'scale(1.05,1.025)' }, { transform: 'scale(1.12,1.1)', offset: .18 }, { transform: 'scale(.94,.97)', offset: .42 }, { transform: 'scale(1.03,1.01)', offset: .7 }, { transform: 'none' }], { duration: 900, easing: 'ease-out' });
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
      i = (k + n) % n;
      sets.forEach(function (g) { [].forEach.call(g.children, function (c, m) { c.classList.toggle('on', m === i); }); });
      dots.forEach(function (d, m) { d.setAttribute('aria-current', m === i); });
      [i + 1, i - 1].forEach(function (m) { var im = $$('.ph img', s)[(m + n) % n]; if (im) im.loading = 'eager'; });
    }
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
      $$('a.pill').forEach(function (a) { a.textContent = a.classList.contains('s') ? T.andShort : T.andLong; a.href = '#'; a.setAttribute('role', 'button'); a.addEventListener('click', open); });
      $$('.act [data-and]').forEach(function (b) { b.hidden = true; });
    }
  })();
})();
