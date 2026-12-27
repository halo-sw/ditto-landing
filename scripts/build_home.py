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
    h1="통하면 디토해!", tag="친구는 15명까지, 우리끼리 쓰는 소셜 앱", sub="친구 사진이 마음에 들면 꾹 눌러요.\n내 플래터에도 똑같이 놓여요.",
    heart="디토 아이콘. 1.5초 동안 누르면 하트가 돌면서 디토돼요",
   
    core=[("플래터", "좋아하는 것만 골라 담은 내 프로필", "사진, 음악, 글을 원하는 크기로 한 판에 담아요. 친구가 놀러 와서 구경해요."),
          ("디토", "“나도 좋아!” 하고 가져오는 일", "마음에 드는 사진을 꾹 누르면 내 플래터에도 놓여요. 누구 것인지 이름도 남아요."),
          ("주파수", "친구의 친구와 가까워진 만큼 켜지는 신호", "댓글을 달고 디토할수록 또렷해져요. 다 켜지면 친구 신청이 열려요.")],
    tour_h="친한 친구와\n디토는 이렇게 써요", tour_p="궁금한 기능을 눌러 보세요.",
    tour=[("플래터 꾸미기", "내 방을 꾸미듯\n좋아하는 걸 놓아요", "사진, 음악, 글 위젯을 한 판에 올리면 그대로 내 프로필이 돼요.", ["위젯의 크기와 자리를 마음대로 바꿔요", "바탕은 테마나 내 사진으로 골라요", "친구가 놀러 오면 이 모습 그대로 보여요"]),
          ("디토하기", "나도 좋아하면\n꾹 눌러 가져와요", "유나의 사진이 마음에 들면 1.5초만 꾹 누르세요. 내 플래터에도 똑같이 놓여요.", ["누구에게서 가져왔는지 이름이 남아요", "유나에게도 디토했다고 알려 줘요", "사진, GIF, 영상을 디토할 수 있어요"]),
          ("친구 소식", "친구가 올린 위젯을\n하나씩 봐요", "친구가 새 위젯을 올리면 친구 탭에 떠요. 마음에 들면 그 자리에서 답해요.", ["댓글과 리액션을 바로 남겨요", "이름을 누르면 친구 플래터로 놀러 가요", "친구는 15명까지, 가까운 사람만 모여요"]),
          ("그룹 대화", "이야기하다가\n위젯도 보내요", "친한 친구끼리 방을 만들어 이야기해요. 내 플래터의 위젯도 바로 보낼 수 있어요.", ["사진, 영상, 스티커를 함께 보내요", "메시지마다 답장과 리액션을 남겨요", "대화는 30일이 지나면 지워져요"]),
          ("방명록", "놀러 간 김에\n한마디 남겨요", "친구 플래터에 들렀다면 방명록에 한마디 남겨 보세요.", ["친구끼리만 글을 남길 수 있어요", "새 글이 오면 바로 알려 드려요", "주인이 답글을 달 수 있어요"])],
    tx=dict(nari="유나의 플래터", me="내 플래터", taeyul="도윤", ago="18분 전", up="스티커 보드 위젯을 올렸어요", bom="서아", c1="고래 스티커 너무 귀엽다", gyeol="민재", c2="나도 필름 붙일래", room="주말 필름 모임", ppl="4명", brd="공유 보드 3", day="오늘", m0="필름 현상 다 됐대!", m1="그 고양이 사진도 있어?", m2="응 이거 봐", m3="너무 좋다. 이거 디토할게", ph="메시지 보내기...", t0="오후 3:41", t1="오후 3:43", t2="오후 3:44", t3="오후 3:46", gbk="방명록", g4="다음엔 나도 데려가 줘", gbn="새 글 3", gbo="지난 안부", g1="너 사진 진짜 잘 찍는다", g2="토요일에 필름 찾으러 갈래?", yeoul="채린", g3="새 스티커 뭐야, 나도 줘!\n주말에 또 놀러 올게", now="방금"),
    fq_who="도윤", fq_add="친구 신청", wx=dict(cup="아침은 크루아상"),
    st_tag="미리 보기", st_h="내 마음대로\n위젯을 만들어 보세요", st_p="만들고 싶은 걸 한 문장으로 쓰면 위젯이 돼요.\n색도 내용도 내 취향대로 바꿔요.",
    st_n="지금 준비하고 있어요.\n공개할 때는 화면이 달라질 수 있어요.", st_alt="디토 스튜디오 미리 보기. 편집 화면에서 하린이 글을 남긴 방명록 위젯의 색을 바꾸고 있어요",
    st_w=("방명록", "새 글 3", "하린", "방금", "플래터 너무 귀여워\n이번 주에 꼭 보자🥰"),
    end_h="친구와 나눠요", send="친구에게 링크 보내기", sent="링크를 복사했어요", end_p="무료예요. 만 14세부터, iOS 18 이상 iPhone에서 쓸 수 있어요.",
    privacy="개인정보 처리방침", terms="이용약관", contact="문의하기", archive="졸업전시", foot="바닥글",
    menu=["디토", "플래터", "기능", "스튜디오"],
    yuna="유나", hop="하트 색 바꾸기", inks_label="하트 색 고르기", inks=["퍼플", "핑크", "피치", "민트", "시안"],
    js=dict(menu="메뉴", close="닫기", hold="하트를 꾹 눌러 보세요", holding="계속 누르세요", early="조금만 더 길게 눌러 보세요", done="완료"),
)
EN = dict(
    lang="en", url="https://ditto.place/en/", other="/", other_lang="ko", other_name="한국어", locale="en_US",
    title="Ditto! When it clicks, Ditto", desc="Set out the things you love, and press and hold a friend’s widget to bring it home. Ditto is a place you make with close friends.",
    skip="Skip to content", home="Ditto home", cta="Get the app", store="Get it on the App Store",
    h1="When it clicks, Ditto!", tag="A social app for up to 15 close friends", sub="Love a friend’s photo? Press and hold.\nIt lands on your Platter too.",
    heart="Ditto icon. Hold for 1.5 seconds and the heart spins into a Ditto",
   
    core=[("Platter", "Your profile, filled only with what you love", "Put photos, music, and notes on one platter in any size. Friends drop by to look around."),
          ("Ditto", "Saying “me too!” and bringing it home", "Hold a photo you love and it lands on your Platter, with your friend’s name on it."),
          ("Frequency", "A signal that lights up as you get closer", "Comment and Ditto to make it clearer. Once it’s fully lit, you can send a friend request.")],
    tour_h="How close friends\nuse Ditto", tour_p="Tap a feature to see how it works.",
    tour=[("Fill a Platter", "Set out what you love,\nlike decorating a room", "Put photo, music, and text widgets on one Platter and it becomes your profile.", ["Change the size and place of any widget", "Pick a theme or your own photo as the backdrop", "Friends who visit see it just like this"]),
          ("Ditto", "Love it too?\nHold to bring it home", "If you like Yuna’s photo, hold it for 1.5 seconds. It lands on your Platter too.", ["Their name stays on it, so you know where it came from", "Yuna hears that you Dittoed it", "Works with photos, GIFs, and videos"]),
          ("Friends’ news", "See what friends add,\none widget at a time", "New widgets show up in the Friends tab, and you can answer right there.", ["Leave a comment or a reaction", "Tap a name to visit their Platter", "Up to 15 friends, so it stays close"]),
          ("Group chat", "Send a widget\nmid-conversation", "Make a room with close friends and talk. You can send widgets from your Platter too.", ["Share photos, videos, and stickers", "Reply or react to any message", "Chats are deleted after 30 days"]),
          ("Guestbook", "Leave a note\nwhile you’re there", "Dropped by a friend’s Platter? Say hello in the guestbook.", ["Only friends can write in it", "We’ll tell you when a new note arrives", "The owner can write back"])],
    tx=dict(nari="Yuna’s Platter", me="My Platter", taeyul="Doyun", ago="18 min ago", up="Added a sticker board", bom="Seoa", c1="That whale sticker is so cute", gyeol="Minjae", c2="I want the film one too", room="Weekend film club", ppl="4 people", brd="Shared 3", day="Today", m0="The film’s ready!", m1="Is the cat in there?", m2="Yep, look", m3="Love this! I’m Dittoing it", ph="Message...", t0="3:41 PM", t1="3:43 PM", t2="3:44 PM", t3="3:46 PM", gbk="Guestbook", g4="Take me along next time", gbn="3 new", gbo="Earlier", g1="Your photos are so good", g2="Let’s pick up the film on Saturday", yeoul="Chaerin", g3="New stickers? I want some!\nBack again this weekend", now="Just now"),
    fq_who="Doyun", fq_add="Add friend", wx=dict(cup="Croissant first"),
    st_tag="Preview", st_h="Make a widget\nthat’s all yours", st_p="Describe it in one sentence and it becomes a widget.\nThen change the color and words until it feels like you.",
    st_n="Still in the works. The final version may look different.", st_alt="A preview of Ditto Studio: trying colors on a guestbook widget with a note from Harin",
    st_w=("Guestbook", "3 new", "Harin", "now", "Love your Platter!\nSee you soon 🥰"),
    end_h="Share the", send="Send the link to a friend", sent="Link copied", end_p="Free, for ages 14 and up. iPhone with iOS 18 or later. The app is in Korean.",
    privacy="Privacy policy", terms="Terms", contact="Contact", archive="Graduation show", foot="Footer",
    menu=["Ditto", "Platter", "Features", "Studio"],
    yuna="Yuna", hop="Change the heart color", inks_label="Pick a heart color", inks=["Purple", "Pink", "Peach", "Mint", "Cyan"],
    js=dict(menu="Menu", close="Close", hold="Press and hold the heart", holding="Keep holding", early="Hold a little longer", done="Done"),
)

