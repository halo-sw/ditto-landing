#!/usr/bin/env python3
"""ditto.place 첫 화면 만들기: / (한국어)와 /en/ (영어)을 한 틀에서 찍어 낸다.

  python3 scripts/build_home.py

문구는 아래 KO, EN 두 묶음만 고치면 된다. 모양은 assets/home/home.css, 동작은 assets/home/home.js.
글꼴(assets/home/pretendard-home.woff2)은 두 쪽에 나오는 글자만 담아 매번 새로 만든다.
졸업전시용 예전 랜딩은 /archive/ 에 따로 있고 scripts/build_en.py 가 영문판을 만든다.
"""
import hashlib, html, json, math, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TTF = Path(os.environ.get("PRETENDARD_TTF", Path.home() / "Library/Fonts/PretendardVariable.ttf"))
STORE = "https://apps.apple.com/kr/app/id6824991758?ct=%s&mt=8"

KO = dict(
    lang="ko", url="https://ditto.place/", other="/en/", other_lang="en", other_name="English", locale="ko_KR",
    title="Ditto! 통하면 디토해", desc="좋아하는 것을 놓고, 친구의 위젯을 꾹 눌러 가져와요. 친한 친구와 만드는 우리만의 공간, 디토.",
    skip="본문으로 바로 가기", home="디토 홈", cta="앱 받기", store="App Store에서 받기", android="안드로이드 출시 알림 받기",
    h1="통하면 디토해!", sub="친한 친구끼리 쓰는 소셜 앱이에요. 음악, 사진, 글로 내 공간을 꾸미고\n친구 사진이 마음에 들면 꾹 눌러 가져와요.",
    heart="디토 아이콘. 1.5초 동안 누르면 하트가 돌면서 디토돼요",
    core_h="이 세 가지만 알면 돼요", core_p="보여 주기 위한 피드 대신,\n친한 친구와 오래 머무는 공간을 만들어요.",
    core=[("플래터", "좋아하는 것만 골라 담은 내 프로필", "똑같은 칸에 사진을 줄 세우는 대신, 사진, 음악, 글을 원하는 크기로 골라 한 판에 담아요. 친구는 여기 놀러 와서 요즘 내가 뭘 좋아하는지 알게 돼요."),
          ("디토", "“나도 좋아!” 하고 가져오는 일", "친구 플래터에서 마음에 드는 사진을 꾹 누르면 내 플래터에도 놓여요. 하트만 누르고 지나치는 대신, 취향이 통한 흔적이 서로에게 남아요."),
          ("주파수", "친구의 친구와 가까워진 만큼 켜지는 신호", "댓글을 달고, 이야기하고, 디토할수록 또렷해져요. 다 켜지면 그때 친구 신청이 열려요.")],
    wid_h="위젯 하나로 가볍게 시작", wid_p="길게 쓰지 않아도 괜찮아요.\n오늘 마음에 든 것 하나면 충분해요.",
    wid=[("사진", "오늘 찍은 사진 한 장을 그대로 걸어요."), ("플레이리스트", "요즘 듣는 노래를 묶어 친구에게 들려줘요."), ("포스트", "하고 싶은 말이 길어지면 글로 남겨요."),
         ("디데이", "기다리는 날까지 며칠 남았는지 함께 세요."), ("방명록", "놀러 온 친구가 한마디를 남기고 가요."), ("스티커", "좋아하는 스티커로 빈자리를 채워요.")],
    wid_n="영상, GIF, 할 일, 기분 위젯도 있어요.",
    scn_label="앱 화면", prev="이전 화면", next="다음 화면", nth="%d번째 화면: %s",
    scn=[("platter", "좋아하는 것만 모은\n나만의 공간", "노래, 사진, 짧은 글을 모아 두면\n그대로 내 프로필이 돼요.", "사진과 음악 위젯이 놓인 플래터 화면"),
         ("ditto", "마음에 들면\n내 플래터에도 쏙", "친구가 열어 둔 위젯을 꾹 눌러 가져와요.\n원래 주인에게도 소식이 가요.", "강아지 사진 위젯을 디토하는 화면"),
         ("feed", "친한 친구 소식만\n한곳에", "친구가 새로 올린 위젯을 보고\n댓글로 이야기를 이어 가요.", "친구가 올린 위젯이 모인 친구 화면"),
         ("chat", "사진도 위젯도\n바로 보내는 대화방", "친한 친구들과 모여 이야기해요.\n마음에 드는 건 대화에서 바로 디토해요.", "친구들과 음악 위젯을 나누는 그룹 대화 화면"),
         ("frequency", "자주 오가다 보면\n새로운 친구로", "교류가 쌓이면 주파수가 또렷해지고\n친구 신청이 열려요.", "주변 친구와의 주파수를 보여 주는 화면")],
    fq_h="팔로우 한 번으로는\n친해질 수 없으니까", fq_p="태율은 친구의 친구예요. 아래 버튼을 눌러 태율과 가까워져 보세요.",
    fq_b=[("댓글 달기", "1.5"), ("같이 이야기하기", "2"), ("디토하기", "3")], fq_send="친구 신청 보내기", fq_n="실제로는 여러 날에 걸쳐 천천히 켜져요. 점수는 보여 주지 않아요.",
    faq_h="자주 묻는 질문",
    faq=[("디토는 무료인가요?", "네, 앱은 App Store에서 무료로 받을 수 있어요."),
         ("초대장이 있어야 하나요?", "아니요. 이제 초대장 없이 바로 시작할 수 있어요. 친구에게 받은 초대장이 있다면 그 링크로 들어와 주세요."),
         ("누가 내 플래터를 볼 수 있나요?", "디토에 로그인한 사람이면 볼 수 있어요. 불편한 사람은 신고하거나 차단할 수 있고, 차단하면 서로의 플래터가 보이지 않아요."),
         ("그룹 대화는 얼마나 보관되나요?", "메시지, 사진, 영상은 보낸 날부터 30일 동안만 보관하고 지워요."),
         ("어떤 기기에서 쓸 수 있나요?", "iOS 18 이상인 iPhone에서 쓸 수 있어요."),
         ("안드로이드 앱도 나오나요?", "준비하고 있어요. 이메일을 남겨 주시면 나올 때 가장 먼저 알려 드릴게요."),
         ("몇 살부터 쓸 수 있나요?", "만 14세 이상이면 가입할 수 있어요."),
         ("친구가 내 위젯을 디토하면 어떻게 되나요?", "내 위젯은 그대로 있고, 출처가 담긴 사본이 친구 플래터에 놓여요. 누가 가져갔는지 알려 드려요. 위젯마다 디토를 막아 둘 수도 있어요."),
         ("탈퇴는 어떻게 하나요?", "앱의 설정에서 회원 탈퇴를 누르면 돼요.")],
    end_h="생각나는 친구가 있다면\n오늘 디토해요", say="통하면 디토해!\n친한 친구와 만드는 우리만의 공간",
    privacy="개인정보 처리방침", terms="이용약관", contact="문의하기", archive="졸업전시 아카이브", foot="바닥글",
    and_h="안드로이드는 준비하고 있어요", and_p="이메일을 남겨 주시면 앱이 나올 때 가장 먼저 알려 드릴게요.", email="이메일 주소",
    agree="안드로이드 출시 알림을 받기 위해 이메일을 모으는 데 동의해요. 알림을 보낸 뒤 바로 지워요.", close="닫기",
    menu=["디토", "플래터", "주파수", "위젯", "앱 화면", "질문"],
    inks_label="하트 색 고르기", inks=["스플럽 퍼플", "딥 퍼플", "플래터 핑크", "마젠타", "로즈", "코랄", "레몬", "민트", "아쿠아", "스카이", "페리윙클"],
    js=dict(stage=["고요함", "선명함", "곧 열림", "열림"], line=["아직은 서로 조용해요", "조금씩 서로가 보여요", "조금만 더 가까워지면 돼요", "이제 친구 신청을 보낼 수 있어요"], day="%d일째", act=["태율의 사진에 댓글을 달았어요", "그룹 대화에서 같이 이야기했어요", "태율의 사진을 디토했어요"], friend="이제 태율과 친구예요!", again="처음부터 다시", menu="메뉴", close="닫기", hold="하트를 꾹 눌러 보세요", holding="계속 누르세요", early="조금만 더 길게 눌러 보세요", done="디토됐어요!", sending="보내는 중", join="출시 알림 받기",
            joined="신청이 완료됐어요", already="이미 신청해 주셨어요", joinedSub="안드로이드 앱이 나오면 아래 주소로 알려 드릴게요. 메일을 보낸 뒤에는 바로 지워요.", ok="확인",
            badMail="이메일 주소를 다시 확인해 주세요.", fail="지금은 보내지 못했어요. 잠시 뒤에 다시 눌러 주세요.", andShort="출시 알림", andLong="안드로이드 출시 알림 받기"),
)
EN = dict(
    lang="en", url="https://ditto.place/en/", other="/", other_lang="ko", other_name="한국어", locale="en_US",
    title="Ditto! When it clicks, Ditto", desc="Set out the things you love, and press and hold a friend’s widget to bring it home. Ditto is a place you make with close friends.",
    skip="Skip to content", home="Ditto home", cta="Get the app", store="Get it on the App Store", android="Tell me when Android is ready",
    h1="When it clicks, Ditto!", sub="A social app for close friends.\nFill your space, and keep the photos you love.",
    heart="Ditto icon. Hold for 1.5 seconds and the heart spins into a Ditto",
    core_h="Just three things to know", core_p="Not a feed for showing off. A place to stay a while with the people you know best.",
    core=[("Platter", "Your profile, filled only with what you love", "Instead of lining up photos in identical squares, pick photos, music, and notes in any size and serve them on one platter. Friends drop by to see what you’re into."),
          ("Ditto", "Saying “me too!” and bringing it home", "Press and hold a photo you love on a friend’s Platter and it lands on yours. More than a passing like, it leaves a mark for both of you."),
          ("Frequency", "A signal that lights up as you get closer", "Comment, chat, and Ditto with a friend of a friend and it gets clearer. Once it’s fully lit, a friend request opens.")],
    wid_h="Start with one widget", wid_p="No need to write much. One thing you liked today is enough.",
    wid=[("Photo", "Hang up a photo you took today, just as it is."), ("Playlist", "Gather the songs you’re into and share them."), ("Post", "When you have more to say, write it down."),
         ("D-Day", "Count down together to a day you’re waiting for."), ("Guestbook", "Friends who drop by can leave a note."), ("Stickers", "Fill the empty spots with stickers you love.")],
    wid_n="There are video, GIF, to-do, and mood widgets too.",
    scn_label="App screens", prev="Previous screen", next="Next screen", nth="Screen %d: %s",
    scn=[("platter", "All your favorites,\nin one place", "Songs, photos, and short notes\ncome together as your profile.", "A Platter with photo and music widgets"),
         ("ditto", "Love it?\nKeep it on your Platter", "Press and hold a widget your friend left open.\nThey’ll hear about it too.", "Dittoing a widget with a photo of a puppy"),
         ("feed", "Only news from\nclose friends", "See the widgets friends just added\nand keep talking in the comments.", "The Friends tab with friends’ new widgets"),
         ("chat", "Send photos and widgets\nright in the chat", "Get together with close friends,\nand Ditto what you like as you talk.", "A group chat sharing a music widget"),
         ("frequency", "Cross paths often,\nbecome new friends", "The more you share, the clearer the Frequency,\nuntil a friend request opens.", "Frequencies with people nearby")],
    fq_h="One follow doesn’t\nmake a friend", fq_p="Taeyul is a friend of a friend. Tap below to get closer.",
    fq_b=[("Comment", "1.5"), ("Chat together", "2"), ("Ditto", "3")], fq_send="Send a friend request", fq_n="In the app this builds slowly over many days. We never show a score.",
    faq_h="Questions and answers",
    faq=[("Is Ditto free?", "Yes. The app is free to download on the App Store."),
         ("Do I need an invite?", "No. You can start right away without one. If a friend sent you an invite, open the app through that link."),
         ("Who can see my Platter?", "Anyone signed in to Ditto can. You can report or block people, and once you block someone, neither of you can see the other’s Platter."),
         ("How long are group chats kept?", "Messages, photos, and videos are kept for 30 days from when they were sent, then deleted."),
         ("Which devices does it work on?", "iPhones with iOS 18 or later. The app is in Korean for now."),
         ("Is there an Android app?", "We’re working on it. Leave your email and you’ll be the first to know."),
         ("How old do I have to be?", "You can sign up if you’re 14 or older."),
         ("What happens when a friend Dittos my widget?", "Yours stays where it is, and a copy that credits you lands on their Platter. We’ll tell you who took it. You can also turn off Ditto for any widget."),
         ("How do I delete my account?", "Open Settings in the app and choose to delete your account.")],
    end_h="Thinking of a friend?\nDitto them today", say="When it clicks, Ditto!\nA place you make with close friends",
    privacy="Privacy policy", terms="Terms", contact="Contact", archive="Graduation show archive", foot="Footer",
    and_h="Android is on its way", and_p="Leave your email and you’ll be the first to know when it’s out.", email="Email address",
    agree="I agree to Ditto collecting my email to tell me about the Android launch. It’s deleted right after.", close="Close",
    menu=["Ditto", "Platter", "Frequency", "Widgets", "Screens", "FAQ"],
    inks_label="Pick a heart color", inks=["Splup Purple", "Deep Purple", "Platter Pink", "Magenta", "Rose", "Coral", "Lemon", "Mint", "Aqua", "Sky", "Periwinkle"],
    js=dict(stage=["Quiet", "Clear", "Almost open", "Open"], line=["It’s quiet between you for now", "You’re starting to notice each other", "Just a little closer", "You can send a friend request now"], day="Day %d", act=["You commented on Taeyul’s photo", "You talked in a group chat", "You Dittoed Taeyul’s photo"], friend="You and Taeyul are friends!", again="Start over", menu="Menu", close="Close", hold="Press and hold the heart", holding="Keep holding", early="Hold a little longer", done="Dittoed!", sending="Sending", join="Notify me",
            joined="You’re on the list", already="You’re already on the list", joinedSub="We’ll write to the address below when the Android app is out, then delete it.", ok="OK",
            badMail="Please check your email address.", fail="We couldn’t send that. Please try again in a moment.", andShort="Notify me", andLong="Tell me when Android is ready"),
)

