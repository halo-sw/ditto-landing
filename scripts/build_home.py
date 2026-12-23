#!/usr/bin/env python3
"""ditto.place 첫 화면 만들기: / (한국어)와 /en/ (영어)을 한 틀에서 찍어 낸다.

  python3 scripts/build_home.py

문구는 아래 KO, EN 두 묶음만 고치면 된다. 모양은 assets/home/home.css, 동작은 assets/home/home.js.
글꼴(assets/home/pretendard-home.woff2)은 두 쪽에 나오는 글자만 담아 매번 새로 만든다.
졸업전시용 예전 랜딩은 /archive/ 에 따로 있고 scripts/build_en.py 가 영문판을 만든다.
"""
import hashlib, html, json, math, os, sys, re
from pathlib import Path
from build_info import dock

ROOT = Path(__file__).resolve().parent.parent
TTF = Path(os.environ.get("PRETENDARD_TTF", Path.home() / "Library/Fonts/PretendardVariable.ttf"))
STORE = "https://apps.apple.com/kr/app/id6824991758?ct=%s&mt=8"

KO = dict(
    lang="ko", url="https://ditto.place/", other="/en/", other_lang="en", other_name="English", locale="ko_KR",
    title="Ditto! 통하면 디토해", desc="좋아하는 것을 놓고, 친구의 위젯을 꾹 눌러 가져와요. 친한 친구와 만드는 우리만의 공간, 디토.",
    skip="본문으로 바로 가기", home="디토 홈", cta="앱 받기", store="App Store에서 받기",
    h1="통하면 디토해!", sub="친한 친구끼리 쓰는 소셜 앱이에요.\n친구 사진이 마음에 들면 꾹 눌러 가져와요.",
    heart="디토 아이콘. 1.5초 동안 누르면 하트가 돌면서 디토돼요",
   
    core=[("플래터", "좋아하는 것만 골라 담은 내 프로필", "똑같은 칸에 사진을 줄 세우는 대신, 사진, 음악, 글을 원하는 크기로 골라 한 판에 담아요. 친구는 여기 놀러 와서 요즘 내가 뭘 좋아하는지 알게 돼요."),
          ("디토", "“나도 좋아!” 하고 가져오는 일", "친구 플래터에서 마음에 드는 사진을 꾹 누르면 내 플래터에도 놓여요. 하트만 누르고 지나치는 대신, 취향이 통한 흔적이 서로에게 남아요."),
          ("주파수", "친구의 친구와 가까워진 만큼 켜지는 신호", "댓글을 달고, 이야기하고, 디토할수록 또렷해져요. 다 켜지면 그때 친구 신청이 열려요.")],
    tour_h="친한 친구와\n디토는 이렇게 써요", tour_p="궁금한 기능을 눌러 보세요.",
    tour=[("플래터 꾸미기", "내 방을 꾸미듯\n좋아하는 걸 놓아요", "사진, 음악, 글 위젯을 한 판에 올리면 그대로 내 프로필이 돼요.", ["위젯의 크기와 자리를 마음대로 바꿔요", "바탕은 테마나 내 사진으로 골라요", "친구가 놀러 오면 이 모습 그대로 보여요"]),
          ("디토하기", "나도 좋아하면\n꾹 눌러 가져와요", "유나의 사진이 마음에 들면 1.5초만 꾹 누르세요. 내 플래터에도 똑같이 놓여요.", ["누구에게서 가져왔는지 이름이 남아요", "유나에게도 디토했다고 알려 줘요", "사진, GIF, 영상을 디토할 수 있어요"]),
          ("친구 소식", "친구가 올린 위젯을\n하나씩 봐요", "친구가 새 위젯을 올리면 친구 탭에 떠요. 마음에 들면 그 자리에서 답해요.", ["댓글과 리액션을 바로 남겨요", "이름을 누르면 친구 플래터로 놀러 가요", "친구는 15명까지, 가까운 사람만 모여요"]),
          ("그룹 대화", "이야기하다가\n위젯도 보내요", "친한 친구끼리 방을 만들어 이야기해요. 내 플래터의 위젯도 바로 보낼 수 있어요.", ["사진, 영상, 스티커를 함께 보내요", "메시지마다 답장과 리액션을 남겨요", "대화는 30일이 지나면 지워져요"]),
          ("방명록", "놀러 간 김에\n한마디 남겨요", "친구 플래터에 들렀다면 방명록에 인사를 남겨 보세요. 안부를 묻기 딱 좋은 자리예요.", ["친구끼리만 글을 남길 수 있어요", "새 글이 오면 바로 알려 드려요", "주인이 답글을 달 수 있어요"])],
    tx=dict(nari="유나의 플래터", me="내 플래터", taeyul="도윤", ago="18분 전", up="스티커 보드 위젯을 올렸어요", bom="서아", c1="고래 스티커 너무 귀엽다", gyeol="민재", c2="나도 필름 붙일래", room="동네 산책 모임", m1="어제 만난 고양이 찍었어?", m2="창가에 있던 거 보낼게", m3="이거 느낌 좋다! 디토할래", gbk="방명록", gb="다녀간 마음", gbs="안부 남기기", g1="사진 고르는 눈이 점점 좋아져", g2="토요일에 필름 같이 찾으러 가자", yeoul="채린", g3="새 스티커 뭐야, 나도 줘!", now="방금"),
    fq_who="도윤", fq_add="친구 신청", wx=dict(cup="아침은 크루아상"),
    st_tag="미리 보기", st_h="내 마음대로\n위젯을 만들어 보세요", st_p="만들고 싶은 걸 한 문장으로 쓰면 위젯이 돼요.\n색도 내용도 내 취향대로 바꿔요.",
    st_n="디토 스튜디오는 지금 준비하고 있어요. 위 위젯은 미리 만들어 둔 예시예요.", st_pick="만들어 볼 위젯 고르기", st_color="위젯 색 고르기", st_c=["장미", "레몬", "바다", "하늘", "라일락"],
    st_i=["제주 여행까지 남은 날", "주말에 뭐 할지 투표", "친구에게 하루 한 질문"],
    st=dict(d1="제주 여행", d2="1월 4일 월요일에 출발", v0="같이 골라 줘", v1="주말에 뭐 할까?", v2="전시 보러 가기", v3="한강에서 라면", v4="집에서 영화", q0="오늘의 질문", q1="요즘 가장 많이 듣는 노래는?", q2="퇴근길엔 무조건 재즈", q3="캐럴 벌써 한 달째"),
    end_h="생각나는 친구가 있다면\n오늘 디토해요",
    privacy="개인정보 처리방침", terms="이용약관", contact="문의하기", archive="졸업전시", foot="바닥글",
    menu=["디토", "플래터", "기능", "스튜디오"],
    yuna="유나", hop="하트 색 바꾸기", inks_label="하트 색 고르기", inks=["퍼플", "핑크", "피치", "민트", "시안"],
    js=dict(menu="메뉴", close="닫기", hold="하트를 꾹 눌러 보세요", holding="계속 누르세요", early="조금만 더 길게 눌러 보세요", done="디토됐어요!"),
)
EN = dict(
    lang="en", url="https://ditto.place/en/", other="/", other_lang="ko", other_name="한국어", locale="en_US",
    title="Ditto! When it clicks, Ditto", desc="Set out the things you love, and press and hold a friend’s widget to bring it home. Ditto is a place you make with close friends.",
    skip="Skip to content", home="Ditto home", cta="Get the app", store="Get it on the App Store",
    h1="When it clicks, Ditto!", sub="A social app for close friends.\nLove a friend’s photo? Hold it to bring it home.",
    heart="Ditto icon. Hold for 1.5 seconds and the heart spins into a Ditto",
   
    core=[("Platter", "Your profile, filled only with what you love", "Instead of lining up photos in identical squares, pick photos, music, and notes in any size and serve them on one platter. Friends drop by to see what you’re into."),
          ("Ditto", "Saying “me too!” and bringing it home", "Press and hold a photo you love on a friend’s Platter and it lands on yours. More than a passing like, it leaves a mark for both of you."),
          ("Frequency", "A signal that lights up as you get closer", "Comment, chat, and Ditto with a friend of a friend and it gets clearer. Once it’s fully lit, a friend request opens.")],
    tour_h="How close friends\nuse Ditto", tour_p="Tap a feature to see how it works.",
    tour=[("Fill a Platter", "Set out what you love,\nlike decorating a room", "Put photo, music, and text widgets on one Platter and it becomes your profile.", ["Change the size and place of any widget", "Pick a theme or your own photo as the backdrop", "Friends who visit see it just like this"]),
          ("Ditto", "Love it too?\nHold to bring it home", "If you like Yuna’s photo, hold it for 1.5 seconds. It lands on your Platter too.", ["Their name stays on it, so you know where it came from", "Yuna hears that you Dittoed it", "Works with photos, GIFs, and videos"]),
          ("Friends’ news", "See what friends add,\none widget at a time", "New widgets show up in the Friends tab, and you can answer right there.", ["Leave a comment or a reaction", "Tap a name to visit their Platter", "Up to 15 friends, so it stays close"]),
          ("Group chat", "Send a widget\nmid-conversation", "Make a room with close friends and talk. You can send widgets from your Platter too.", ["Share photos, videos, and stickers", "Reply or react to any message", "Chats are deleted after 30 days"]),
          ("Guestbook", "Leave a note\nwhile you’re there", "Dropped by a friend’s Platter? Say hello in the guestbook.", ["Only friends can write in it", "We’ll tell you when a new note arrives", "The owner can write back"])],
    tx=dict(nari="Yuna’s Platter", me="My Platter", taeyul="Doyun", ago="18 min ago", up="Added a sticker board", bom="Seoa", c1="That whale sticker is so cute", gyeol="Minjae", c2="I want the film one too", room="Walking crew", m1="Did you get that cat yesterday?", m2="Sending the window one", m3="Love this! I’m Dittoing it", gbk="Guestbook", gb="Who stopped by", gbs="Leave a note", g1="Your photos keep getting better", g2="Let’s pick up the film on Saturday", yeoul="Chaerin", g3="New stickers? I want some!", now="Just now"),
    fq_who="Doyun", fq_add="Add friend", wx=dict(cup="Croissant first"),
    st_tag="Preview", st_h="Make a widget\nthat’s all yours", st_p="Describe it in one sentence and it becomes a widget.\nThen change the color and words until it feels like you.",
    st_n="Ditto Studio is still in the works. These widgets are samples we made ahead of time.", st_pick="Pick a widget to try", st_color="Pick a widget color", st_c=["Rose", "Lemon", "Ocean", "Sky", "Lilac"],
    st_i=["Days until our Jeju trip", "A vote for the weekend", "One question a day"],
    st=dict(d1="Jeju trip", d2="Leaving Mon, Jan 4", v0="Help me choose", v1="What should we do?", v2="See an exhibition", v3="Ramen by the river", v4="Movie at home", q0="Question of the day", q1="What song is on repeat lately?", q2="Jazz on the way home", q3="Carols, all month"),
    end_h="Thinking of a friend?\nDitto them today",
    privacy="Privacy policy", terms="Terms", contact="Contact", archive="Graduation show", foot="Footer",
    menu=["Ditto", "Platter", "Features", "Studio"],
    yuna="Yuna", hop="Change the heart color", inks_label="Pick a heart color", inks=["Purple", "Pink", "Peach", "Mint", "Cyan"],
    js=dict(menu="Menu", close="Close", hold="Press and hold the heart", holding="Keep holding", early="Hold a little longer", done="Dittoed!"),
)