# 디토 아이콘 (원본: 앱 저장소 web/studio/js/heart.js, 앱 DittoHeartIcon.swift)
S = 40; Hh = S / (2 * math.sqrt(2)); C = 38.14; D = S / math.sqrt(2); K = 4.2 / math.sqrt(2)


# 3D 하트를 찍은 그림: 카드, 맨 아래, WebGL이 없는 기기의 첫 화면에 쓴다 (모델: heart_mesh.py, heart3d.js)
HEART = '<img class="mini" src="/assets/home/heart3d.webp?v=3" alt="" width="720" height="460">'


# 디토되면 튀어나오는 앱의 젤리 스티커 팩
# 오브제는 앱의 스티커 팩 원본(stickers50)과 앱 카메라 그림(design-assets/ditto-camera)만 쓴다. 빛과 각도가 같아 섞어도 한 벌로 보인다
# 오브제: Midjourney로 하나씩 새로 만든다. assets/home/obj/<이름>.webp 파일이 생긴 것만 페이지에 나온다 (없으면 그 자리는 비운다)
HAVE = lambda names: [k for k in names if (ROOT / f"assets/home/obj/{k}.webp").exists()]
JELLY = ["star", "note", "cherry", "cloud", "clover", "butterfly", "bolt", "peach", "bubble", "tulip", "crown", "fish", "bow", "drop", "flower", "key", "strawberry", "moon", "pin", "play"]   # 하트에서도 튀어나온다
RETRO = ["cdp", "camera", "lp", "globe", "boombox", "ticket", "copier", "clock", "film", "phone", "projector", "coffee", "sticker", "suitcase", "dvd", "guitar", "game", "claw", "invite", "headphones", "shelf", "memo", "passport", "mic", "tv", "beat", "popcorn", "study", "diary", "album", "camcorder", "digicam", "closet", "lamp", "charm", "mailbox", "filmbox", "plane", "vinyl", "nano", "capsule", "trophy", "hotelkey", "invite2", "book", "typewriter", "locker", "bookmark", "rolling", "vinyl2", "stamp", "hourglass", "ccd", "calendar", "charm2", "todo", "nano2", "viewer", "clapper", "smart", "sheet", "booth"]
# 하단 문장: 바뀌는 줄의 글자 셋이 뜻에 맞는 오브제로 튀어 올랐다가 다시 글자가 된다 (wabi.ai 맺음 방식)
# 하단 문장: 앞말은 그대로, 짝이 맞는 동사와 명사만 같이 바뀐다 (듣는 노래 → 찍은 사진). 낱말 수는 언어 안에서 모두 같게
ENDS = [("요즘 듣는 노래를", "songs you play", ("cdp", "note", "boombox", "headphones", "vinyl2", "mic", "lp", "guitar", "beat", "nano", "nano2", "vinyl")), ("요즘 찍은 사진을", "photos you take", ("camera", "film", "album", "filmbox", "booth", "digicam", "viewer", "ccd")),
        ("요즘 가는 곳을", "places you go", ("pin", "suitcase", "ticket", "globe", "plane", "hotelkey", "passport")), ("요즘 모은 스티커를", "stickers you save", ("sheet", "cherry", "sticker", "star", "bow")),
        ("요즘 보는 영상을", "videos you watch", ("play", "tv", "popcorn", "clapper", "projector", "camcorder", "dvd"))]   # 문장마다 뜻이 맞는 것만. 문장끼리 겹치지 않는다
