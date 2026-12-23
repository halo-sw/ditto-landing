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
    h1="통하면 디토해!", sub="친한 친구끼리 쓰는 소셜 앱이에요.\n친구 사진이 마음에 들면 꾹 눌러 가져와요.",
    heart="디토 아이콘. 1.5초 동안 누르면 하트가 돌면서 디토돼요",
    core_h="이 세 가지만 알면 돼요", core_p="보여 주기 위한 피드 대신,\n친한 친구와 오래 머무는 공간을 만들어요.",
    core=[("플래터", "좋아하는 것만 골라 담은 내 프로필", "똑같은 칸에 사진을 줄 세우는 대신, 사진, 음악, 글을 원하는 크기로 골라 한 판에 담아요. 친구는 여기 놀러 와서 요즘 내가 뭘 좋아하는지 알게 돼요."),
          ("디토", "“나도 좋아!” 하고 가져오는 일", "친구 플래터에서 마음에 드는 사진을 꾹 누르면 내 플래터에도 놓여요. 하트만 누르고 지나치는 대신, 취향이 통한 흔적이 서로에게 남아요."),
          ("주파수", "친구의 친구와 가까워진 만큼 켜지는 신호", "댓글을 달고, 이야기하고, 디토할수록 또렷해져요. 다 켜지면 그때 친구 신청이 열려요.")],
    wid_h="플래터는\n이렇게 채워 가요", wid_p="취미, 여행, 생일까지. 여섯 사람의 플래터를 예시로 꾸며 봤어요.",
    wid=[("유나, 동네 카페 기록", "다녀온 곳과 가 볼 곳을 나란히 놓아요. 친구들이 다음 카페를 골라 줘요."), ("민재, 퇴근길 음악", "요즘 듣는 노래를 묶어 두면 친구가 바로 눌러 들어요."),
         ("지호, 새해 제주 여행", "출발까지 남은 날을 세고, 같이 가는 친구에게 전할 말도 옆에 적어 둬요."), ("예린, 스물셋 생일", "생일 사진 아래 방명록을 열어 두면 축하가 한자리에 모여요."),
         ("채린, 첫 필름 사진전", "찍은 사진과 전시 날짜를 같이 올려요. 준비하는 동안의 이야기도 남아요."), ("하린, 요즘 모으는 것", "스티커와 짧은 글로 요즘 빠져 있는 걸 보여 줘요.")],
    wx=dict(clay="그날의 케이크", cup="아침은 크루아상", todo="가 볼 카페", t1="창가 자리 카페", t2="마당 있는 카페", t3="일찍 여는 빵집", pl="퇴근길 40분", pls="12곡", memo1="3번 곡은 꼭\n이어폰으로 들어 줘", keys="자기 전 한 곡", jeju="제주 여행", jd="1월 4일 월요일", memo2="숙소는 예약했어.\n렌터카는 현우 담당!", train="지난번엔 맑음", bday="스물셋", gb="생일 방명록", g1="생일 축하해! 토요일에 봐", g2="케이크는 내가 들고 갈게", bass="필름 네 롤째", gig="첫 사진전", gd="1월 2일 토요일", post="스물네 장 골랐어", posts="한 장은 비밀이야.\n와서 봐 줘.", cafe="3층 창가 자리", book="이번 달은 소설 세 권,\n한 권은 반납 연장 중"),
    wid_n="영상, GIF, 기분, 네컷 사진 위젯도 있어요.", wid_prev="이전 플래터", wid_next="다음 플래터",
    tour_h="친한 친구와\n디토는 이렇게 써요", tour_p="궁금한 기능을 눌러 보세요.",
    tour=[("플래터 꾸미기", "내 방을 꾸미듯\n좋아하는 걸 놓아요", "사진, 음악, 글 위젯을 한 판에 올리면 그대로 내 프로필이 돼요.", ["위젯의 크기와 자리를 마음대로 바꿔요", "바탕은 테마나 내 사진으로 골라요", "친구가 놀러 오면 이 모습 그대로 보여요"]),
          ("디토하기", "나도 좋아하면\n꾹 눌러 가져와요", "유나의 사진이 마음에 들면 1.5초만 꾹 누르세요. 내 플래터에도 똑같이 놓여요.", ["누구에게서 가져왔는지 이름이 남아요", "유나에게도 디토했다고 알려 줘요", "사진, GIF, 영상을 디토할 수 있어요"]),
          ("친구 소식", "친구가 올린 위젯을\n하나씩 봐요", "친구가 새 위젯을 올리면 친구 탭에 떠요. 마음에 들면 그 자리에서 답해요.", ["댓글과 리액션을 바로 남겨요", "이름을 누르면 친구 플래터로 놀러 가요", "친구는 15명까지, 가까운 사람만 모여요"]),
          ("그룹 대화", "이야기하다가\n위젯도 보내요", "친한 친구끼리 방을 만들어 이야기해요. 내 플래터의 위젯도 바로 보낼 수 있어요.", ["사진, 영상, 스티커를 함께 보내요", "메시지마다 답장과 리액션을 남겨요", "대화는 30일이 지나면 지워져요"]),
          ("방명록", "놀러 간 김에\n한마디 남겨요", "친구 플래터에 들렀다면 방명록에 인사를 남겨 보세요. 안부를 묻기 딱 좋은 자리예요.", ["친구끼리만 글을 남길 수 있어요", "새 글이 오면 바로 알려 드려요", "주인이 답글을 달 수 있어요"])],
    tx=dict(nari="유나의 플래터", me="내 플래터", taeyul="도윤", ago="18분 전", up="스티커 보드 위젯을 올렸어요", bom="서아", c1="고래 스티커 너무 귀엽다", gyeol="민재", c2="나도 필름 붙일래", room="동네 산책 모임", m1="어제 만난 고양이 찍었어?", m2="창가에 있던 거 보낼게", m3="이거 느낌 좋다! 디토할래", gb="내 방명록", g1="사진 고르는 눈이 점점 좋아져", g2="토요일에 필름 같이 찾으러 가자", yeoul="채린", g3="새 스티커 뭐야, 나도 줘!", now="방금"),
    fq_h="팔로우 한 번으로는\n친해질 수 없으니까", fq_p="도윤은 친구의 친구예요. 아래 버튼을 눌러 도윤과 가까워져 보세요.",
    fq_b=[("댓글 달기", "1.5"), ("같이 이야기하기", "2"), ("디토하기", "3")], fq_send="친구 신청 보내기", fq_who="도윤", fq_add="친구 신청", fq_n="실제로는 여러 날에 걸쳐 천천히 켜져요. 점수는 보여 주지 않아요.",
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
    menu=["디토", "플래터", "기능", "주파수", "위젯", "질문"],
    yuna="유나", hop="하트 색 바꾸기", inks_label="하트 색 고르기", inks=["퍼플", "핑크", "피치", "민트", "시안"],
    js=dict(stage=["고요함", "선명함", "곧 열림", "열림"], line=["아직은 서로 조용해요", "조금씩 서로가 보여요", "조금만 더 가까워지면 돼요", "이제 친구 신청을 보낼 수 있어요"], day="%d일째", act=["도윤의 사진에 댓글을 달았어요", "그룹 대화에서 같이 이야기했어요", "도윤의 사진을 디토했어요"], friend="이제 도윤과 친구예요!", again="처음부터 다시", menu="메뉴", close="닫기", hold="하트를 꾹 눌러 보세요", holding="계속 누르세요", early="조금만 더 길게 눌러 보세요", done="디토됐어요!", sending="보내는 중", join="출시 알림 받기",
            joined="신청이 완료됐어요", already="이미 신청해 주셨어요", joinedSub="안드로이드 앱이 나오면 아래 주소로 알려 드릴게요. 메일을 보낸 뒤에는 바로 지워요.", ok="확인",
            badMail="이메일 주소를 다시 확인해 주세요.", fail="지금은 보내지 못했어요. 잠시 뒤에 다시 눌러 주세요.", andShort="출시 알림", andLong="안드로이드 출시 알림 받기"),
)
EN = dict(
    lang="en", url="https://ditto.place/en/", other="/", other_lang="ko", other_name="한국어", locale="en_US",
    title="Ditto! When it clicks, Ditto", desc="Set out the things you love, and press and hold a friend’s widget to bring it home. Ditto is a place you make with close friends.",
    skip="Skip to content", home="Ditto home", cta="Get the app", store="Get it on the App Store", android="Tell me when Android is ready",
    h1="When it clicks, Ditto!", sub="A social app for close friends.\nLove a friend’s photo? Hold it to bring it home.",
    heart="Ditto icon. Hold for 1.5 seconds and the heart spins into a Ditto",
    core_h="Just three things to know", core_p="Not a feed for showing off. A place to stay a while with the people you know best.",
    core=[("Platter", "Your profile, filled only with what you love", "Instead of lining up photos in identical squares, pick photos, music, and notes in any size and serve them on one platter. Friends drop by to see what you’re into."),
          ("Ditto", "Saying “me too!” and bringing it home", "Press and hold a photo you love on a friend’s Platter and it lands on yours. More than a passing like, it leaves a mark for both of you."),
          ("Frequency", "A signal that lights up as you get closer", "Comment, chat, and Ditto with a friend of a friend and it gets clearer. Once it’s fully lit, a friend request opens.")],
    wid_h="How a Platter\ncomes together", wid_p="Hobbies, trips, birthdays. Here are six sample Platters we put together.",
    wid=[("Yuna, neighborhood cafes", "Favorite spots sit next to places to try. Friends pick the next one."), ("Minjae, the ride home", "Songs on repeat stay in one place. Friends tap to listen."),
         ("Jiho, New Year in Jeju", "Count down to the trip, with a note for the friends coming along."), ("Yerin, turning twenty-three", "A guestbook under the birthday photo keeps every wish together."),
         ("Chaerin, first film show", "Photos and the opening date side by side, with notes from along the way."), ("Harin, small collections", "Stickers and short notes show the latest obsession.")],
    wx=dict(clay="Cake of the day", cup="Croissant first", todo="Cafes to try", t1="Window seat", t2="Garden cafe", t3="Early bakery", pl="The ride home", pls="12 songs", memo1="Headphones on\nfor track 3, please", keys="One before bed", jeju="Jeju trip", jd="Mon, Jan 4", memo2="Room is booked.\nHyunwoo has the car!", train="Last time", bday="Twenty-three", gb="Birthday guestbook", g1="Happy birthday, Yerin!", g2="I’m bringing the cake", bass="Roll no. 4", gig="First show", gd="Sat, Jan 2", post="Picked all 24", posts="One photo is a secret.\nCome and see it.", cafe="Window seat", book="Three novels this month,\none renewed already"),
    wid_n="There are video, GIF, mood, and photo booth widgets too.", wid_prev="Previous Platters", wid_next="More Platters",
    tour_h="How close friends\nuse Ditto", tour_p="Tap a feature to see how it works.",
    tour=[("Fill a Platter", "Set out what you love,\nlike decorating a room", "Put photo, music, and text widgets on one Platter and it becomes your profile.", ["Change the size and place of any widget", "Pick a theme or your own photo as the backdrop", "Friends who visit see it just like this"]),
          ("Ditto", "Love it too?\nHold to bring it home", "If you like Yuna’s photo, hold it for 1.5 seconds. It lands on your Platter too.", ["Their name stays on it, so you know where it came from", "Yuna hears that you Dittoed it", "Works with photos, GIFs, and videos"]),
          ("Friends’ news", "See what friends add,\none widget at a time", "New widgets show up in the Friends tab, and you can answer right there.", ["Leave a comment or a reaction", "Tap a name to visit their Platter", "Up to 15 friends, so it stays close"]),
          ("Group chat", "Send a widget\nmid-conversation", "Make a room with close friends and talk. You can send widgets from your Platter too.", ["Share photos, videos, and stickers", "Reply or react to any message", "Chats are deleted after 30 days"]),
          ("Guestbook", "Leave a note\nwhile you’re there", "Dropped by a friend’s Platter? Say hello in the guestbook.", ["Only friends can write in it", "We’ll tell you when a new note arrives", "The owner can write back"])],
    tx=dict(nari="Yuna’s Platter", me="My Platter", taeyul="Doyun", ago="18 min ago", up="Added a sticker board", bom="Seoa", c1="That whale sticker is so cute", gyeol="Minjae", c2="I want the film one too", room="Walking crew", m1="Did you get that cat yesterday?", m2="Sending the window one", m3="Love this! I’m Dittoing it", gb="My guestbook", g1="Your photos keep getting better", g2="Let’s pick up the film on Saturday", yeoul="Chaerin", g3="New stickers? I want some!", now="Just now"),
    fq_h="One follow doesn’t\nmake a friend", fq_p="Doyun is a friend of a friend. Tap below to get closer.",
    fq_b=[("Comment", "1.5"), ("Chat together", "2"), ("Ditto", "3")], fq_send="Send a friend request", fq_who="Doyun", fq_add="Add friend", fq_n="In the app this builds slowly over many days. We never show a score.",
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
    menu=["Ditto", "Platter", "Features", "Frequency", "Widgets", "FAQ"],
    yuna="Yuna", hop="Change the heart color", inks_label="Pick a heart color", inks=["Purple", "Pink", "Peach", "Mint", "Cyan"],
    js=dict(stage=["Quiet", "Clear", "Almost open", "Open"], line=["It’s quiet between you for now", "You’re starting to notice each other", "Just a little closer", "You can send a friend request now"], day="Day %d", act=["You commented on Doyun’s photo", "You talked in a group chat", "You Dittoed Doyun’s photo"], friend="You and Doyun are friends!", again="Start over", menu="Menu", close="Close", hold="Press and hold the heart", holding="Keep holding", early="Hold a little longer", done="Dittoed!", sending="Sending", join="Notify me",
            joined="You’re on the list", already="You’re already on the list", joinedSub="We’ll write to the address below when the Android app is out, then delete it.", ok="OK",
            badMail="Please check your email address.", fail="We couldn’t send that. Please try again in a moment.", andShort="Notify me", andLong="Tell me when Android is ready"),
)

