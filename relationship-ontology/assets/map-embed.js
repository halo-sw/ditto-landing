// 랜딩 안에 넣는 관계 지도 한 장. 그림은 /relationship-ontology/ 페이지와 같다. 국문과 영문이 함께 쓴다
(function(){
  const box = document.getElementById('ro'); if (!box) return;
  const en = document.documentElement.lang === 'en', $ = id => document.getElementById(id), reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const BASE = '/relationship-ontology/', SLUG = { uni: 'chaewon', high: 'siwoo' }, BALL = ['invite', 'ditto', 'group', 'comment', 'guest', 'reaction'], DAYS = 180;
  const TX = en ? { names: ['Became friends', 'Ditto', 'Group chat', 'Comment', 'Guestbook', 'Reaction'], play: 'Play', pause: 'Pause', again: 'Replay', tap: n => `Tap a person to see how they met ${n}.`, alone: n => `Without Ditto!, ${n} keeps only the friends they already knew.` }
    : { names: ['친구 맺기', '디토', '그룹 대화', '댓글', '방명록', '댓글 리액션'], play: '재생', pause: '멈춤', again: '다시 재생', tap: n => `사람을 누르면 ${S.J(n, '과', '와')} 친해진 과정이 나와요`, alone: n => `디토가 없으면 ${n}에게는 원래 알던 사람만 남아요` };
  const st = { pk: 'uni', world: 'with' }, on = {}; BALL.forEach(t => { on[t] = true; });
  const cv = $('roCv'), ctx = cv.getContext('2d'), DSZ = { invite: 3.4, ditto: 4.2, group: 3.1, comment: 2.9, guest: 2.9, reaction: 2.1 };
  let S = null, r = null, T = 0, W = 0, H = 0, yaw = .4, pitch = -.18, drag = null, hits = [], focus = null, playing = false, seen = false, started = false, raf = 0, last = 0;
  const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
  const isFr = (id, s) => st.world === 'without' || s.p[id].fr;
  const shown = (id, s) => { const p = r.people[id], q = s.p[id]; return !p.hidden && (st.world === 'without' ? p.kind === 'known' && q.lo > 0 : q.fr || (p.kind === 'fof' && q.vis)); };
  function draw(){
    const dpr = Math.min(2, devicePixelRatio || 1), s = r.snap[Math.min(r.snap.length - 1, Math.floor(T))], W0 = st.world === 'without';
    W = cv.clientWidth; H = cv.clientHeight; if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cx = Math.cos(pitch), sx = Math.sin(pitch), RX = Math.min(W * .45, H * .72), RY = H * .45, small = W < 600, F = focus, K = getComputedStyle(cv).fontFamily;
    const at = (x, y, z) => { const X = x * cy + z * sy, Z = z * cy - x * sy, Y = y * cx - Z * sx, Z2 = Z * cx + y * sx, k = 1.4 / (1.55 - Z2 * .35); return [W / 2 + X * RX * k * 1.12, H / 2 + Y * RY * k * 1.2, Z2, k]; };
    const pos = {}, rr = {};
    r.ids.forEach(id => { const p = r.people[id], q = s.p[id], tg = isFr(id, s) ? .92 - .5 * Math.min(1, (W0 ? q.Ho : q.Hw) / 260) : 1; p.rad = p.rad ? p.rad + (tg - p.rad) * (reduce ? 1 : .08) : tg; rr[id] = p.rad; if (shown(id, s)) pos[id] = at(p.dir[0] * p.rad, p.dir[1] * p.rad, p.dir[2] * p.rad); });
    const ids = Object.keys(pos);
    ctx.lineWidth = 1; ids.forEach(id => { const q = pos[id], fr = isFr(id, s); ctx.strokeStyle = id === F ? '#fff' : fr ? `rgba(190,170,235,${.16 + .12 * (q[2] + 1)})` : 'rgba(190,170,235,.1)'; ctx.setLineDash(fr ? [] : [3, 5]); ctx.beginPath(); ctx.moveTo(W / 2, H / 2); ctx.lineTo(q[0], q[1]); ctx.stroke(); }); ctx.setLineDash([]);
    if (!W0) for (const e of r.dots) {
      if (e.d > T) break; if (!on[e.t] || !pos[e.id]) continue;
      const age = T - e.d, v = r.people[e.id].dir, k = rr[e.id], j = e.j, q = at(v[0] * k * j[0] + j[1] * k, v[1] * k * j[0] + j[2] * k, v[2] * k * j[0] + j[3] * k);
      ctx.globalAlpha = (age < 7 ? 1 : age < 14 ? .75 : age < 21 ? .5 : .24) * (!F || F === e.id ? 1 : .2); ctx.fillStyle = S.TYPES[e.t].c; ctx.beginPath(); ctx.arc(q[0], q[1], DSZ[e.t] * q[3] * (age < 1.5 ? 1.9 - age * .6 : 1), 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1; hits = [];
    const sq = (x, y, z, p, a) => { const im = S.avatarImage(p); ctx.globalAlpha = a; ctx.save(); ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(x - z / 2, y - z / 2, z, z, z * .27); else ctx.rect(x - z / 2, y - z / 2, z, z); ctx.clip(); if (im && im.complete && im.naturalWidth) ctx.drawImage(im, x - z / 2, y - z / 2, z, z); ctx.restore(); ctx.globalAlpha = 1; };
    ids.sort((a, b) => pos[a][2] - pos[b][2]).forEach(id => { const q = pos[id], fr = isFr(id, s), z = (small ? 15 : 22) * q[3] * (fr ? 1 : .8); sq(q[0], q[1], z, r.people[id], (fr ? .62 + .19 * (q[2] + 1) : .5) * (!F || F === id ? 1 : .35)); hits.push({ x: q[0], y: q[1], id }); });
    sq(W / 2, H / 2, small ? 32 : 44, r.me, 1); hits.push({ x: W / 2, y: H / 2, id: 'me' });
    ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = '600 15px ' + K; ctx.fillText(r.me.n, W / 2, H / 2 + (small ? 34 : 42));
    // 이름은 앞쪽 사람부터, 서로 겹치면 뒤쪽을 뺀다
    const tag = [[W / 2, H / 2 + 38, 50]]; ctx.font = '500 13px ' + K;
    ids.reverse().sort((a, b) => (b === F) - (a === F)).forEach(id => { const q = pos[id], y = q[1] + (small ? 21 : 27) * q[3]; if (id !== F && (tag.some(t => Math.abs(t[0] - q[0]) < (t[2] + 36) / 2 && Math.abs(t[1] - y) < 18) || (small && q[2] < .1))) return; tag.push([q[0], y, 36]); ctx.fillStyle = `rgba(255,255,255,${id === F ? 1 : Math.min(1, .62 + .16 * (q[2] + 1))})`; ctx.fillText(r.people[id].n, q[0], y); });
  }
  function hitAt(ev){ const b = cv.getBoundingClientRect(), x = ev.clientX - b.left, y = ev.clientY - b.top; let best = null, m = 30; hits.forEach(h => { const d = Math.hypot(h.x - x, h.y - y); if (d < m) { m = d; best = h.id; } }); return best; }
  function ui(){
    const d = Math.min(DAYS, Math.floor(T));
    $('roDay').textContent = (en ? 'Day ' : 'D+') + d; $('roR').value = d; $('roR').setAttribute('aria-valuetext', (en ? 'Day ' : 'D+') + d);
    $('roPl').textContent = playing ? TX.pause : T >= DAYS ? TX.again : TX.play; $('roMi').textContent = (st.world === 'with' ? TX.tap : TX.alone)(r.me.n);
  }
  function start(){
    r = S.simulate(st.pk, { activity: 'active', gate: 'v2', protect: true }); S.avatarImage(r.me);
    r.ids.forEach((id, i) => { const n = r.ids.length, y = 1 - (i + .5) / n * 2, k = Math.sqrt(1 - y * y), a = i * 2.39996 + .4; r.people[id].dir = [Math.cos(a) * k, y * .88, Math.sin(a) * k]; r.people[id].rad = 0; S.avatarImage(r.people[id]); });
    r.dots = r.EV.filter(e => e.t !== 'visit' && (e.a === 'me' || e.b === 'me')).map((e, i) => ({ t: e.t, d: e.d, id: e.a === 'me' ? e.b : e.a, j: [.24 + .72 * rnd(i), (rnd(i + 5e3) - .5) * .3, (rnd(i + 9e3) - .5) * .3, (rnd(i + 13e3) - .5) * .3] })).sort((a, b) => a.d - b.d);
    $('roGo').href = BASE + SLUG[st.pk] + '/'; T = reduce ? DAYS : 0; playing = !reduce; ui(); wake();
  }
  function tick(now){
    raf = 0; const dt = Math.min(60, now - (last || now)); last = now;
    if (playing) { T = Math.min(DAYS, T + dt / 1000 * 11); if (T >= DAYS) playing = false; ui(); }
    if (!reduce && !drag && !focus) yaw += dt * .00007;
    draw(); if (seen) raf = requestAnimationFrame(tick); else last = 0;
  }
  const wake = () => { if (r && seen && !raf) raf = requestAnimationFrame(tick); };
  const press = (el, b) => el.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
  $('roSeg').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || !r) return; press($('roSeg'), b); st.pk = b.dataset.v; focus = null; start(); });
  $('roW').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || !r) return; press($('roW'), b); st.world = b.dataset.v; focus = null; ui(); });
  $('roPl').addEventListener('click', () => { if (!r) return; if (T >= DAYS) T = 0; playing = !playing; ui(); });
  $('roR').addEventListener('input', e => { if (!r) return; T = +e.target.value; playing = false; ui(); });
  $('roKey').innerHTML = BALL.map((t, i) => `<button type="button" data-t="${t}" aria-pressed="true"><i></i>${TX.names[i]}</button>`).join('');
  $('roKey').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; on[b.dataset.t] = !on[b.dataset.t]; b.setAttribute('aria-pressed', on[b.dataset.t]); });
  cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, yaw, pitch, moved: false, mouse: e.pointerType === 'mouse' }; if (drag.mouse) cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => {
    if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.hypot(dx, dy) > 6) drag.moved = true; if (drag.moved) { yaw = drag.yaw + dx * .006; if (drag.mouse) pitch = Math.max(-.7, Math.min(.5, drag.pitch + dy * .004)); } return; }
    if (e.pointerType !== 'mouse' || !r) return; const h = hitAt(e); cv.style.cursor = h ? 'pointer' : ''; focus = h && h !== 'me' ? h : null;
  });
  cv.addEventListener('pointerleave', () => { focus = null; }); cv.addEventListener('pointercancel', () => { drag = null; });
  cv.addEventListener('pointerup', e => { const d = drag; drag = null; if (!d || d.moved || !r) return; const h = hitAt(e); if (h) location.href = BASE + SLUG[st.pk] + '/' + (h === 'me' ? '' : h + '/'); });
  function load(){ const s = document.createElement('script'); s.src = box.dataset.sim; s.onload = () => { S = window.DittoSim; $('roKey').querySelectorAll('button').forEach(b => { b.firstChild.style.background = S.TYPES[b.dataset.t].c; }); start(); }; document.head.appendChild(s); }
  new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; if (seen && !started) { started = true; load(); } else wake(); }, { rootMargin: '200px 0px' }).observe(box);
})();