PALS = ["boombox", "capsule", "tv", "phone", "typewriter"]   # 기능 탭마다 장면 모서리에서 톡톡 움직이는 것
MENU = "/assets/home/menu/%s.webp?v=11"
# 하트 속 액체 색 5종: 앱의 브랜드 색 계열 (DittoFluidFill.swift DittoBrandFamily.fluid, 퍼플과 겹치는 딥 퍼플은 뺌). [가운데, 왼쪽, 오른쪽, 바탕]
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


# 링크를 공유할 때 뜨는 그림과 글. 예전 첫 화면과 같은 값이에요
OG_IMG = "https://ditto.place/assets/og/home-front.jpg"
OG = {
    'ko': ('Ditto! IYKYK Place',
           '내 공간을 꾸미고 친구들과 공유하세요. 친구의 위젯을 꾹 눌러 가져오며 함께 나누는 iOS 앱, 우리만의 공간 Ditto!',
           '푸른 배경에 떠 있는 인물과 플래터 위젯, 흰색 디토 로고'),
    'en': ('Ditto! IYKYK Place',
           'Decorate a space of your own and share it with friends. Ditto! is an iOS app where you long-press a friend’s widget to keep it, a space that’s just for us.',
           'A person and Platter widgets floating on a blue background, with the white Ditto logo'),
}