# 디토 아이콘 (원본: 앱 저장소 web/studio/js/heart.js, 앱 DittoHeartIcon.swift)
S = 40; Hh = S / (2 * math.sqrt(2)); C = 38.14; D = S / math.sqrt(2); K = 4.2 / math.sqrt(2)


# 3D 하트를 찍은 그림: 카드, 맨 아래, WebGL이 없는 기기의 첫 화면에 쓴다 (모델: heart_mesh.py, heart3d.js)
HEART = '<img class="mini" src="/assets/home/heart3d.webp?v=3" alt="" width="720" height="460">'


# 디토되면 튀어나오는 앱의 젤리 스티커 팩
JELLY = ['bubble-duck', 'cola-dino', 'ice-dolphin', 'jelly-egg', 'butterfly-bonbon', 'jelly-cactus', 'citrus-bolt', 'jelly-saturn', 'grape-knot', 'ice-cursor']
MENU = "/assets/home/menu/%s.webp?v=6"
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
    ph = lambda k, c, cls="", em="", pic="": f'<div class="g gp {cls}">{im("", P("r-" + pic))}<b>{em} {w[k]}</b>{HT(c)}</div>'
    memo = lambda k, c, cls="": f'<div class="g gm {cls}" style="background:{c}"><p>{w[k]}</p></div>'
    dday = lambda k, n, d, pic, cls="": f'<div class="g gd {cls}">{im("", P(pic))}<span>{w[k]}</span><strong>D-{n}</strong><small>{w[d]}</small></div>'
    say = lambda k, s: f'<p class="gs">{im("av", v(f"/assets/home/av/{k}.webp"))}<span>{w[s]}</span></p>'
    stick = "".join(f'<img src="{P("s-" + k)}" alt="" loading="lazy" style="left:{l}%;top:{y}%;width:{z}%;rotate:{r}deg">' for k, l, y, z, r in (("record", 7, 10, 19, -8), ("whale", 41, 9, 17, 6), ("cd", 74, 12, 17, 10), ("ribbon", 22, 55, 17, -10), ("clover", 50, 54, 16, 12), ("shell", 79, 53, 14, 8)))
    CASES = [("nari", None, ph("clay", "purple", "tall", "🍰", "cake") + ph("cup", "purple", "", "🥐", "croissant") + f'<div class="g gt"><i>{w["todo"]}</i><p class="ok">{w["t1"]}</p><p>{w["t2"]}</p><p>{w["t3"]}</p></div>'),
             ("gyeol", "washed-denim", f'<div class="g gl wide">{im("", P("r-vinyl"))}{im("cv", P("r-vinyl"))}<div><b>{w["pl"]}</b><small>{w["pls"]}</small><em><svg viewBox="0 0 12 12"><path d="M3.4 1.8v8.4L10.2 6z" fill="currentColor"/></svg><u></u></em></div></div>' + ph("keys", "peach", "", "🌙", "headphones") + memo("memo1", "#FFF3B8")),
             ("jaemin", "slow-cloud", dday("jeju", 12, "jd", "r-sunset", "wide") + memo("memo2", "#fff") + ph("train", "cyan", "", "☀️", "flowers")),
             ("jiu", "cherry-jelly", ph("bday", "pink", "wide", "🎂", "bouquet") + f'<div class="g gg wide"><i>{w["gb"]}</i>{say("sora", "g1")}{say("bom", "g2")}</div>'),
             ("yeoul", "lilac-paper", ph("bass", "mint", "tall", "📷", "camera") + dday("gig", 10, "gd", "r-film") + f'<div class="g gm" style="background:#fff"><b>{w["post"]}</b><p>{w["posts"]}</p></div>'),
             ("haeun", "butter-check", f'<div class="g gk wide">{stick}</div>' + ph("cafe", "mint", "", "🌿", "window") + memo("book", "#E4EDDB"))]
    wid = "".join(f'<li><div class="pic{"" if bg else " base"}" aria-hidden="true">{im("full", v(f"/assets/home/wid/bg-{bg}.webp")) if bg else ""}<div class="cg">{body}</div></div><div class="wt">{im("av", v(f"/assets/home/av/{k}.webp"))}<h3>{e(a)}</h3></div><p>{e(d)}</p></li>' for (k, bg, body), (a, d) in zip(CASES, t["wid"]))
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
              f'<div class="gb"><p class="rm">{x["gb"]}</p>' + "".join(f'<p class="nt n{n+1}">{A(k)}<b>{x[k]}</b><i>{x["now"]}</i><span>{x[g]}</span></p>' for n, (k, g) in enumerate((("bom", "g1"), ("taeyul", "g2"), ("yeoul", "g3")))) + '</div>']
    CHK = f'<svg {LINE % 2.4}><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
    tabs = "".join(f'<button type="button" role="tab" id="tb{n}" aria-controls="tp{n}" aria-selected="{str(n == 0).lower()}" tabindex="{0 if n == 0 else -1}">{e(q[0])}</button>' for n, q in enumerate(t["tour"]))
    tour = "".join(f'<div class="tp{" on" if n == 0 else ""}" role="tabpanel" id="tp{n}" aria-labelledby="tb{n}"><div class="say-t"><h3>{e(h)}</h3><p>{e(d)}</p><ul role="list">{"".join(f"<li>{CHK}{e(q)}</li>" for q in li)}</ul></div><div class="tv t{n+1}" aria-hidden="true">{scenes[n]}</div></div>' for n, (_, h, d, li) in enumerate(t["tour"]))
    fqb = "".join(f'<button type="button" data-p="{x}">{e(a)}</button>' for a, x in t["fq_b"])
    faq = "".join(f'<details{" open" if n == 0 else ""}><summary>{e(q)}{CHEV}</summary><p>{e(a)}</p></details>' for n, (q, a) in enumerate(t["faq"]))
    # 메뉴 = 지금 페이지의 순서 그대로 (그림: assets/home/menu, 실제 화면과 위젯)
    spots = [("#main", "ditto"), ("#platter", "platter"), ("#screens", "screens"), ("#frequency", "frequency"), ("#widgets", "widgets"), ("#faq", "faq")]
    eng = ["Ditto!", "Platter", "Features", "Frequency", "Widgets", "FAQ"] if t["lang"] == "ko" else [""] * 6
    menu = "".join(f'<li><a href="{href}" data-img="{MENU % img}"' + (f' data-e="{en}"' if en else "") + f'>{e(n)}</a></li>' for n, (href, img), en in zip(t["menu"], spots, eng))
    inks = "".join(f'<button type="button" data-ink="{",".join(c)}" data-glow="{GLOW[k]}" aria-label="{e(n)}" aria-pressed="{str(k == 0).lower()}"><img alt="" width="110" height="71"></button>' for k, (c, n) in enumerate(zip(INKS, t["inks"])))
    ld = json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "ditto!", "operatingSystem": "iOS 18.0", "applicationCategory": "SocialNetworkingApplication",
                     "url": t["url"], "image": "https://ditto.place/assets/og/home-simple.jpg", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="{t["lang"]}" class="at-top">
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
<link rel="stylesheet" href="{v("/assets/home/home.css")}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="sr" href="#main">{e(t["skip"])}</a>
<header class="gnb x-isl" id="gnb"><div class="x-isl-box" id="xIsl">
  <div class="x-isl-bar"><a class="logo" href="#main" aria-label="{e(t["home"])}"><img src="/assets/wordmark.svg" alt="" width="66" height="24"></a>
    <button type="button" class="x-isl-t" id="xIslT" aria-expanded="false" aria-controls="xIslP"><svg class="mi" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 7h12"/><path d="M4 13h12"/></svg><span id="xIslL">{e(t["js"]["menu"])}</span></button>
    <a class="cta store" href="{e(STORE % "home_header")}" aria-label="{e(t["store"])}">{e(t["cta"])}</a></div>
  <nav class="x-isl-p tabs-nav" id="xIslP" aria-label="{e(t["js"]["menu"])}"><ul id="tabs">{menu}</ul>
    <div class="x-isl-pic" aria-hidden="true"><picture><source media="(max-width: 480px)" srcset="/assets/home/menu/ditto-narrow.webp?v=6"><img src="/assets/home/menu/ditto.webp?v=6" alt="" width="480" height="680"></picture></div></nav>
