"""브랜드 가이드라인 페이지(/brand/)를 만든다.

내용의 근거: Figma 디토_최종 02 Branding Guideline의 0.1 Notice, 2.1 Brand Mark, 2.2 Brand Color, 5 Brand Resources.
가이드가 바뀌면 여기 문구와 값을 같이 고친다. 소개 문구는 첫 화면(scripts/build_home.py)의 문장 그대로다.
로고 파일은 assets/brand/kit/ 에 있고, 묶음(zip)도 이 스크립트가 다시 만든다. 사진 출처는 scripts/brand-photo-sources.md.
실행: python3 scripts/build_brand.py
"""
import hashlib, html, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets/brand"
e = html.escape
VER = "1.0"
ZIP = f"Ditto_Brand_Kit_v{VER}.zip"
DOCK = (("커뮤니티 가이드라인", "/guidelines/"), ("개인정보 처리방침", "/privacy/"), ("이용약관", "/terms/"), ("문의하기", "/contact/"))
TOC = (("logo", "로고"), ("symbol", "심볼과 앱 아이콘"), ("space", "여백과 최소 크기"), ("background", "바탕 위 로고"), ("donts", "쓰지 않는 예"),
       ("color", "색"), ("names", "이름과 용어"), ("media", "소개 자료"), ("contact", "문의"))

# 묶음에 들어가는 파일: (묶음 안 폴더, 파일 이름)
KIT = (("logo", "ditto-wordmark-ink.svg"), ("logo", "ditto-wordmark-ink.png"), ("logo", "ditto-wordmark-white.svg"), ("logo", "ditto-wordmark-white.png"),
       ("symbol", "ditto-symbol-ink.svg"), ("symbol", "ditto-symbol-ink.png"), ("symbol", "ditto-symbol-white.svg"), ("symbol", "ditto-symbol-white.png"),
       ("app-icon", "ditto-app-icon-1024.png"))

COLORS = dict(
    main=("디토 퍼플", "#AA4AF4", "170 74 244", "54 56 0 0"),
    base=(("잉크", "#1C1722", "28 23 34", "76 78 50 66"), ("흰색", "#FFFFFF", "255 255 255", "0 0 0 0")),
    fluid=(("바이올렛", "#AA4AF4", "170 74 244", "54 56 0 0"), ("인디고", "#6655D2", "102 85 210", "75 58 0 0"), ("핑크", "#FA97E2", "250 151 226", "14 41 0 0"),
           ("피치", "#FF925D", "255 146 93", "0 47 60 0"), ("시안", "#48B5F4", "72 181 244", "53 16 0 0"), ("민트", "#07E7B4", "7 231 180", "46 0 32 0")))

TERMS = (("서비스 이름", "디토", "Ditto!", "친구는 15명까지, 우리끼리 쓰는 소셜 앱"),
         ("슬로건", "통하면 디토해!", "When it clicks, Ditto!", "로고 옆과 첫 화면에 써요"),
         ("공간", "플래터", "Platter", "좋아하는 것만 골라 담은 내 프로필"),
         ("행동", "디토, 디토하다", "Ditto, Dittoed", "“나도 좋아!” 하고 가져오는 일"),
         ("관계", "주파수", "Frequency", "친구의 친구와 가까워진 만큼 켜지는 신호"),
         ("웹 주소", "ditto.place", "ditto.place", "소문자로 쓰고 www를 붙이지 않아요"))
WRONG = (("DITTO, ditto", "모두 대문자나 소문자로 쓰지 않아요."), ("디토!", "한국어 문장 안에서는 느낌표를 붙이지 않아요."), ("Ditto App", "이름 뒤에 App을 붙이지 않아요."),
         ("공명, Halo, 번짐", "주파수를 다른 말로 바꿔 쓰지 않아요."), ("팔로우, 팔로워, 좋아요 수", "디토에는 없는 개념이라 쓰지 않아요."))
COPY = (("한 줄 소개", "친구는 15명까지, 우리끼리 쓰는 소셜 앱", "A social app for up to 15 close friends"),
        ("슬로건", "통하면 디토해!", "When it clicks, Ditto!"),
        ("소개", "친구 사진이 마음에 들면 꾹 눌러요. 내 플래터에도 똑같이 놓여요.", "Love a friend’s photo? Press and hold. It lands on your Platter too."))