def page(t):
    e = html.escape
    pill = lambda ct, small=False: f'<a class="pill{" s" if small else ""}" href="{e(STORE % ct)}">{"" if small else APPLE}{e(t["cta"] if small else t["store"])}</a>'
    # 플래터 = 앱의 실제 플래터를 테마 바탕째로
    IC = lambda d: f'<svg {LINE % 1.8}><path d="{d}"/></svg>'
    YOU = lambda k, n, m, q: f'<p class="you">{A(k)}<span><small>{n}</small><span class="bb">{m}</span></span><time>{q}</time></p>'
    im = lambda c, s: f'<img class="{c}" src="{s}" alt="" loading="lazy">'
    pics = [f'<div class="pic"><span class="ph">{im("", v("/assets/home/tour/room-nari.webp"))}</span></div>',
            f'<div class="pic w3"><button type="button" class="hop" aria-label="{e(t["hop"])}"><i></i>{HEART}<canvas aria-hidden="true"></canvas></button></div>', f'<div class="pic w2"><div class="live" aria-hidden="true"><img src="{v("/assets/home/av/taeyul.webp")}" alt="" width="48" height="48" loading="lazy"><b>{e(t["fq_who"])}</b><canvas class="freq" data-p=".1167"></canvas><i>{e(t["fq_add"])}</i></div></div>']
    core = "".join(f'<li>{p}<h3>{e(k)}</h3><p class="def">{e(a)}</p><p>{e(b)}</p></li>' for p, (k, a, b) in zip(pics, t["core"]))
    # 위젯 = 사람마다 상황이 있는 플래터 한 조각 (예시 인물). 글자는 화면 글자라 영어판도 번역된다
    w = {k: e(a).replace("\n", "<br>") for k, a in t["wx"].items()}
    P = lambda k: v(f"/assets/home/ph/{k}.webp")
    HT = lambda c: f'<img class="hh1" src="{v(f"/assets/home/heart-{c}.webp")}" alt="" loading="lazy">'
    # 첫 화면에서 마우스를 따라 나타나는 것들: 실제 위젯과 스티커를 번갈아
    J1 = lambda k: f'<img class="ts" src="{v(f"/assets/home/obj/{k}.webp")}" alt="">'
    T1 = lambda k: f'<img class="tp1" src="{P("h-" + k)}" alt="">'
    RT = lambda k: f'<span class="ob" data-b><img src="{v(f"/assets/home/obj/{k}.webp")}" alt=""><img src="{v(f"/assets/home/obj/{k}.webp")}" alt=""></span>'
    a, b = HAVE(JELLY), HAVE(RETRO)
    trail = "".join(map(J1, a)) + "".join(map(RT, b))   # 섞는 순서는 home.js가 정한다
    x = {k: e(a) for k, a in t["tx"].items()}
    A = lambda k: im("av", v(f"/assets/home/av/{k}.webp"))
    TI = lambda k: v(f"/assets/home/tour/{k}.webp")
    scenes = ["".join(f'<span class="ph room r{n+1}">{im("", TI("room-" + k))}</span>' for n, k in enumerate(("sora", "nari", "jaemin"))),
              f'<div class="two"><figure><figcaption>{x["nari"]}</figcaption><div class="a dw">{im("", P("r-croissant"))}<b>🥐 {w["cup"]}</b>{HT("purple")}</div><span class="ring"></span>{HEART.replace("mini", "hh")}</figure><figure><figcaption>{x["me"]}</figcaption><span class="slot"></span><div class="b dw">{im("", P("r-croissant"))}<span class="fr">{A("nari")}{e(t["yuna"])}</span>{HT("purple")}</div></figure></div>',
              f'<div class="feed"><div class="who">{A("taeyul")}<p><b>{x["taeyul"]}</b><span>{x["ago"]}</span></p></div><p class="up">{x["up"]}</p><div class="wall">{im("full", v("/assets/home/wid/bg-washed-denim.webp"))}{im("wg", TI("board"))}<span class="rc">💜 3</span></div><p class="cm c1">{A("bom")}<b>{x["bom"]}</b>{x["c1"]}</p><p class="cm c2">{A("gyeol")}<b>{x["gyeol"]}</b>{x["c2"]}</p></div>',
              f'<div class="chat"><div class="ch-t">{IC("M15 5l-7 7 7 7")}<span class="ch-r">🎞️</span><span><b>{x["room"]}</b><small>{x["ppl"]}</small></span><em>{x["brd"]}</em></div>'
              f'<div class="ch-m"><p class="day"><span>{x["day"]}</span></p>{YOU("bom", x["bom"], x["m0"], x["t0"])}{YOU("gyeol", x["gyeol"], x["m1"], x["t1"])}'
              f'<div class="gr m2"><p class="mine"><span class="bb">{x["m2"]}</span></p></div><div class="gr m3"><p class="mine"><time>{x["t2"]}</time><span class="ch-w">{im("wg", TI("train"))}<span class="ch-e">❤️ 2</span></span></p></div>'
              f'<div class="gr m4">{YOU("bom", x["bom"], x["m3"], x["t3"])}</div></div>'
              f'<div class="ch-c"><span class="cam">{IC("M4 8h3l1.500-2.500h7L17 8h3v11H4zM12 10.500a3 3 0 100 6 3 3 0 000-6z")}</span><span class="pl">{x["ph"]}</span>{IC("M12 3.500a8.500 8.500 0 100 17 8.500 8.500 0 000-17zM8.500 14c1.800 2.400 5.200 2.400 7 0M9 9.800v.2M15 9.800v.2")}{IC("M4 5h16v14H4zM4 16l5-5 4 4 2.500-2.500L20 17")}{IC("M4.500 4.500h6v6h-6zM13.500 4.500h6v6h-6zM4.500 13.500h6v6h-6zM13.500 13.500h6v6h-6z")}</div></div>',
              # 방명록 v3 6x6 (Figma 463:293): 지난 안부가 먼저 있고, 새 글이 맨 위에 도착하면서 아래로 밀린다
              f'<div class="sg gw"><p class="sg-h"><b>{x["gbk"]}</b><i>{x["gbn"]}</i></p><div class="gn"><div><p class="sg-p">{A("yeoul")}<span><b>{x["yeoul"]}</b>{x["now"]}</span></p><p class="sg-b">{x["g3"]}</p></div></div><p class="sg-l">{x["gbo"]}</p>' + "".join(f'<p class="sg-r {c}">{A(k)}<span><b>{x[k]}</b>{x[g]}</span></p>' for k, g, c in (("taeyul", "g2", "o1"), ("bom", "g1", "o2"), ("gyeol", "g4", "o3"))) + '</div>']
    EN_ = "-en" if t["lang"] == "en" else ""
    # 마지막 로고 글자 위에 앉는 젤리들: 이름, 가로, 바닥 높이, 크기, 기울기
    tabs = "".join(f'<button type="button" role="tab" id="tb{n}" aria-controls="tp{n}" aria-selected="{str(n == 0).lower()}" tabindex="{0 if n == 0 else -1}">{e(q[0])}</button>' for n, q in enumerate(t["tour"]))
    PAL = lambda k: "".join(f'<img src="{v(f"/assets/home/obj/{k}.webp")}" alt="" width="480" height="480" loading="lazy">' for q in "ab")
    PL = lambda n: f'<span class="pal p{n+1}" aria-hidden="true"><span class="ob">{PAL(PALS[n])}</span></span>' if HAVE([PALS[n]]) else ""
    tour = "".join(f'<div class="tp{" on" if n == 0 else ""}" role="tabpanel" id="tp{n}" aria-labelledby="tb{n}"><div class="say-t"><h3>{e(h)}</h3><p>{e(d)}</p><ul role="list">{"".join(f"<li>{e(q)}</li>" for q in li)}</ul></div><div class="tv t{n+1}" aria-hidden="true">{scenes[n]}</div>{PL(n)}</div>' for n, (_, h, d, li) in enumerate(t["tour"]))
    # 메뉴 = 지금 페이지의 순서 그대로 (그림: assets/home/menu, 실제 화면과 위젯)
    spots = [("#main", "ditto"), ("#platter", "platter"), ("#screens", "screens"), ("#studio", "studio")]
    eng = ["Ditto!", "Platter", "Features", "Studio"] if t["lang"] == "ko" else [""] * 4
    menu = "".join(f'<li><a href="{href}" data-img="{MENU % img}"' + (f' data-e="{en}"' if en else "") + f'>{e(n)}</a></li>' for n, (href, img), en in zip(t["menu"], spots, eng))
    inks = "".join(f'<button type="button" data-ink="{",".join(c)}" data-glow="{GLOW[k]}" aria-label="{e(n)}" aria-pressed="{str(k == 0).lower()}"><img alt="" width="110" height="71"></button>' for k, (c, n) in enumerate(zip(INKS, t["inks"])))
    AVI = lambda k: f'<img src="{v(f"/assets/home/av/{k}.webp")}" alt="" loading="lazy">'
    ko = t["lang"] == "ko"
    ends = e(json.dumps([[a if ko else b, [v(f"/assets/home/obj/{k}.webp") for k in HAVE(o)]] for a, b, o in ENDS], ensure_ascii=False))
    xl = f'<span class="ln x" aria-hidden="true">{e(ENDS[0][0 if ko else 1])}</span>'; fx = f'<span class="ln" aria-hidden="true">{e(t["end_h"])}</span>'
    end = xl + fx if ko else fx + xl
    end_l = e(f'{", ".join(a for a, *_ in ENDS)} {t["end_h"]}' if ko else f'{t["end_h"]} {", ".join(b for _, b, _ in ENDS)}')
    row = dock(t["lang"]); links = re.search(r'>(<a .*</a>)<', row)[1]   # 아래에 늘 있는 줄. 휴대폰에서는 메뉴와 바닥글에 넣는다
    ld = json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "ditto!", "operatingSystem": "iOS 18.0", "applicationCategory": "SocialNetworkingApplication",
                     "url": t["url"], "image": OG_IMG, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)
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
<meta property="og:url" content="{t["url"]}"><meta property="og:title" content="{e(OG[t["lang"]][0])}"><meta property="og:description" content="{e(OG[t["lang"]][1])}">
<meta property="og:image" content="{OG_IMG}"><meta property="og:image:alt" content="{e(OG[t["lang"]][2])}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(OG[t["lang"]][0])}"><meta name="twitter:description" content="{e(OG[t["lang"]][1])}">
<meta name="twitter:image" content="{OG_IMG}"><meta name="twitter:image:alt" content="{e(OG[t["lang"]][2])}">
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
    <div class="x-isl-pic" aria-hidden="true"><picture><source media="(max-width: 480px)" srcset="/assets/home/menu/ditto-narrow.webp?v=11"><img src="/assets/home/menu/ditto.webp?v=11" alt="" width="480" height="680"></picture></div></nav>
