// 브랜드 가이드라인(/brand/): 값 복사, 목차의 지금 위치 표시. 문구는 scripts/build_brand.py에서 고친다.
(function () {
  var say = document.getElementById('say');

  // 값 복사: 누르면 글자를 잠깐 "복사했어요"로 바꾼다. 복사를 못 하는 브라우저에서는 버튼 글자를 숨긴다.
  var can = !!(navigator.clipboard && navigator.clipboard.writeText);
  [].forEach.call(document.querySelectorAll('[data-copy]'), function (b) {
    var label = b.querySelector('.cp') || b;
    if (!can) { if (label !== b) label.hidden = true; else b.hidden = true; return; }
    var text = label.textContent, timer;
    b.addEventListener('click', function () {
      navigator.clipboard.writeText(b.getAttribute('data-copy')).then(function () {
        label.textContent = b.getAttribute('data-done') || '복사했어요';
        if (say) say.textContent = b.getAttribute('data-copy') + ' ' + (b.getAttribute('data-done') || '복사했어요');
        clearTimeout(timer);
        timer = setTimeout(function () { label.textContent = text; }, 1800);
      });
    });
  });

  // 목차: 화면 위쪽에 걸린 구역을 표시한다
  var links = [].slice.call(document.querySelectorAll('.toc a'));
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var toc = document.querySelector('.toc'), now = -1, tick = false;
  function mark() {
    tick = false;
    var line = window.innerHeight * 0.3, i = 0;
    secs.forEach(function (s, n) { if (s && s.getBoundingClientRect().top <= line) i = n; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) i = secs.length - 1;
    if (i === now) return;
    now = i;
    links.forEach(function (a, n) { if (n === i) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    if (toc && toc.scrollWidth > toc.clientWidth) {
      var a = links[i];
      toc.scrollTo({ left: a.offsetLeft - (toc.clientWidth - a.offsetWidth) / 2, behavior: 'auto' });
    }
  }
  window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(mark); } }, { passive: true });
  window.addEventListener('resize', mark);
  mark();
})();
