/* Ditto relationship simulation — two personas, 180 days.
   Closeness = shared hours that fade without contact (Hall 2018 thresholds: 50h casual friend, 90h friend, 200h close friend).
   Frequency = policy v2 (21-day window, caps, decay, three gates) between the persona and friends of friends. */
(function (root) {
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // 구슬 색 = 위젯 그라데이션 가족 (브랜드 가이드라인 3.4.5, 3.5.3): g = [밝은 위, 중간, 짙은 쪽, 기준색], c = 기준색
  const TYPES = {
    invite:   { kr: 'Befriend', en: 'Befriend', c: '#35B680', g: ['#AEE0C6', '#5BD7A1', '#20694F', '#35B680'], pts: 0, min: 0 },
    ditto:    { kr: 'Ditto', en: 'Ditto!', c: '#A486F5', g: ['#E8C8F8', '#E7ADDD', '#8C4DBC', '#A486F5'], pts: 3, min: 15 },
    group:    { kr: 'Group chat', en: 'Group chat', c: '#5680F6', g: ['#93B3FA', '#71ACF8', '#203977', '#5680F6'], pts: 2, min: 20 },
    comment:  { kr: 'Comments', en: 'Comment', c: '#D1428E', g: ['#E5B3D3', '#E269AC', '#96275C', '#D1428E'], pts: 1.5, min: 6 },
    guest:    { kr: 'Guestbook', en: 'Guestbook', c: '#CAA72B', g: ['#E5D4AE', '#E3C254', '#89771F', '#CAA72B'], pts: 1.5, min: 8 },
    reaction: { kr: 'Comment reactions', en: 'Reaction', c: '#D46049', g: ['#E5B6B3', '#E37B68', '#9B4027', '#D46049'], pts: .5, min: 1 },
    visit:    { kr: 'Visits', en: 'Visit', c: '#D9D2E6', pts: .3, min: 2 }
  };
  const CAP = { visit: 2, reaction: 2, comment: 6, group: 8 };
  const LEVELS = [
    { k: 'none', kr: 'Strangers', min: -1 },
    { k: 'acq', kr: 'Acquaintances', min: 0 },
    { k: 'casual', kr: 'Casual friend', min: 50 },
    { k: 'friend', kr: 'Friend', min: 90 },
    { k: 'close', kr: 'Close friend', min: 200 }
  ];
  const level = (H, met) => !met ? 0 : H >= 200 ? 4 : H >= 90 ? 3 : H >= 50 ? 2 : 1;
  const DECAY = .0012; // per day: closeness fades slowly without contact (about a quarter a year)

  // 이/가, 과/와, 을/를 after a Korean name
  const jong = w => { const c = w.charCodeAt(w.length - 1); return c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 !== 0; };
  const J = (w, a, b) => w + (jong(w) ? a : b);
  const AV = ['purple-pink', 'deep-purple', 'pink-coral', 'peach-yellow', 'cyan-blue', 'mint-lime', 'coral-red', 'gold-yellow', 'lime-green', 'neutral-gray'];

  /* ---------------- personas ----------------
     person: [id, name, ctx, H0, offline h/week (semester), inviteDay | null, affinity, extra]
     fof:    [id, name, via[], taste, age, widget] */
  const PERSONAS = {
    uni: {
      key: 'uni', label: 'College freshman', me: { n: 'Chaewon', h: 'chaewon.frame', portrait: 'chaewon.webp?v=cf88af49', av: 'purple-pink', age: 19 },
      bio: '19, visual design, class of ’26, from Daejeon, in a double dorm room',
      type: 'Curator: knows exactly what she likes',
      start: '2026-03-03',
      before: 'Her high school friends scattered to colleges in other cities, and they only text now and then. Of the 52 people in her major’s group chat, she knows the names of just the six from her orientation group, and she’s never DMed any of her 37 mutuals on Instagram.',
      pain: '“The group chat is all announcements and Instagram is all for show, so there’s no way to find out who I actually click with.”',
      habit: 'Opens the app two or three times a day, and swaps in film photos, exhibition tickets and playlists two or three times a week.',
      widgets: ['🎞 First roll, 36 shots', '🎧 Late-night dorm playlist', '🎫 This week’s exhibition', '☕ Window seat, student center 2F'],
      phases: [[0, 41, 'Semester starts', 'sem'], [42, 53, 'Midterms', 'exam'], [54, 69, 'Spring semester', 'sem'], [70, 72, 'Festival', 'fest'], [73, 97, 'Spring semester', 'sem'], [98, 109, 'Finals', 'exam'], [110, 180, 'Summer break', 'vac']],
      groups: { dept: 'Visual design ’26', club: 'Photo club Bitteum', course: 'Intro to Film, team 3', home: 'Daejeon high school friends' },
      ctx: {
        home:   { kr: 'High school friend', sem: 1, vac: 1, group: 'home' },
        dorm:   { kr: 'Roommate', sem: 1, vac: 0, group: null },
        ot:     { kr: 'Orientation group classmate', sem: 1, vac: .1, group: 'dept' },
        dept:   { kr: 'Classmate in her major', sem: 1, vac: .05, group: 'dept' },
        club:   { kr: 'Bitteum club', sem: 1, vac: .35, group: 'club', from: 10 },
        course: { kr: 'Gen-ed group project', sem: 1, vac: 0, group: 'course', from: 20, until: 62 }
      },
      vacHome: 3, // hours a week with home friends once she goes back to 대전 for the summer
      people: [
        ['yuna', 'Yuna', 'home', 260, 0.5, 1, .9, { note: 'Her best friend through all three years of high school. She stayed in Daejeon and goes to a different college.' }],
        ['jihyun', 'Jihyun', 'home', 120, .2, 2, .6],
        ['soyun', 'Soyun', 'home', 110, .2, 4, .55],
        ['taeo', 'Taeo', 'home', 90, .15, 9, .45],
        ['daeun', 'Daeun', 'dorm', 2, 9, 3, .7, { note: 'A roommate from another major. At first they only said hi.' }],
        ['seojin', 'Seojin', 'ot', 4, 6, 0, .85, { note: 'A classmate from her orientation group, and the one who sent Chaewon her first invite.' }],
        ['minho', 'Minho', 'ot', 3, 4, 6, .6],
        ['gaeun', 'Gaeun', 'ot', 3, 5, 7, .75],
        ['junhyuk', 'Junhyuk', 'ot', 3, 3, 15, .5],
        ['yerin', 'Yerin', 'dept', 1, 2, 21, .55],
        ['dokyung', 'Dokyung', 'dept', 1, 1.5, 28, .5],
        ['sua', 'Sua', 'dept', 1, 2.5, 36, .6],
        ['hyunwoo', 'Hyunwoo', 'dept', 1, 1.5, 71, .45],
        ['jiho', 'Jiho', 'dept', 1, 3.5, 99, .55, { note: 'They first really talked at a finals study session.' }],
        ['nayeon', 'Nayeon', 'dept', 1, .8, null, .3],
        ['haram', 'Haram', 'dept', 1, .6, null, .3],
        ['eunchae', 'Eunchae', 'club', 0, 3, 14, .8, { note: 'A junior in the club.' }],
        ['woojin', 'Woojin', 'club', 0, 4, 18, .7],
        ['sieun', 'Sieun', 'club', 0, 4.5, 24, .75],
        ['taerin', 'Taerin', 'club', 0, 3, 31, .6],
        ['mingyeol', 'Mingyeol', 'club', 0, 2.5, 128, .5, { note: 'They got close on a photo outing over break.' }],
        ['jungwon', 'Jungwon', 'course', 0, 4, 38, .6],
        ['bomi', 'Bomi', 'course', 0, 4, 55, .65]
      ],
      fof: [
        ['hayul', 'Hayul', ['seojin'], .97, 19, '📖 Today’s underlined sentence', { note: 'Seojin’s high school friend, a Korean lit major. She’s never met Chaewon.' }],
        ['chaerin', 'Chaerin', ['eunchae'], .9, 21, '🖼 Darkroom test print'],
        ['yunseul', 'Yunseul', ['gaeun'], .85, 19, '🌊 Han River walk log'],
        ['raon', 'Raon', ['taerin'], .8, 20, '🎹 Practice room recording'],
        ['ria', 'Ria', ['yuna'], .78, 19, '🍰 Daejeon bakery map'],
        ['jian', 'Jian', ['woojin', 'sieun'], .75, 20, '📷 Failed film scans', { grp: 'Inter-club photo outings', note: 'From a photo club at another school. They talk in the inter-club outing group.' }],
        ['soi', 'Soi', ['jungwon'], .7, 20, '🎬 Movies I saw this week', { portrait: 'soi.webp?v=27a26488' }],
        ['dain', 'Dain', ['sieun'], .68, 19, '🌱 Windowsill plants'],
        ['hajin', 'Hajin', ['seojin', 'minho'], .62, 19, '🏸 Badminton club', { grp: 'The badminton group Seojin made' }],
        ['yeonwoo', 'Yeonwoo', ['bomi'], .6, 21, '📐 Model-making nights'],
        ['sungmin', 'Sungmin', ['daeun'], .55, 19, '🎮 Today’s rank'],
        ['yejun', 'Yejun', ['jihyun'], .52, 19, '⚽ Early morning soccer'],
        ['juwon', 'Juwon', ['woojin'], .5, 22, '🍜 Cafeteria reviews'],
        ['doha', 'Doha', ['minho'], .45, 19, '💪 Gym log'],
        ['seunga', 'Seunga', ['yerin'], .45, 19, '💅 Nail archive'],
        ['hyunseo', 'Hyunseo', ['soyun'], .4, 19, '📝 TOEIC D-30']
      ]
    },
    high: {
      key: 'high', label: 'High school freshman', me: { n: 'Siwoo', h: 'siwoo.on.air', av: 'cyan-blue', age: 16 },
      bio: '16, freshman in class 4 at ○○ High in Gyeonggi, broadcast club',
      type: 'Observer: quiet, takes time to watch',
      start: '2026-03-03',
      before: 'Of his six middle school friends, only two came to the same high school, and both are in other classes. He knows the 28 people in his class group chat by name only, and sees his three cram school friends only at cram school.',
      pain: '“It’s hard to talk first in a new class. If I say something in the group chat, I worry everyone will read it and nobody will reply.”',
      habit: 'Opens the app during breaks and after cram school. Posts broadcast club BGM, the vlog he’s editing and lunchtime basketball photos.',
      widgets: ['🎚 Broadcast club opening BGM', '📼 Vlog in progress', '🏀 Lunchtime basketball', '🍜 Cup noodles after cram school'],
      phases: [[0, 49, 'New semester', 'sem'], [50, 56, 'Midterms', 'exam'], [57, 71, 'First semester', 'sem'], [72, 72, 'Sports day', 'fest'], [73, 111, 'First semester', 'sem'], [112, 119, 'Finals', 'exam'], [120, 138, 'End of first semester', 'sem'], [139, 166, 'Summer break', 'vac'], [167, 180, 'Second semester starts', 'sem']],
      groups: { cls: 'Class 1-4', club: 'Broadcast club', academy: 'Math cram school, class B', middle: '○○ Middle School friends' },
      ctx: {
        middle:  { kr: 'Middle school friend', sem: 1, vac: 1.6, group: 'middle' },
        mid_same:{ kr: 'Middle school friend, same high school', sem: 1, vac: .8, group: 'middle' },
        cls:     { kr: 'Classmate', sem: 1, vac: .08, group: 'cls' },
        club:    { kr: 'Broadcast club', sem: 1, vac: .3, group: 'club', from: 9 },
        academy: { kr: 'Cram school friend', sem: 1, vac: 1.5, group: 'academy' }
      },
      vacHome: 0,
      people: [
        ['doyoon', 'Doyun', 'mid_same', 230, 4, 1, .9, { note: 'His best friend through all of middle school. Same high school, different class. He sent Siwoo an invite.' }],
        ['gunwoo', 'Gunwoo', 'mid_same', 120, 2.5, 3, .6],
        ['seojun', 'Seojun', 'middle', 150, .3, 5, .75, { note: 'A middle school friend who went to a different high school.' }],
        ['minjae', 'Minjae', 'middle', 100, .2, 8, .5],
        ['harin', 'Harin', 'middle', 90, .2, 12, .6],
        ['jiyu', 'Jiyu', 'middle', 70, .15, 20, .55],
        ['taemin', 'Taemin', 'cls', 0, 8, 9, .75, { note: 'His deskmate. For the first two weeks, all they did was lend each other notes.' }],
        ['eunho', 'Eunho', 'cls', 0, 5, 15, .6],
        ['yujin', 'Yujin', 'cls', 0, 4, 18, .65],
        ['sihyun', 'Sihyun', 'cls', 0, 3.5, 25, .55],
        ['daon', 'Daon', 'cls', 0, 3, 33, .55],
        ['jaehee', 'Jaehee', 'cls', 0, 2.5, 47, .5],
        ['subin', 'Subin', 'cls', 0, 2.5, 73, .5, { note: 'They were on the same relay team on sports day.' }],
        ['yechan', 'Yechan', 'cls', 0, 2, 121, .45],
        ['hayoon', 'Hayun', 'cls', 0, 2, 150, .55, { note: 'They were in the same group for class volunteering over break.' }],
        ['nayun', 'Nayun', 'cls', 0, 1.5, null, .3],
        ['junseo', 'Junseo', 'cls', 0, 1.5, null, .3],
        ['jiwon', 'Jiwon', 'club', 0, 3, 16, .8, { note: 'A sophomore in the broadcast club.' }],
        ['haneul', 'Haneul', 'club', 0, 4, 21, .7],
        ['seoa', 'Seoa', 'club', 0, 4, 27, .7],
        ['ijun', 'Ijun', 'club', 0, 3, 44, .55],
        ['minseo', 'Minseo', 'academy', 20, 3, 6, .7, { note: 'Same cram school since 9th grade. Different high school.' }],
        ['roun', 'Roun', 'academy', 0, 3, 26, .6],
        ['chaea', 'Chaea', 'academy', 0, 3, 140, .55, { note: 'Sat next to him in a vacation prep class.' }]
      ],
      fof: [
        ['harang', 'Harang', ['seojun'], .97, 16, '🎛 Late-night beat making', { note: 'Seojun’s new high school friend. Different school and neighborhood from Siwoo.' }],
        ['yuha', 'Yuha', ['minseo'], .88, 16, '🎨 iPad doodles'],
        ['sea', 'Se-a', ['jiwon'], .82, 17, '🎙 Radio script'],
        ['gaon', 'Gaon', ['jiyu'], .78, 16, '📸 Sky on the way to school'],
        ['arin', 'Arin', ['harin'], .75, 16, '🎧 On repeat lately'],
        ['yuna2', 'Yoona', ['haneul'], .7, 16, '🧁 Baking fails', { grp: 'The weekend baking group Haneul made' }],
        ['jihu', 'Jihoo', ['taemin'], .68, 16, '🏀 3-on-3 basketball'],
        ['taeha', 'Taeha', ['roun'], .62, 16, '🎮 Today’s match'],
        ['sion', 'Sion', ['doyoon'], .58, 16, '🚲 Bike route'],
        ['soyul', 'Soyul', ['yujin', 'sihyun'], .55, 16, '📒 Journal deco pages', { grp: 'The study group Yujin made', note: 'From the class next door. In the same study group as Yujin and Sihyun.' }],
        ['danwoo', 'Danwoo', ['minjae'], .5, 16, '⚾ At the ballpark'],
        ['junyoung', 'Junyoung', ['gunwoo'], .45, 16, '🍕 School lunch ratings'],
        ['jeonghoon', 'Junghoon', ['doyoon'], .5, 20, '🎓 College assignments', { adult: true, note: 'Doyun’s older brother. A college student.' }],
        ['suhyun', 'Suhyun', ['minseo', 'roun'], .4, 22, '📝 TA announcements', { adult: true, note: 'A cram school TA who’s friends with students on the app.' }]
      ]
    }
  };

  const ACT = { light: .55, normal: .8, active: 1 };

  function simulate(pk, opt) {
    opt = Object.assign({ activity: 'active', gate: 'v2', protect: true, conv: 1, days: 180, seed: 0 }, opt || {});
    const P = PERSONAS[pk], R = rng((pk === 'uni' ? 2603 : 2611) + (opt.seed || 0) * 7919), A = ACT[opt.activity];
    const phaseOf = d => P.phases.find(p => d >= p[0] && d <= p[1]) || P.phases[P.phases.length - 1];
    const people = {};
    const me = { id: 'me', n: P.me.n, h: P.me.h, av: P.me.av, portrait: P.me.portrait, me: true };
    P.people.forEach(([id, n, ctx, H0, hw, inv, aff, extra], i) => {
      people[id] = Object.assign({ id, n, ctx, H0, hw, inv, aff, kind: 'known', av: AV[(i * 3 + 1) % 10], met: H0 > 0 || P.ctx[ctx].from === undefined || false, widget: null }, extra || {});
    });
    P.fof.forEach(([id, n, via, taste, age, widget, extra], i) => {
      people[id] = Object.assign({ id, n, via, taste, age, widget, kind: 'fof', av: AV[(i * 7 + 4) % 10], H0: 0, hw: 0, aff: taste }, extra || {});
    });
    const ids = Object.keys(people);
    const dateOf = d => { const t = new Date(P.start + 'T00:00:00'); t.setDate(t.getDate() + d); return t; };

    // state
    ids.forEach(id => { const p = people[id]; Object.assign(p, { Hw: p.H0, Ho: p.H0, friend: false, fd: null, path: null, visible: false, vd: null, open: null, sent: null, firstDitto: null, meets: 0, firstMeet: null, hidden: !!(p.adult && opt.protect) }); });
    const EV = [], NOTE = [], MS = [];
    const snap = [];
    const PE = {}; ids.forEach(id => { PE[id] = []; });
    const add = (t, a, b, d, extra) => { const e = Object.assign({ t, a, b, d: d + R() * .9 }, extra || {}); EV.push(e); const o = a === 'me' ? b : a; if (PE[o]) PE[o].push(e); return e; };
    const ownWidget = id => id === 'me' ? P.widgets[Math.floor(R() * P.widgets.length)] : people[id].widget || P.widgets[Math.floor(R() * P.widgets.length)].replace(/^\S+/, '🖼');
    const note = (d, kind, text, who) => NOTE.push({ d, kind, text, who });
    const ms = (d, text, who) => { if (!MS.some(m => m.text === text)) MS.push({ d, text, who }); };
    const isFriend = (id, d) => people[id].friend && people[id].fd <= d;
    const nFriends = () => ids.filter(id => people[id].friend).length;

    function befriend(id, d, path) {
      const p = people[id]; p.friend = true; p.fd = d; p.path = path; p.visible = true; if (p.vd === null) p.vd = d;
      add('invite', path === 'invite' && p.inv === 0 ? id : 'me', path === 'invite' && p.inv === 0 ? 'me' : id, d, { how: path });
      const n = nFriends();
      if (path === 'invite') note(d, 'invite', p.inv === 0 ? `Started Ditto with an invite from ${p.n}` : `${p.n} got an invite and became a friend`, id);
      else note(d, 'accept', `Became friends with ${p.n}, someone you first met through Ditto`, id);
      if (path === 'freq' && !MS.some(m => m.k === 'firstFof')) MS.push({ d, k: 'firstFof', text: `First friend from a friend of a friend: ${p.n}`, who: id });
      [1, 5, 10, 15, 20, 25, 30].forEach(k => { if (n === k) MS.push({ d, k: 'n' + k, text: k === 1 ? `First friend: ${p.n}` : `${k} friends`, who: id }); });
    }

    // frequency v2 for a friend of a friend, from the events between them and me
    function freq(id, d) {
      let score = 0; const by = {}, days = new Set(); let dIn = false, dOut = false, together = false, any = false;
      const L = PE[id];
      for (let i = L.length - 1; i >= 0; i--) {
        const e = L[i]; if (e.d > d + 1 || e.t === 'invite') continue;
        const age = d + 1 - e.d;
        if (e.t === 'ditto') { if (e.a === 'me') dOut = true; else dIn = true; any = true; }
        if (age >= 21 && e.t !== 'ditto') continue;
        const w = age < 7 ? 1 : age < 14 ? .6 : .3;
        by[e.t] = (by[e.t] || 0) + TYPES[e.t].pts * w;
        if (age < 21) days.add(Math.floor(e.d));
        if (age < 21 && (e.t === 'comment' || e.t === 'group')) together = true;
      }
      Object.keys(by).forEach(t => { if (CAP[t]) by[t] = Math.min(CAP[t], by[t]); score += by[t]; });
      if (dIn && dOut) { by.mutual = 2; score += 2; together = true; }
      if (Object.keys(by).filter(k => k !== 'mutual').length >= 3) { by.kinds = 1; score += 1; }
      const g = [score >= 10, days.size >= 4, together]; if (opt.gate === 'ditto') g.push(any);
      const left = g.filter(x => !x).length;
      const st = !left ? 'open' : left === 1 && together && ((!g[0] && 10 - score <= 2) || (!g[1] && days.size === 3)) ? 'near' : score >= 4 ? 'clear' : 'calm';
      return { score, days: days.size, together, ditto: any, mutual: dIn && dOut, g, st, by };
    }

    const lastSt = {};
    for (let d = 0; d <= opt.days; d++) {
      const ph = phaseOf(d), vac = ph[3] === 'vac', exam = ph[3] === 'exam', fest = ph[3] === 'fest';
      // invites from people met offline
      ids.forEach(id => { const p = people[id]; if (p.kind === 'known' && p.inv === d && !p.friend) befriend(id, d, 'invite'); });
      // friends of friends become visible once a friend links to them
      ids.forEach(id => { const p = people[id]; if (p.kind !== 'fof' || p.visible || p.hidden) return; if (p.via.some(v => isFriend(v, d))) { p.visible = true; p.vd = d; } });

      ids.forEach(id => {
        const p = people[id], c = p.kind === 'known' ? P.ctx[p.ctx] : null;
        // offline hours this day (same in both worlds)
        let off = 0;
        if (c) {
          const active = (c.from === undefined || d >= c.from) && (c.until === undefined || d <= c.until);
          if (active) { off = p.hw / 7 * (vac ? c.vac : exam ? .7 : fest ? 1.6 : c.sem); if (!p.met) p.met = true; }
          if (vac && P.vacHome && p.ctx === 'home' && d >= 112 && d <= 160) off = P.vacHome / 7;
        }
        let app = 0;
        const fr = isFriend(id, d);
        if (fr) {
          // daily life between friends on Ditto
          const k = A * (.35 + .65 * p.aff) * (vac ? .85 : exam ? .6 : 1);
          const roll = (pr, t, a, b, extra) => { if (R() < pr * k) { const e = add(t, a, b, d, extra); app += TYPES[t].min / 60; return e; } return null; };
          roll(.3, 'visit', 'me', id); roll(.3, 'visit', id, 'me');
          roll(.2, 'reaction', id, 'me'); roll(.14, 'reaction', 'me', id);
          const cm = roll(.12, 'comment', id, 'me', { title: ownWidget('me') }); roll(.1, 'comment', 'me', id, { title: ownWidget(id) });
          if (cm && R() < .25) note(d, 'comment', `${p.n} commented on “${cm.title}”`, id);
          const gb = roll(.035, 'guest', id, 'me'); if (gb && R() < .5) note(d, 'guest', `${p.n} wrote in your guestbook`, id);
          if (c && c.group && (!vac || c.vac > .3)) roll(.26, 'group', 'me', id);
          // Ditto! is scarce: three slots, so a few a month across everyone
          const din = roll(.012 * (.5 + p.aff), 'ditto', id, 'me', { title: ownWidget('me') });
          if (din) note(d, 'dittoIn', `${p.n} dittoed your “${din.title}” widget`, id);
          roll(.009 * (.5 + p.aff), 'ditto', 'me', id, { title: ownWidget(id) });
          // friends who first met through Ditto start meeting in person
          if (p.path === 'freq') { const pm = (p.firstMeet ? (vac ? .05 : .1) : (vac ? .02 : .05)) * (.4 + p.aff) * Math.min(1, (d - p.fd + 3) / 14); if (R() < pm) { off += 2.5; p.meets++; if (!p.firstMeet) { p.firstMeet = d; note(d, 'meet', `Met ${p.n}, someone from Ditto, in person for the first time`, id); if (!MS.some(m => m.k === 'firstMeet')) MS.push({ d, k: 'firstMeet', text: `First time meeting ${p.n} from Ditto in person`, who: id }); } } }
        } else if (p.kind === 'fof' && p.visible) {
          // strangers who share a friend: signals from the frequency policy, and Ditto as the door
          const sinceD = PE[id].filter(e => e.t === 'ditto').reduce((m, e) => Math.max(m, e.d), -99);
          const warm = d - sinceD < 21 ? 2.6 : 1, k = A * p.taste * warm * (vac ? .8 : 1);
          const roll = (pr, t, a, b, extra) => R() < pr * k ? add(t, a, b, d, extra) : null;
          roll(.1, 'visit', 'me', id); roll(.1, 'visit', id, 'me');
          roll(.05, 'reaction', 'me', id);
          roll(.035, 'comment', 'me', id, { co: p.via[0] });
          const dIn = roll(.011 * p.taste, 'ditto', id, 'me', { title: ownWidget('me') });
          if (dIn) { if (!p.firstDitto) p.firstDitto = d; note(d, 'dittoIn', `${p.n} dittoed your “${dIn.title}” widget, friend of ${p.via.map(v => people[v].n).join(' & ')}`, id); if (!MS.some(m => m.k === 'firstFofDitto')) MS.push({ d, k: 'firstFofDitto', text: `${p.n}, someone new, dittoed your widget`, who: id }); }
          const recip = sinceD > -99 && d - sinceD < 10 ? .09 : .006 * p.taste;
          const dOut = R() < recip * A ? add('ditto', 'me', id, d, { title: p.widget }) : null;
          if (dOut) { if (!p.firstDitto) p.firstDitto = d; note(d, 'dittoOut', `Dittoed ${p.n}'s “${p.widget}” widget`, id); }
          // they may share a group chat when a mutual friend makes one
          if (p.grp && !vac && R() < .3 * A) add('group', 'me', id, d); else if (R() < .012 * k) add('group', 'me', id, d);
          app = 0;
          const f = freq(id, d); p.f = f;
          if (lastSt[id] !== f.st) {
            if (f.st === 'near') note(d, 'near', `Friend request with ${p.n} opens soon`, id);
            if (f.st === 'open' && !p.open) { p.open = d; note(d, 'open', `Friend request with ${p.n} is open`, id); if (!MS.some(m => m.k === 'firstOpen')) MS.push({ d, k: 'firstOpen', text: `Frequency with ${p.n} is open`, who: id }); }
            lastSt[id] = f.st;
          }
          if (f.st === 'open' && !p.friend) {
            if (p.sent === null && R() < .45) { p.sent = d; note(d, 'sent', `Sent ${p.n} a friend request with a letter`, id); }
            if (p.sent !== null && d - p.sent >= 1 && R() < .6) befriend(id, d, 'freq');
          }
        }
        // closeness: with Ditto the app adds minutes; without it only offline hours count, and Ditto-only friends never meet
        const offW = off * opt.conv >= 0 ? off : 0;
        p.Hw = p.Hw * (1 - DECAY) + offW + app * opt.conv;
        p.Ho = p.Ho * (1 - DECAY) + (p.kind === 'known' ? (p.path === 'freq' ? 0 : off) : 0) - (p.meets && p.kind === 'fof' ? 0 : 0);
        if (p.kind === 'fof') p.Ho = 0;
      });

      // snapshot
      const friends = ids.filter(id => isFriend(id, d));
      const byH = friends.slice().sort((a, b) => people[b].Hw - people[a].Hw);
      const close15 = new Set(byH.slice(0, 15));
      const s = { d, phase: ph[2], p: {} };
      ids.forEach(id => { const p = people[id]; s.p[id] = { fr: isFriend(id, d), vis: p.visible && !p.hidden, cl: close15.has(id), Hw: p.Hw, Ho: p.Ho, lw: level(p.Hw, p.kind === 'fof' ? (p.Hw > .3 || isFriend(id, d)) : p.met), lo: level(p.Ho, p.kind === 'known' && p.met), st: p.f && !isFriend(id, d) ? p.f.st : null, sc: p.f && !isFriend(id, d) ? p.f.score : null }; });
      s.nFriends = friends.length; s.nInvite = friends.filter(id => people[id].path === 'invite').length; s.nFof = friends.length - s.nInvite;
      const lv = (key, k) => ids.filter(id => s.p[id][key] >= k).length;
      s.w = { casual: lv('lw', 2), friend: lv('lw', 3), close: lv('lw', 4) };
      s.o = { casual: lv('lo', 2), friend: lv('lo', 3), close: lv('lo', 4) };
      s.nVisibleFof = ids.filter(id => people[id].kind === 'fof' && s.p[id].vis && !s.p[id].fr).length;
      snap.push(s);
    }
    EV.sort((x, y) => x.d - y.d);
    NOTE.sort((x, y) => x.d - y.d);
    MS.sort((x, y) => x.d - y.d);
    // how each Ditto-made friendship happened
    const opened = ids.filter(id => people[id].open !== null);
    const stats = {
      opened: opened.length,
      openedWithDitto: opened.filter(id => EV.some(e => e.t === 'ditto' && e.d <= people[id].open + 1 && ((e.a === id && e.b === 'me') || (e.b === id && e.a === 'me')))).length,
      fofFriends: ids.filter(id => people[id].path === 'freq').length,
      hiddenAdults: ids.filter(id => people[id].hidden).length,
      dittos: EV.filter(e => e.t === 'ditto').length
    };
    return { P, me, people, ids, EV, NOTE, MS, snap, stats, dateOf, opt, TYPES, LEVELS };
  }

  const portraits = new Map();
  function avatarURL(person) {
    return '/relationship-ontology/assets/' + (person.portrait || person.av + '.svg');
  }
  function avatarImage(person) {
    const url = avatarURL(person);
    if (!portraits.has(url)) {
      const image = new Image();
      image.src = url;
      portraits.set(url, image);
    }
    return portraits.get(url);
  }
  root.DittoSim = { avatarURL, avatarImage, simulate, PERSONAS, TYPES, LEVELS, ACT, J };
})(typeof window !== 'undefined' ? window : globalThis);