</div></header>
<main id="main">
<section class="hero">
  <div class="trail" aria-hidden="true"></div>
  <div class="mark" role="img" aria-label="Ditto!"></div>
  <div class="heart" role="button" tabindex="0" aria-label="{e(t["heart"])}">
    <canvas aria-hidden="true"></canvas>{HEART}
    <div class="hint sr" aria-live="polite"><span>{e(t["js"]["hold"])}</span></div>
  </div>
  <div class="inks" role="group" aria-label="{e(t["inks_label"])}" hidden>{inks}</div>
  <div class="hero-t">{pill("home_hero")}<p>{e(t["tag"])}</p></div>
  <template id="tr">{trail}</template>
  <div class="bits" aria-hidden="true"></div>
  <template id="bit">{"".join(f'<img class="bit" src="{v(f"/assets/home/obj/{k}.webp")}" alt="" width="300" height="300">' for k in HAVE(JELLY))}</template>
</section>
<section class="intro" id="platter"><h1>{e(t["h1"])}</h1><p>{e(t["sub"])}</p><ul class="grid" role="list">{core}</ul></section>
<section class="sec tour" id="screens"><h2>{e(t["tour_h"])}</h2><p class="lead">{e(t["tour_p"])}</p>
  <div class="tb" role="tablist" aria-label="{e(t["menu"][2])}">{tabs}</div><div class="tps">{tour}</div></section>