</div></header>
<main id="main">
<section class="hero">
  <div class="trail" aria-hidden="true"></div>
  <div class="mark" role="img" aria-label="Ditto!"></div>
  <div class="heart" role="button" tabindex="0" aria-label="{e(t["heart"])}">
    <canvas aria-hidden="true"></canvas>{HEART}
    <svg class="touch" viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="35"/><circle class="go" cx="40" cy="40" r="35" pathLength="100"/></svg>
    <div class="hint" aria-live="polite"><span>{e(t["js"]["hold"])}</span></div>
  </div>
  <div class="inks" role="group" aria-label="{e(t["inks_label"])}" hidden>{inks}</div>
  <div class="hero-t">{pill("home_hero")}</div>
  <template id="tr">{trail}</template>
  <div class="bits" aria-hidden="true"></div>
  <template id="bit">{"".join(f'<img class="bit" src="/assets/cast/pack-stickers/01-jelly/{k}.webp" alt="" width="420" height="420">' for k in JELLY)}</template>
</section>
<section class="intro"><h1>{e(t["h1"])}</h1><p>{e(t["sub"])}</p><div class="act"><button type="button" class="txt" data-and>{e(t["android"])}</button></div></section>
<section class="sec" id="platter"><h2>{e(t["core_h"])}</h2><p class="lead">{e(t["core_p"])}</p><ul class="grid" role="list">{core}</ul></section>
<section class="sec tour" id="screens"><h2>{e(t["tour_h"])}</h2><p class="lead">{e(t["tour_p"])}</p>
  <div class="tb" role="tablist" aria-label="{e(t["menu"][2])}">{tabs}</div><div class="tps">{tour}</div></section>