# 디토 아이콘 (원본: 앱 저장소 web/studio/js/heart.js, 앱 DittoHeartIcon.swift)
S = 40; Hh = S / (2 * math.sqrt(2)); C = 38.14; D = S / math.sqrt(2); K = 4.2 / math.sqrt(2)


# 3D 하트를 찍은 그림: 카드, 맨 아래, WebGL이 없는 기기의 첫 화면에 쓴다 (모델: heart_mesh.py, heart3d.js)
HEART = '<img class="mini" src="/assets/home/heart3d.webp?v=3" alt="" width="720" height="460">'


# 디토되면 튀어나오는 앱의 젤리 스티커 팩
JELLY = ['bubble-duck', 'cola-dino', 'ice-dolphin', 'jelly-egg', 'butterfly-bonbon', 'jelly-cactus', 'citrus-bolt', 'jelly-saturn', 'grape-knot', 'ice-cursor']
MENU = "/assets/home/menu/%s.webp?v=7"
# 하트 속 액체 색 5종: 앱의 브랜드 색 계열 (DittoFluidFill.swift DittoBrandFamily.fluid, 퍼플과 겹치는 딥 퍼플은 뺌). [가운데, 왼쪽, 오른쪽, 바탕]
TONES = [('#FEF2F6', '#F8D6E2', '#DDBECD', '#682A47'), ('#FFFCE8', '#FFEFB0', '#FAD9A6', '#644700'), ('#E9FCF5', '#C2F0E6', '#A9D6EF', '#0B4C60'), ('#F1F9FF', '#D0E7FF', '#B2C9F1', '#25467A'), ('#F8F3FE', '#E9DFF8', '#C3BAD2', '#463A63')]
INKS = [("#AA4AF4", "#6655D2", "#FA97E2", "#EBD5FC"), ("#FA97E2", "#FF2CBF", "#FF5488", "#FEE8F9"), ("#FF925D", "#F9F871", "#FA97E2", "#FFE7DB"),
        ("#07E7B4", "#F9F871", "#39B9CC", "#C8FAEE"), ("#48B5F4", "#27E5F2", "#398FE8", "#D7EFFD")]