<section class="sec stu" id="studio"><p class="tag"><b>Ditto Studio</b>{e(t["st_tag"])}</p><h2>{e(t["st_h"])}</h2><p class="lead">{e(t["st_p"])}</p>
  <div class="st-c" role="img" aria-label="{e(t["st_alt"])}"><div class="st-f"><picture><source media="(max-width:760px)" srcset="{v("/assets/home/studio/screen-narrow%s.webp" % EN_)}"><img class="st-bg" src="{v("/assets/home/studio/screen%s.webp" % EN_)}" alt="" width="1700" height="1062" loading="lazy"></picture><div class="sg st-w"><p class="sg-h"><b>{e(t["st_w"][0])}</b><i>{e(t["st_w"][1])}</i></p><p class="sg-p"><img src="{v("/assets/home/av/haeun.webp")}" alt="" loading="lazy"><span><b>{e(t["st_w"][2])}</b>{e(t["st_w"][3])}</span></p><p class="sg-b">{e(t["st_w"][4])}</p></div></div></div><p class="note">{e(t["st_n"])}</p></section>
<section class="end"><div class="end-c">
  <h2 data-set="{ends}" aria-label="{end_l}">{end}</h2><div class="act">{pill("home_footer")}<button type="button" class="send" data-url="{t["url"]}" data-sent="{e(t["sent"])}"><span aria-live="polite">{e(t["send"])}</span></button></div><p class="end-n">{e(t["end_p"])}</p>
</div></section>
</main>
<footer class="foot" aria-label="{e(t["foot"])}">
  <p class="foot-m">{links}</p>
  <small>© 2026 Halo Studio</small>
  <p class="foot-s"><a href="/archive/{"en/" if t["lang"] == "en" else ""}">{e(t["archive"])}</a><a href="{t["other"]}" lang="{t["other_lang"]}" hreflang="{t["other_lang"]}">{t["other_name"]}</a></p>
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