<section class="sec fq" id="frequency"><h2>{e(t["fq_h"])}</h2><p class="lead">{e(t["fq_p"])}</p>
  <div class="fq-c"><div class="fq-s" aria-live="polite"><img src="{v("/assets/home/av/taeyul.webp")}" alt="" width="64" height="64" loading="lazy"><strong>{e(t["fq_who"])}</strong><b></b></div>
  <canvas data-p=".1" aria-hidden="true"></canvas><p class="fq-l" aria-live="polite"></p><p class="fq-d"></p>
  <div class="fq-b">{fqb}</div></div><p class="note">{e(t["fq_n"])}</p></section>
<section class="sec" id="widgets"><h2>{e(t["wid_h"])}</h2><p class="lead">{e(t["wid_p"])}</p><ul class="rail" role="list" tabindex="0" aria-label="{e(t["menu"][4])}">{wid}</ul>
  <div class="ctl"><button type="button" class="ar prev" aria-label="{e(t["wid_prev"])}"><svg {LINE % 2}><path d="M15 6l-6 6 6 6"/></svg></button><button type="button" class="ar next" aria-label="{e(t["wid_next"])}"><svg {LINE % 2}><path d="M9 6l6 6-6 6"/></svg></button></div><p class="note">{e(t["wid_n"])}</p></section>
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