# 바닥 그림자와 고른 동그라미 그림자 색 (노란 쪽을 쓰면 그림자가 탁해 보인다)
GLOW = ["#6655D2", "#FF2CBF", "#FF925D", "#39B9CC", "#398FE8"]


LINE = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
APPLE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.050 20.280c-.980.950-2.050.800-3.080.350-1.090-.460-2.090-.480-3.240 0-1.440.620-2.200.440-3.060-.350C2.790 15.250 3.510 7.590 9.050 7.310c1.350.070 2.290.740 3.080.800 1.180-.240 2.310-.930 3.570-.840 1.510.120 2.650.720 3.400 1.800-3.120 1.870-2.380 5.980.480 7.130-.570 1.500-1.310 2.990-2.540 4.090l.010-.010zM12.030 7.250c-.150-2.230 1.660-4.070 3.740-4.250.290 2.580-2.340 4.500-3.740 4.250z"/></svg>'
CHEV = f'<svg {LINE % 2}><path d="M6 9l6 6 6-6"/></svg>'


def ver(p):
    return hashlib.sha1((ROOT / p.lstrip("/")).read_bytes()).hexdigest()[:8]


def v(p):
    return f"{p}?v={ver(p)}"


def page(t):
    e = html.escape
    pill = lambda ct, small=False: f'<a class="pill{" s" if small else ""}" href="{e(STORE % ct)}">{"" if small else APPLE}{e(t["cta"] if small else t["store"])}</a>'
    # 플래터 = 앱의 실제 플래터를 테마 바탕째로
    im = lambda c, s: f'<img class="{c}" src="{s}" alt="" loading="lazy">'
    pics = [f'<div class="pic"><span class="ph">{im("", v("/assets/home/tour/room-nari.webp"))}</span></div>',
            f'<div class="pic w3"><button type="button" class="hop" aria-label="{e(t["hop"])}"><i></i>{HEART}<canvas aria-hidden="true"></canvas></button></div>', f'<div class="pic w2"><div class="live" aria-hidden="true"><img src="{v("/assets/home/av/taeyul.webp")}" alt="" width="48" height="48" loading="lazy"><b>{e(t["fq_who"])}</b><canvas class="freq" data-p=".1167"></canvas><i>{e(t["fq_add"])}</i></div></div>']
    core = "".join(f'<li>{p}<h3>{e(k)}</h3><p class="def">{e(a)}</p><p>{e(b)}</p></li>' for p, (k, a, b) in zip(pics, t["core"]))
    # 위젯 = 사람마다 상황이 있는 플래터 한 조각 (예시 인물). 글자는 화면 글자라 영어판도 번역된다
    w = {k: e(a).replace("\n", "<br>") for k, a in t["wx"].items()}
    P = lambda k: v(f"/assets/home/ph/{k}.webp")
    HT = lambda c: f'<img class="hh1" src="{v(f"/assets/home/heart-{c}.webp")}" alt="" loading="lazy">'
    # 디토 스튜디오 티저: 한 문장이 위젯이 되는 모습 (바탕색 = 앱 스튜디오의 그라데이션 tokens.js GRADS)
    q = {k: e(a) for k, a in t["st"].items()}
    who = lambda k: im("av", v(f"/assets/home/av/{k}.webp"))
    made = (f'<div class="sw s1 on" data-tone="3"><p class="k">{q["d1"]}</p><strong>D-12</strong><p class="s">{q["d2"]}</p><span class="days">{"<i></i>" * 12}</span><img class="jl" src="/assets/cast/pack-stickers/01-jelly/ice-dolphin.webp" alt="" loading="lazy"></div>'
            + f'<div class="sw s2" data-tone="1"><p class="k">{q["v0"]}</p><h3>{q["v1"]}</h3>' + "".join(f'<button type="button" data-n="{n}" aria-pressed="false"><u></u><span>{q[k]}</span><b>{n}</b></button>' for k, n in (("v2", 3), ("v3", 2), ("v4", 1))) + '</div>'
            + f'<div class="sw s3" data-tone="0"><p class="k">{q["q0"]}</p><h3>{q["q1"]}</h3><p class="an">{who("bom")}<span>{q["q2"]}</span></p><p class="an">{who("gyeol")}<span>{q["q3"]}</span></p></div>')
    ideas = "".join(f'<button type="button" aria-pressed="{str(n == 0).lower()}">{e(a)}</button>' for n, a in enumerate(t["st_i"]))
    tones = "".join(f'<button type="button" style="--a:{a};--b:{m};--c:{c}" data-ink="{k}" aria-label="{e(n)}" aria-pressed="{str(i == 3).lower()}"></button>' for i, ((a, m, c, k), n) in enumerate(zip(TONES, t["st_c"])))
    # 첫 화면에서 마우스를 따라 나타나는 것들: 실제 위젯과 스티커를 번갈아
    J1 = lambda k: f'<img class="ts" src="/assets/cast/pack-stickers/01-jelly/{k}.webp" alt="">'
    T1 = lambda k: f'<img class="tp1" src="{P("h-" + k)}" alt="">'
    trail = "".join([T1("cat"), J1("bubble-duck"), T1("cherry"), J1("ice-dolphin"), T1("leaves"), J1("jelly-saturn"), T1("cake"), J1("jelly-egg"), T1("flowers"), J1("butterfly-bonbon"), T1("camera"), J1("cola-dino")])
    x = {k: e(a) for k, a in t["tx"].items()}
    A = lambda k: im("av", v(f"/assets/home/av/{k}.webp"))
    TI = lambda k: v(f"/assets/home/tour/{k}.webp")
    scenes = ["".join(f'<span class="ph room r{n+1}">{im("", TI("room-" + k))}</span>' for n, k in enumerate(("sora", "nari", "jaemin"))),
              f'<div class="two"><figure><figcaption>{x["nari"]}</figcaption><div class="a dw">{im("", P("r-croissant"))}<b>🥐 {w["cup"]}</b>{HT("purple")}</div><span class="ring"></span>{HEART.replace("mini", "hh")}</figure><figure><figcaption>{x["me"]}</figcaption><span class="slot"></span><div class="b dw">{im("", P("r-croissant"))}<span class="fr">{A("nari")}{e(t["yuna"])}</span>{HT("purple")}</div></figure></div>',
              f'<div class="feed"><div class="who">{A("taeyul")}<p><b>{x["taeyul"]}</b><span>{x["ago"]}</span></p></div><p class="up">{x["up"]}</p><div class="wall">{im("full", v("/assets/home/wid/bg-washed-denim.webp"))}{im("wg", TI("board"))}<span class="rc">💜 3</span></div><p class="cm c1">{A("bom")}<b>{x["bom"]}</b>{x["c1"]}</p><p class="cm c2">{A("gyeol")}<b>{x["gyeol"]}</b>{x["c2"]}</p></div>',
              f'<div class="chat"><p class="rm">{x["room"]}</p><p class="you m1">{A("gyeol")}<span>{x["m1"]}</span></p><p class="mine m2"><span>{x["m2"]}</span></p><p class="mine m3">{im("wg", TI("train"))}</p><p class="you m4">{A("bom")}<span>{x["m3"]}</span></p></div>',
              # 방명록 = 앱의 방명록 위젯 그대로 (이름표, 크림색 쪽지, from. 이름, 제목)
              f'<div class="gw"><p class="gl-k">{x["gbk"]}<svg viewBox="0 0 10 10"><path d="M3 7l4-4M4 3h3v3" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/></svg></p><div class="gl-b">' + "".join(f'<div class="gn n{n+1}"><p>{x[g]}</p><span>{A(k)}from. {x[k]}</span></div>' for n, (k, g) in enumerate((("bom", "g1"), ("taeyul", "g2"), ("yeoul", "g3")))) + f'</div><p class="gl-t">{x["gb"]}</p><p class="gl-s">{x["gbs"]}</p></div>']
    CHK = f'<svg {LINE % 2.4}><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
    tabs = "".join(f'<button type="button" role="tab" id="tb{n}" aria-controls="tp{n}" aria-selected="{str(n == 0).lower()}" tabindex="{0 if n == 0 else -1}">{e(q[0])}</button>' for n, q in enumerate(t["tour"]))
    tour = "".join(f'<div class="tp{" on" if n == 0 else ""}" role="tabpanel" id="tp{n}" aria-labelledby="tb{n}"><div class="say-t"><h3>{e(h)}</h3><p>{e(d)}</p><ul role="list">{"".join(f"<li>{CHK}{e(q)}</li>" for q in li)}</ul></div><div class="tv t{n+1}" aria-hidden="true">{scenes[n]}</div></div>' for n, (_, h, d, li) in enumerate(t["tour"]))
    # 메뉴 = 지금 페이지의 순서 그대로 (그림: assets/home/menu, 실제 화면과 위젯)
    spots = [("#main", "ditto"), ("#platter", "platter"), ("#screens", "screens"), ("#studio", "studio")]
    eng = ["Ditto!", "Platter", "Features", "Studio"] if t["lang"] == "ko" else [""] * 4
    menu = "".join(f'<li><a href="{href}" data-img="{MENU % img}"' + (f' data-e="{en}"' if en else "") + f'>{e(n)}</a></li>' for n, (href, img), en in zip(t["menu"], spots, eng))
    inks = "".join(f'<button type="button" data-ink="{",".join(c)}" data-glow="{GLOW[k]}" aria-label="{e(n)}" aria-pressed="{str(k == 0).lower()}"><img alt="" width="110" height="71"></button>' for k, (c, n) in enumerate(zip(INKS, t["inks"])))
    row = dock(t["lang"]); links = re.search(r'>(<a .*</a>)<', row)[1]   # 아래에 늘 있는 줄. 휴대폰에서는 메뉴와 바닥글에 넣는다
    ld = json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "ditto!", "operatingSystem": "iOS 18.0", "applicationCategory": "SocialNetworkingApplication",
                     "url": t["url"], "image": "https://ditto.place/assets/og/home-simple.jpg", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="{t["lang"]}" class="home at-top">