# 디토 아이콘 (원본: 앱 저장소 web/studio/js/heart.js, 앱 DittoHeartIcon.swift)
S = 40; Hh = S / (2 * math.sqrt(2)); C = 38.14; D = S / math.sqrt(2); K = 4.2 / math.sqrt(2)


# 3D 하트를 찍은 그림: 카드, 맨 아래, WebGL이 없는 기기의 첫 화면에 쓴다 (모델: heart_mesh.py, heart3d.js)
HEART = '<img class="mini" src="/assets/home/heart3d.webp?v=3" alt="" width="720" height="460">'


# 디토되면 튀어나오는 앱의 젤리 스티커 팩
JELLY = ['bubble-duck', 'cola-dino', 'ice-dolphin', 'jelly-egg', 'butterfly-bonbon', 'jelly-cactus', 'citrus-bolt', 'jelly-saturn', 'grape-knot', 'ice-cursor']
MENU = "/assets/home/menu/%s.webp?v=1"
# 하트 속 액체 색: 앱 Studio의 브랜드 색 11가지와 짝 (web/studio/js/heart.js TRIO). [가운데, 왼쪽, 오른쪽, 바탕]
INKS = [("#AA4AF4", "#6655D2", "#FA97E2", "#EBD5FC"), ("#6655D2", "#6A99F6", "#AA4AF4", "#DDDAF5"), ("#FA97E2", "#AA4AF4", "#FF8FB0", "#FEE8F9"), ("#FF2CBF", "#AA4AF4", "#FA97E2", "#FFD0F1"),
        ("#FF5488", "#FF2CBF", "#FF925D", "#FFD9E5"), ("#FF925D", "#FF5488", "#FFC46B", "#FFE7DB"), ("#F9F871", "#FFB25C", "#FFB8D9", "#FEFDE0"), ("#07E7B4", "#48B5F4", "#27E5F2", "#C8FAEE"),
        ("#27E5F2", "#48B5F4", "#07E7B4", "#CFF9FC"), ("#48B5F4", "#6A99F6", "#27E5F2", "#D7EFFD"), ("#6A99F6", "#6655D2", "#48B5F4", "#DEE8FD")]