DONTS = (("type", "글꼴로 흉내 내서 다시 쓰지 않아요"), ("stretch", "늘이거나 눌러서 비율을 바꾸지 않아요"), ("c1", "보라색이나 다른 색으로 칠하지 않아요"), ("c2", "플루이드 그러데이션을 채우지 않아요"),
         ("line", "외곽선만 남기지 않아요"), ("rot", "임의의 각도로 돌리지 않아요"), ("busy", "바쁜 사진 위에 그냥 올리지 않아요"), ("fx", "그림자나 효과를 넣지 않아요"))
SHOTS = (("ditto-platter-01.png", "유나의 플래터"), ("ditto-platter-02.png", "수아의 플래터"), ("ditto-platter-03.png", "지호의 플래터"))

README = f"""Ditto! Brand Kit v{VER} (2026-12)

디토 로고를 가져다 쓸 때 필요한 원본 파일입니다.
자세한 기준은 https://ditto.place/brand/ 를 따릅니다.


1. 들어 있는 파일

logo/
  ditto-wordmark-ink.svg      워드마크, 잉크(#1C1722). 밝은 바탕에 씁니다.
  ditto-wordmark-ink.png      1480 x 536, 투명 배경
  ditto-wordmark-white.svg    워드마크, 흰색. 어두운 바탕, 디토 퍼플, 플루이드, 사진 위에 씁니다.
  ditto-wordmark-white.png    1480 x 536, 투명 배경

symbol/
  ditto-symbol-ink.svg        심볼 d!, 잉크. 워드마크가 들어가지 않는 작은 자리에만 씁니다.
  ditto-symbol-ink.png        856 x 816, 투명 배경
  ditto-symbol-white.svg      심볼 d!, 흰색
  ditto-symbol-white.png      856 x 816, 투명 배경

app-icon/
  ditto-app-icon-1024.png     앱 아이콘(바이올렛 Glass), 1024 x 1024


2. 파일 고르기

웹, 앱 화면        SVG
문서, 발표 자료    PNG
인쇄물             SVG
프로필, 파비콘     심볼 d! 또는 앱 아이콘


3. 꼭 지킬 것

- 로고는 잉크 또는 흰색으로만 씁니다. 다른 색이나 그라데이션을 입히지 않습니다.
- 다시 그리거나 글꼴로 흉내 내지 않고, 원본 파일을 그대로 씁니다.
- 비율을 바꾸거나, 돌리거나, 그림자와 효과를 넣지 않습니다.
- 워드마크 둘레에는 워드마크 높이의 1/2만큼 여백을 둡니다.
- 최소 크기: 워드마크 화면 높이 12px, 인쇄 4mm. 심볼 화면 16px, 인쇄 5mm. 앱 아이콘 28px.
- 사진 위에는 흰색을 씁니다. 밝은 사진에는 잉크 그늘을 먼저 깔고, 복잡한 사진에서는 사진 밖 여백에 둡니다.


4. 색 값

디토 퍼플   HEX #AA4AF4   RGB 170 74 244   CMYK 54 56 0 0
잉크        HEX #1C1722   RGB 28 23 34     CMYK 76 78 50 66
흰색        HEX #FFFFFF   RGB 255 255 255  CMYK 0 0 0 0

CMYK는 sRGB 값을 일반 CMYK 프로파일로 바꾼 참고값입니다. 인쇄물은 교정쇄로 색을 확인합니다.


5. 표기

한국어 문장 안에서는 디토, 로고 옆과 첫 화면에서는 Ditto!라고 씁니다.
DITTO, ditto, 디토!, Ditto App이라고 쓰지 않습니다.


6. 문의

가이드에 없는 쓰임이나 판단이 어려운 경우에는 추측하지 않고 먼저 문의합니다.
support@ditto.place
https://ditto.place/brand/
"""

DL = '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M8 2v8m0 0L4.5 6.5M8 10l3.5-3.5M3 13h10" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def v(rel):
    return f"/assets/brand/{rel}?v={hashlib.md5((A / rel).read_bytes()).hexdigest()[:8]}"


def kit(name):
    return f"/assets/brand/kit/{name}"


def size(p):
    n = p.stat().st_size
    return f"{n / 1048576:.1f}MB" if n >= 1048576 else f"{max(1, round(n / 1024))}KB"