<head>
<meta charset="utf-8">
<!-- scripts/build_home.py 가 만든 파일이에요. 문구는 그 스크립트에서 고쳐요 -->
<script>/* 예전 첫 화면 링크(웹 초대장 ?t=코드, 섹션 주소)는 아카이브로 */(function(l){{if(/[?&](t|hold)=/.test(l.search)||/^#(tm|close|friends|qa|x-wish|solution|h8-[a-z-]+)$/.test(l.hash))l.replace("/archive/{"en/" if t["lang"] == "en" else ""}"+l.search+l.hash)}})(location)</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-C48LYYMB80"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-C48LYYMB80');</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{t["url"]}">
<link rel="alternate" hreflang="ko" href="https://ditto.place/"><link rel="alternate" hreflang="en" href="https://ditto.place/en/"><link rel="alternate" hreflang="x-default" href="https://ditto.place/">
<meta property="og:type" content="website"><meta property="og:site_name" content="ditto!"><meta property="og:locale" content="{t["locale"]}">
<meta property="og:url" content="{t["url"]}"><meta property="og:title" content="{e(t["title"])}"><meta property="og:description" content="{e(t["desc"])}">
<meta property="og:image" content="https://ditto.place/assets/og/home-simple.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F4ECFD">
<link rel="icon" href="/favicon.ico?v=17ac6ecb5f" sizes="16x16 24x24 32x32 48x48 64x64"><link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-17ac6ecb5f.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=17ac6ecb5f">
<link rel="preload" href="/assets/home/pretendard-home.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{v("/assets/home/home.css")}"><link rel="stylesheet" href="{v("/assets/home/dock.css")}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="sr" href="#main">{e(t["skip"])}</a>
<header class="gnb x-isl" id="gnb"><div class="x-isl-box" id="xIsl">
  <div class="x-isl-bar"><a class="logo" href="#main" aria-label="{e(t["home"])}"><img src="/assets/wordmark.svg" alt="" width="66" height="24"></a>
    <button type="button" class="x-isl-t" id="xIslT" aria-expanded="false" aria-controls="xIslP"><svg class="mi" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 7h12"/><path d="M4 13h12"/></svg><span id="xIslL">{e(t["js"]["menu"])}</span></button>
    <a class="cta store" href="{e(STORE % "home_header")}" aria-label="{e(t["store"])}">{e(t["cta"])}</a></div>
  <nav class="x-isl-p tabs-nav" id="xIslP" aria-label="{e(t["js"]["menu"])}"><ul id="tabs">{menu}</ul><p class="x-isl-more">{links}</p>
    <div class="x-isl-pic" aria-hidden="true"><picture><source media="(max-width: 480px)" srcset="/assets/home/menu/ditto-narrow.webp?v=7"><img src="/assets/home/menu/ditto.webp?v=7" alt="" width="480" height="680"></picture></div></nav>
</div></header>
<main id="main">
<section class="hero">
  <div class="trail" aria-hidden="true"></div>
  <div class="mark" role="img" aria-label="Ditto!"></div>
  <div class="heart" role="button" tabindex="0" aria-label="{e(t["heart"])}">
    <canvas aria-hidden="true"></canvas>{HEART}
    <div class="hint" aria-live="polite"><span>{e(t["js"]["hold"])}</span></div>
  </div>
  <div class="inks" role="group" aria-label="{e(t["inks_label"])}" hidden>{inks}</div>
  <div class="hero-t">{pill("home_hero")}</div>
  <template id="tr">{trail}</template>
  <div class="bits" aria-hidden="true"></div>
  <template id="bit">{"".join(f'<img class="bit" src="/assets/cast/pack-stickers/01-jelly/{k}.webp" alt="" width="420" height="420">' for k in JELLY)}</template>
</section>
<section class="intro" id="platter"><h1>{e(t["h1"])}</h1><p>{e(t["sub"])}</p><ul class="grid" role="list">{core}</ul></section>
<section class="sec tour" id="screens"><h2>{e(t["tour_h"])}</h2><p class="lead">{e(t["tour_p"])}</p>
  <div class="tb" role="tablist" aria-label="{e(t["menu"][2])}">{tabs}</div><div class="tps">{tour}</div></section>
<section class="sec stu" id="studio"><p class="tag"><b>Ditto Studio</b>{e(t["st_tag"])}</p><h2>{e(t["st_h"])}</h2><p class="lead">{e(t["st_p"])}</p>
  <div class="st-c"><div class="st-s">{made}</div>
  <div class="st-k" role="group" aria-label="{e(t["st_color"])}">{tones}</div>
  <div class="st-b" aria-hidden="true"><span></span><i><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 15.5v-11M5.5 9L10 4.5 14.5 9"/></svg></i></div>
  <div class="st-i" role="group" aria-label="{e(t["st_pick"])}">{ideas}</div></div><p class="note">{e(t["st_n"])}</p></section>
<section class="end">{HEART}<h2>{e(t["end_h"])}</h2><div class="act">{pill("home_footer")}</div></section>
</main>
<footer class="foot" aria-label="{e(t["foot"])}">
  <p class="foot-m">{links}</p>
  <small>© 2026 Halo Studio</small>
  <p class="foot-s"><a href="/terms/">{e(t["terms"])}</a><a href="/archive/{"en/" if t["lang"] == "en" else ""}">{e(t["archive"])}</a><a href="{t["other"]}" lang="{t["other_lang"]}" hreflang="{t["other_lang"]}">{t["other_name"]}</a></p>
</footer>
{row}
<script type="application/json" id="t">{json.dumps(t["js"], ensure_ascii=False)}</script>
<script src="{v("/assets/home/heart-mesh.js")}" defer></script><script src="{v("/assets/home/heart3d.js")}" defer></script>
<script src="{v("/assets/home/home.js")}" defer></script>
<script src="/assets/web-count.js" data-page="home" defer></script>
</body>
</html>
'''


def font(text):
    from fontTools import subset
    if not TTF.exists():
        sys.exit(f"글꼴 원본이 없어요: {TTF} (PRETENDARD_TTF 로 알려 주세요)")
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "calt", "ccmp", "liga", "locl", "mark"]
    f = subset.load_font(str(TTF), o); s = subset.Subsetter(o)
    s.populate(unicodes=set(map(ord, text)) | set(range(0x20, 0x7F))); s.subset(f)
    subset.save_font(f, str(ROOT / "assets/home/pretendard-home.woff2"), o)


def main():
    for d in (KO, EN):
        assert "·" not in json.dumps(d, ensure_ascii=False), "가운뎃점은 쓰지 않아요"
    out = {"index.html": page(KO), "en/index.html": page(EN)}
    font("".join(out.values()))
    for p, s in out.items():
        (ROOT / p).parent.mkdir(exist_ok=True); (ROOT / p).write_text(s, encoding="utf-8")
        print(p, len(s) // 1024, "KB")


if __name__ == "__main__":
    main()