def freq():
    """주파수: 앱과 같은 점 매트릭스 (가운데 줄을 기준으로 위아래 대칭)"""
    h = [1, 1, 2, 1, 3, 2, 5, 3, 6, 4, 7, 4, 6, 3, 5, 2, 3, 1, 2, 1, 1]; o = ""
    for x, n in enumerate(h):
        t = x / (len(h) - 1); a, b = (0x66, 0x55, 0xD2), (0xAA, 0x4A, 0xF4)
        col = "#%02X%02X%02X" % tuple(round(p + (q - p) * t) for p, q in zip(a, b))
        for y in range(-n + 1, n):
            o += f'<circle cx="{6+x*10}" cy="{70+y*10}" r="3.4" fill="{col}" opacity="{1-abs(y)/(n+2):.2f}"/>'
    return f'<svg class="freq" viewBox="0 0 212 140" aria-hidden="true">{o}</svg>'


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
    W = "/assets/cast/widgets/"
    pics = [f'<div class="pic w1"><div class="duo"><img src="{W}image.webp" alt="" width="350" height="350" loading="lazy"><img src="{W}playlist.webp" alt="" width="350" height="350" loading="lazy"></div></div>',
            f'<div class="pic w3">{HEART}</div>', f'<div class="pic w2">{freq()}</div>']
    core = "".join(f'<li>{p}<h3>{e(k)}</h3><p class="def">{e(a)}</p><p>{e(b)}</p></li>' for p, (k, a, b) in zip(pics, t["core"]))
    names = ["image", "playlist", "block", "dday", "guestbook", "sticker"]
    wid = "".join(f'<li><div class="pic w{n+1}"><img class="wd" src="{W}{k}.webp" alt="" width="350" height="350" loading="lazy"></div><h3>{e(a)}</h3><p>{e(b)}</p></li>' for n, (k, (a, b)) in enumerate(zip(names, t["wid"])))
    on = lambda n: ' class="on"' if n == 0 else ""
    says = "".join(f'<div{on(n)}><h2>{e(a)}</h2><p class="lead">{e(b)}</p></div>' for n, (_, a, b, _x) in enumerate(t["scn"]))
    dots = "".join(f'<button type="button" aria-label="{e(t["nth"] % (n+1, s[3]))}" aria-current="{str(n==0).lower()}"></button>' for n, s in enumerate(t["scn"]))
    phs = "".join(f'<img{on(n)} src="{v("/assets/home/screen-"+k+".webp")}" alt="{e(alt)}" width="900" height="1954" loading="lazy" decoding="sync">' for n, (k, _a, _b, alt) in enumerate(t["scn"]))
    fqb = "".join(f'<button type="button" data-p="{x}">{e(a)}</button>' for a, x in t["fq_b"])
    faq = "".join(f'<details{" open" if n == 0 else ""}><summary>{e(q)}{CHEV}</summary><p>{e(a)}</p></details>' for n, (q, a) in enumerate(t["faq"]))
    # 메뉴 = 지금 페이지의 순서 그대로 (그림: assets/home/menu, 실제 화면과 위젯)
    spots = [("#main", "ditto"), ("#platter", "platter"), ("#frequency", "frequency"), ("#widgets", "widgets"), ("#screens", "screens"), ("#faq", "faq")]
    eng = ["Ditto!", "Platter", "Frequency", "Widgets", "Screens", "FAQ"] if t["lang"] == "ko" else [""] * 6
    menu = "".join(f'<li><a href="{href}" data-img="{MENU % img}"' + (f' data-e="{en}"' if en else "") + f'>{e(n)}</a></li>' for n, (href, img), en in zip(t["menu"], spots, eng))
    inks = "".join(f'<button type="button" data-ink="{",".join(c)}" aria-label="{e(n)}" aria-pressed="{str(k == 0).lower()}" style="--a:{c[0]};--b:{c[1]};--c:{c[2]};--g:{c[3]}"></button>' for k, (c, n) in enumerate(zip(INKS, t["inks"])))
    ld = json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "ditto!", "operatingSystem": "iOS 18.0", "applicationCategory": "SocialNetworkingApplication",
                     "url": t["url"], "image": "https://ditto.place/assets/og/home-front.jpg", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="{t["lang"]}">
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
<meta property="og:image" content="https://ditto.place/assets/og/home-front.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F4ECFD">
<link rel="icon" href="/favicon.ico?v=17ac6ecb5f" sizes="16x16 24x24 32x32 48x48 64x64"><link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-17ac6ecb5f.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=17ac6ecb5f">
<link rel="preload" href="/assets/home/pretendard-home.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{v("/assets/home/home.css")}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="sr" href="#main">{e(t["skip"])}</a>
<header class="gnb x-isl" id="gnb"><div class="x-isl-box" id="xIsl">
  <div class="x-isl-bar"><a class="logo" href="#main" aria-label="{e(t["home"])}"><img src="/assets/wordmark.svg" alt="" width="66" height="24"></a>
    <button type="button" class="x-isl-t" id="xIslT" aria-expanded="false" aria-controls="xIslP"><svg viewBox="0 0 22 22" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6"/></svg><span id="xIslL">{e(t["js"]["menu"])}</span></button>
    <a class="cta store" href="{e(STORE % "home_header")}" aria-label="{e(t["store"])}">{e(t["cta"])}</a></div>
  <nav class="x-isl-p tabs-nav" id="xIslP" aria-label="{e(t["js"]["menu"])}"><ul id="tabs">{menu}</ul>
    <div class="x-isl-pic" aria-hidden="true"><picture><source media="(max-width: 480px)" srcset="/assets/home/menu/ditto-narrow.webp?v=1"><img src="/assets/home/menu/ditto.webp?v=1" alt="" width="480" height="680"></picture></div></nav>