def make_zip():
    """내용이 같으면 같은 파일이 나오도록 시간과 순서를 고정한다."""
    out = A / "kit" / ZIP
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def put(arc, data):
            i = zipfile.ZipInfo(f"Ditto_Brand_Kit_v{VER}/{arc}", date_time=(2026, 12, 27, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
            z.writestr(i, data)
        for folder, name in KIT:
            put(f"{folder}/{name}", (A / "kit" / name).read_bytes())
        put("README.txt", README.encode("utf-8"))
    return out


def get(name, kinds, label):
    return "".join(f'<a class="btn" href="{kit(f"{name}.{k}")}" download aria-label="{e(label)} {k.upper()} 받기">{DL}{k.upper()}</a>' for k in kinds)


def asset(cls, stage, img, w, h, title, sub, name, kinds):
    return (f'<li class="card"><div class="stage {stage}"><img class="{cls}" src="{v("kit/" + img)}" alt="" width="{w}" height="{h}" loading="lazy"></div>'
            f'<div class="txt"><h3>{e(title)}</h3><p class="sub">{e(sub)}</p><div class="row">{get(name, kinds, title)}</div></div></li>')


def swatch(name, hx, rgb, cmyk, cls=""):
    light = hx in ("#FFFFFF", "#F9F871")
    f = "#1C1722" if light or hx in ("#07E7B4", "#FA97E2", "#FF925D", "#48B5F4") else "#fff"
    return (f'<li class="card sw{" light" if light else ""}{cls}"><button type="button" class="chip" style="--c:{hx};--f:{f}{";--p:rgba(255,255,255,.5)" if f != "#fff" and not light else ""}" data-copy="{hx}" aria-label="{e(name)} {hx} 복사">'
            f'<b>{e(name)}</b><span class="cp">{hx}</span></button>'
            f'<dl><dt>HEX</dt><dd>{hx}</dd><dt>RGB</dt><dd>{rgb}</dd><dt>CMYK</dt><dd>{cmyk}</dd></dl></li>')


def dont(kind, text, wm, line):
    m = f'style="--m:url({wm})"'
    inner = {
        "type": '<span class="type" aria-hidden="true">ditto!</span>',
        "stretch": f'<img class="wm stretch" src="{wm}" alt="" width="370" height="134" loading="lazy">',
        "c1": f'<span class="mask c1" {m}></span>',
        "c2": f'<span class="mask c2" {m}></span>',
        "line": line,
        "rot": f'<img class="wm rot" src="{wm}" alt="" width="370" height="134" loading="lazy">',
        "busy": f'<img class="ph" src="{v("ph/busy.webp")}" alt="" width="960" height="640" loading="lazy"><img class="wm on" src="{wm}" alt="" width="370" height="134" loading="lazy">',
        "fx": f'<img class="wm fx" src="{wm}" alt="" width="370" height="134" loading="lazy">',
    }[kind]
    return f'<li class="card dont"><div class="stage white">{inner}</div><p>{e(text)}</p></li>'


def page():
    z = make_zip()
    ink, white = v("kit/ditto-wordmark-ink.svg"), v("kit/ditto-wordmark-white.svg")
    svg = (A / "kit/ditto-wordmark-ink.svg").read_text(encoding="utf-8")
    line = re.sub(r'<svg[^>]*>', '<svg class="line" viewBox="-4 -4 378 142" fill="none" aria-hidden="true">', svg, count=1)
    line = re.sub(r'fill="#1C1722"', 'fill="none" stroke="#1C1722" stroke-width="5" stroke-linejoin="round"', line)
    line = re.sub(r'<defs>.*?</defs>', '', line, flags=re.S).replace(' clip-path="url(#clip0_2090_4742)"', "").replace("\n", "")
    assert 'stroke="#1C1722"' in line
    toc = "".join(f'<a href="#{i}">{e(n)}</a>' for i, n in TOC)
    dock = '<nav class="dock" aria-label="안내">' + "".join(f'<a href="{u}">{e(n)}</a>' for n, u in DOCK) + "</nav>"
    dk = f'/assets/home/dock.css?v={hashlib.md5((ROOT / "assets/home/dock.css").read_bytes()).hexdigest()[:8]}'
    wm = lambda src, cls="wm": f'<img class="{cls}" src="{src}" alt="" width="370" height="134" loading="lazy">'
    ph = lambda n: f'<img class="ph" src="{v(f"ph/{n}.webp")}" alt="" width="960" height="640" loading="lazy">'
    bg = lambda stage, inner, title, sub, text: f'<li class="card"><div class="stage {stage}">{inner}</div><div class="txt"><h3>{e(title)} <span class="sub">{e(sub)}</span></h3><p class="sub">{e(text)}</p></div></li>'
    title, desc = "브랜드 가이드라인", "디토의 로고, 색, 표기 기준과 로고 파일"
    body = f'''<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="bar"><div class="bar-in"><a class="home" href="/" aria-label="디토 홈"><img src="/assets/wordmark.svg" alt="" width="66" height="24"></a><span class="here">{title}</span><a class="btn dark" href="{kit(ZIP)}" download>{DL}브랜드 키트 받기</a></div></header>
<div class="wrap">
<nav class="toc" aria-label="목차"><b>목차</b>{toc}</nav>
<main id="main">
<section class="hero">
  <h1>{title}</h1>
  <p class="lead">디토를 소개하거나 함께 일할 때 쓰는 로고, 색, 표기 기준이에요. 로고는 원본 파일을 그대로 써 주세요.</p>
  <div class="act"><a class="btn dark big" href="{kit(ZIP)}" download>{DL}브랜드 키트 받기</a><a class="btn big" href="#contact">문의하기</a></div>
  <p class="meta">버전 {VER}, 2026년 12월. 브랜드 키트는 ZIP 파일 하나({size(z)})예요.</p>
</section>

<section class="sec" id="logo">
  <h2>로고</h2>
  <p class="lead">디토의 워드마크예요. 글자가 아닌 그림이라 글꼴로 흉내 내거나 다시 그리지 않아요. 잉크 또는 흰색으로만 쓰고, 언제나 원본 파일을 그대로 써요.</p>
  <ul class="grid g2" role="list">
    {asset("wm", "", "ditto-wordmark-ink.svg", 370, 134, "워드마크 잉크", "밝은 바탕에 써요", "ditto-wordmark-ink", ("svg", "png"))}
    {asset("wm", "ink", "ditto-wordmark-white.svg", 370, 134, "워드마크 흰색", "어두운 바탕, 디토 퍼플, 플루이드, 사진 위에 써요", "ditto-wordmark-white", ("svg", "png"))}
  </ul>
</section>

<section class="sec" id="symbol">
  <h2>심볼과 앱 아이콘</h2>
  <p class="lead">공식적인 자리일수록 워드마크를, 공간이 좁을수록 앱 아이콘을 먼저 써요. 한 화면에는 셋 중 하나만 써요.</p>
  <ol class="grid g3 rank" role="list">
    <li><small>1순위</small><b>워드마크</b><span>브랜드를 대표하는 자리</span></li>
    <li><small>2순위</small><b>앱 아이콘</b><span>홈 화면, 작은 프로필</span></li>
    <li><small>3순위</small><b>심볼 d!</b><span>워드마크가 들어갈 수 없는 아주 작은 공간</span></li>
  </ol>
  <ul class="grid g3" role="list">
    {asset("sy", "", "ditto-symbol-ink.svg", 214, 204, "심볼 d! 잉크", "밝은 바탕에 써요", "ditto-symbol-ink", ("svg", "png"))}
    {asset("sy", "ink", "ditto-symbol-white.svg", 214, 204, "심볼 d! 흰색", "어두운 바탕에 써요", "ditto-symbol-white", ("svg", "png"))}
    {asset("ic", "", "ditto-app-icon-1024.png", 1024, 1024, "앱 아이콘", "바이올렛 Glass 하나만 써요. 모양과 색을 바꾸지 않아요", "ditto-app-icon-1024", ("png",))}
  </ul>
</section>

<section class="sec" id="space">
  <h2>여백과 최소 크기</h2>
  <p class="lead">로고 둘레에는 숨 쉴 자리를 두고, 알아볼 수 없을 만큼 작게 쓰지 않아요.</p>
  <ul class="grid g2" role="list">
    <li class="card"><div class="cs" role="img" aria-label="워드마크 둘레에 높이의 2분의 1만큼 여백을 둔 그림"><div class="zone">{wm(ink, "")}<i class="t">½A</i><i class="l">½A</i><i class="a">A</i></div></div>
      <div class="txt"><h3>여백</h3><p class="sub">A는 워드마크의 높이예요. 둘레에 높이의 ½만큼 비우고, 이 안에는 다른 글자나 그림을 두지 않아요.</p></div></li>
    <li class="card"><ul class="mins" role="list">
      <li><span class="pic"><img src="{ink}" alt="" width="33" height="12" style="height:12px;width:auto"></span><div><b>워드마크</b><span>화면 높이 12px, 인쇄 4mm</span></div></li>
      <li><span class="pic"><img src="{v("kit/ditto-symbol-ink.svg")}" alt="" width="17" height="16" style="height:16px;width:auto"></span><div><b>심볼 d!</b><span>화면 16px, 인쇄 5mm</span></div></li>
      <li><span class="pic"><img src="{v("kit/ditto-app-icon-1024.png")}" alt="" width="28" height="28" style="width:28px;border-radius:22.5%"></span><div><b>앱 아이콘</b><span>화면 28px</span></div></li></ul>
      <div class="txt"><h3>최소 크기</h3><p class="sub">왼쪽 그림이 실제 크기예요. 이보다 작게는 쓰지 않아요. 워드마크가 48px보다 작아지면 심볼 d!로 바꿔 써요.</p></div></li>
  </ul>
</section>

<section class="sec" id="background">
  <h2>바탕 위 로고</h2>
  <p class="lead">바탕에 따라 잉크와 흰색 가운데 로고가 더 또렷하게 보이는 쪽을 골라요. 사진이나 글과 함께 쓸 때는 왼쪽 위나 왼쪽 아래에 둬요.</p>
  <ul class="grid g3" role="list">
    {bg("soft", wm(ink), "밝은 색", "잉크", "밝은 색 위에는 잉크 워드마크를 써요.")}
    {bg("ink", wm(white), "어두운 색", "흰색", "잉크처럼 어두운 색 위에는 흰색을 써요.")}
    {bg("fluid", wm(white), "디토 퍼플, 플루이드", "흰색", "디토 퍼플과 플루이드 위에는 흰색을 써요.")}
    {bg("", ph("dark") + wm(white, "wm bl"), "어두운 사진", "흰색", "어두운 사진 위에는 흰색을 그대로 올려요.")}
    {bg("", ph("bright") + '<span class="shade"></span>' + wm(white, "wm bl"), "밝은 사진", "잉크 그늘 위 흰색", "밝은 사진은 아래쪽에 잉크 그늘을 깔고 그 위에 흰색을 올려요.")}
    {bg("split", ph("busy") + wm(ink, "wm bl"), "복잡한 사진", "사진 밖 여백에 잉크", "복잡한 사진에는 올리지 않고, 사진 밖 여백에 잉크로 둬요.")}
  </ul>
</section>

<section class="sec" id="donts">
  <h2>쓰지 않는 예</h2>
  <p class="lead">워드마크를 다시 그리거나, 비율을 바꾸거나, 아무 색이나 입히지 않아요.</p>
  <ul class="grid g4" role="list">
    {"".join(dont(k, t, ink, line) for k, t in DONTS)}
  </ul>
</section>

<section class="sec" id="color">
  <h2>색</h2>
  <p class="lead">디토의 코어 컬러는 퍼플이에요. 디토 퍼플이 브랜드의 얼굴이고, 잉크와 흰색이 바탕과 글자를 받쳐요. 색을 누르면 HEX 값이 복사돼요.</p>
  <ul class="grid g3" role="list">
    {swatch(*COLORS["main"], cls=" main")}
    {"".join(swatch(*c, cls=" main") for c in COLORS["base"])}
  </ul>
  <h3 class="sub-h">플루이드 여섯 색</h3>
  <ul class="grid g3 keep2" role="list">
    {"".join(swatch(*c) for c in COLORS["fluid"])}
  </ul>
  <ul class="note" role="list">
    <li>퍼플 위 로고와 글자는 흰색이에요.</li>
    <li>플루이드는 표지, 포스터처럼 넓은 면에 한 화면에 한 가지만 쓰고, 위에는 흰색 로고와 흰색 글자만 올려요.</li>
    <li>화면(앱, 웹)은 HEX와 RGB 값이 기준이에요. CMYK는 인쇄 시안을 위한 참고값이라, 인쇄물은 교정쇄로 색을 확인해 주세요.</li>
    <li>별색(PANTONE)은 아직 지정하지 않았어요.</li>
  </ul>
</section>

<section class="sec" id="names">
  <h2>이름과 용어</h2>
  <p class="lead">로고 옆과 첫 화면에서는 Ditto!, 한국어 문장 안에서는 디토라고 써요. 기사, 소개 글, 협업 문서에서 같은 표기를 써 주세요.</p>
  <div class="grid names">
    <div class="card terms"><table><thead><tr><th scope="col">한국어</th><th scope="col">English</th><th scope="col">뜻</th></tr></thead><tbody>
      {"".join(f'<tr><td><small>{e(k)}</small><b>{e(ko)}</b></td><td class="en" lang="en">{e(en)}</td><td>{e(m)}</td></tr>' for k, ko, en, m in TERMS)}
    </tbody></table></div>
    <div class="card wrong"><ul role="list" aria-label="쓰지 않는 표기">
      {"".join(f"<li><b>{e(w)}</b><span>{e(r)}</span></li>" for w, r in WRONG)}
    </ul></div>
  </div>
</section>

<section class="sec" id="media">
  <h2>소개 자료</h2>
  <p class="lead">기사와 소개 글에 쓸 수 있는 문구와 화면이에요. 문구는 그대로 옮겨 쓰고, 화면은 자르거나 색을 바꾸지 않아요.</p>
  <div class="card copy"><ul role="list">
    {"".join(f'<li><small>{e(k)}</small><div><p>{e(ko)}</p><button type="button" class="cp" data-copy="{e(ko)}" aria-label="{e(k)} 한국어 복사">복사</button></div><div lang="en"><p>{e(en)}</p><button type="button" class="cp" data-copy="{e(en)}" data-done="Copied" aria-label="{e(k)} 영어 복사">Copy</button></div></li>' for k, ko, en in COPY)}
  </ul></div>
  <ul class="grid g3 shots" role="list">
    {"".join(f'<li class="card shot"><div class="stage"><img src="{v("screens/" + f)}" alt="{e(n)} 화면" width="780" height="1688" loading="lazy"></div><div class="txt"><h3>{e(n)}</h3><p class="sub">플래터 예시 화면, 780 × 1688</p><div class="row"><a class="btn" href="/assets/brand/screens/{f}" download aria-label="{e(n)} PNG 받기">{DL}PNG</a></div></div></li>' for f, n in SHOTS)}
  </ul>
</section>

<section class="sec" id="contact">
  <div class="ask">
    <h2>문의</h2>
    <b class="mail">support@ditto.place</b>
    <p>가이드에 없는 쓰임이나 판단이 어려운 경우에는 추측하지 않고 먼저 물어봐 주세요. 협업과 보도 문의도 여기로 받아요.</p>
    <div class="row"><a class="btn" href="mailto:support@ditto.place">메일 쓰기</a><button type="button" class="btn ghost" data-copy="support@ditto.place">주소 복사</button></div>
  </div>
</section>
</main>
</div>
{dock}
<p class="say" id="say" role="status" aria-live="polite"></p>
<script src="{v("brand.js")}" defer></script>'''
    return f'''<!doctype html>
<html lang="ko" class="info">
<head>
<meta charset="utf-8">
<!-- scripts/build_brand.py 가 만든 파일이에요. 문구는 그 스크립트에서 고쳐요 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-C48LYYMB80"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-C48LYYMB80');</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} | Ditto!</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://ditto.place/brand/">
<meta property="og:title" content="{title} | Ditto!"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://ditto.place/assets/og/home-front.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3F0F7">
<link rel="icon" href="/favicon.ico?v=d5cd6e2bb3" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://cdn.jsdelivr.net">
<link href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" rel="stylesheet" media="print" onload="this.media='all'"><noscript><link href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" rel="stylesheet"></noscript>
<link rel="stylesheet" href="{v("brand.css")}">
<link rel="stylesheet" href="{dk}">
</head>
<body>
{body}
</body>
</html>
'''


def main():
    s = page()
    assert "·" not in s and "—" not in s, "가운뎃점과 긴 줄표는 쓰지 않아요"
    (ROOT / "brand").mkdir(exist_ok=True)
    (ROOT / "brand/index.html").write_text(s, encoding="utf-8")
    sm = ROOT / "sitemap.xml"; t = sm.read_text(encoding="utf-8")
    if "https://ditto.place/brand/" not in t:
        t = t.replace("  <url><loc>https://ditto.place/contact/</loc></url>\n", "  <url><loc>https://ditto.place/contact/</loc></url>\n  <url><loc>https://ditto.place/brand/</loc></url>\n", 1)
        assert "https://ditto.place/brand/" in t; sm.write_text(t, encoding="utf-8")
    print("brand/", len(s) // 1024, "KB,", ZIP, size(A / "kit" / ZIP))


if __name__ == "__main__":
    main()