</div></header>
<main id="main">
<section class="hero">
  <div class="hero-t"><h1>{e(t["h1"])}</h1><p class="sub br">{e(t["sub"])}</p>
    <div class="act">{pill("home_hero")}<button type="button" class="txt" data-and>{e(t["android"])}</button></div></div>
  <div class="heart" role="button" tabindex="0" aria-label="{e(t["heart"])}">
    <canvas aria-hidden="true"></canvas>{HEART}
    <div class="hint" aria-live="polite"><span>{e(t["js"]["hold"])}</span></div>
  </div>
  <div class="inks" role="group" aria-label="{e(t["inks_label"])}" hidden>{inks}</div>
  <div class="bits" aria-hidden="true"></div>
  <template id="bit">{"".join(f'<img class="bit" src="/assets/cast/pack-stickers/01-jelly/{k}.webp" alt="" width="420" height="420">' for k in JELLY)}</template>
</section>
<section class="sec" id="platter"><h2>{e(t["core_h"])}</h2><p class="lead">{e(t["core_p"])}</p><ul class="grid" role="list">{core}</ul></section>
<section class="sec fq" id="frequency"><h2>{e(t["fq_h"])}</h2><p class="lead">{e(t["fq_p"])}</p>
  <div class="fq-c"><canvas aria-hidden="true"></canvas>
  <div class="fq-s" aria-live="polite"><img src="/assets/cast/taeyul/avatar.webp" alt="" width="48" height="48" loading="lazy"><p><b></b><span></span></p></div><p class="fq-d"></p>
  <div class="fq-b">{fqb}</div></div><p class="note">{e(t["fq_n"])}</p></section>
<section class="sec" id="widgets"><h2>{e(t["wid_h"])}</h2><p class="lead">{e(t["wid_p"])}</p><ul class="grid" role="list">{wid}</ul><p class="note">{e(t["wid_n"])}</p></section>
<section class="scn" id="screens" aria-label="{e(t["scn_label"])}"><div class="scn-in">
  <div class="scn-l"><div class="st" aria-live="polite">{says}</div>
    <div class="ctl"><button type="button" class="ar prev" aria-label="{e(t["prev"])}"><svg {LINE % 2}><path d="M15 6l-6 6 6 6"/></svg></button><div class="dots">{dots}</div><button type="button" class="ar next" aria-label="{e(t["next"])}"><svg {LINE % 2}><path d="M9 6l6 6-6 6"/></svg></button></div></div>
  <div class="ph"><div class="st">{phs}</div></div>
</div></section>
<section class="sec faq" id="faq"><h2>{e(t["faq_h"])}</h2><div class="qs">{faq}</div></section>
<section class="end">{HEART}<h2>{e(t["end_h"])}</h2><div class="act">{pill("home_footer")}<button type="button" class="txt" data-and>{e(t["android"])}</button></div></section>
</main>
<footer class="foot" aria-label="{e(t["foot"])}">
  <p class="say">{e(t["say"])}</p><img class="logo" src="/assets/wordmark.svg" alt="Ditto!" width="370" height="134" loading="lazy">
  <ul role="list"><li><a href="/privacy/">{e(t["privacy"])}</a></li><li><a href="/terms/">{e(t["terms"])}</a></li><li><a href="mailto:support@ditto.place">{e(t["contact"])}</a></li><li><a href="/archive/{"en/" if t["lang"] == "en" else ""}">{e(t["archive"])}</a></li><li><a href="{t["other"]}" lang="{t["other_lang"]}" hreflang="{t["other_lang"]}">{t["other_name"]}</a></li></ul>
  <small>© 2026 Ditto! Halo Studio (Sangwook Park). All rights reserved.</small>
</footer>
<dialog class="and" aria-labelledby="andH"><form novalidate><h2 id="andH">{e(t["and_h"])}</h2><p>{e(t["and_p"])}</p>
  <input type="email" inputmode="email" autocomplete="email" maxlength="254" placeholder="{e(t["email"])}" aria-label="{e(t["email"])}" required>
  <label class="ok"><input type="checkbox"><span>{e(t["agree"])} <a href="/privacy/" target="_blank" rel="noopener">{e(t["privacy"])}</a></span></label>
  <p class="msg" aria-live="polite"></p><div class="row"><button type="submit" class="go" disabled>{e(t["js"]["join"])}</button><button type="button" class="no">{e(t["close"])}</button></div></form></dialog>
<script type="application/json" id="t">{json.dumps(dict(t["js"], send=t["fq_send"]), ensure_ascii=False)}</script>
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
