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
    title="Ditto! 친한 친구끼리 쓰는 소셜 앱", desc="좋아하는 음악, 사진, 글로 내 공간을 꾸미고, 친구 사진이 마음에 들면 꾹 눌러 가져와요. 친한 친구끼리 쓰는 소셜 앱, 디토.",
    skip="본문으로 바로 가기", home="디토 홈", cta="앱 받기", store="App Store에서 받기", android="안드로이드 출시 알림 받기",
    kind="친한 친구끼리 쓰는 소셜 앱", h1="통하면 디토해!", sub="음악, 사진, 글로 내 공간을 꾸미고\n친구 사진이 마음에 들면 꾹 눌러 가져와요.",
    heart="디토 아이콘. 1.5초 동안 누르면 하트가 돌면서 디토돼요",
    core_h="이 세 가지만 알면 돼요", core_p="",
    core=[("플래터", "좋아하는 것만 골라 담은 내 프로필", "똑같은 칸에 사진을 줄 세우는 대신, 사진, 음악, 글을 원하는 크기로 골라 한 판에 담아요. 친구는 여기 놀러 와서 요즘 내가 뭘 좋아하는지 알게 돼요."),
          ("디토", "“나도 좋아!” 하고 가져오는 일", "친구 플래터에서 마음에 드는 사진을 꾹 누르면 내 플래터에도 놓여요. 하트만 누르고 지나치는 대신, 취향이 통한 흔적이 서로에게 남아요."),
          ("주파수", "친구의 친구와 가까워진 만큼 켜지는 신호", "댓글을 달고, 이야기하고, 디토할수록 또렷해져요. 다 켜지면 그때 친구 신청이 열려요.")],
    use_h="이럴 때 디토를 열어요", use_p="눌러서 하나씩 살펴보세요.",
    use=[("사진 나누기", "같이 찍은 사진,\n대화방에서 찾지 말고\n내 공간에 걸어 둬요.", [("say", "jiu", "지우", "거울 하나에 우리 셋 📷"), ("wd", "image"), ("me", "이건 내 플래터에도 둘래"), ("ok", "디토됐어요! 지우 님에게도 알려 드렸어요")]),
         ("노래 들려주기", "요즘 듣는 노래,\n링크 하나 말고\n플레이리스트로 들려줘요.", [("say", "jun", "준", "집 갈 때 이거 들어 봐"), ("wd", "playlist"), ("me", "두 번째 곡 너무 좋다"), ("say", "jun", "준", "그치, 나도 그게 제일 좋아")]),
         ("약속 기다리기", "기다리는 날을\n내 공간에 걸어 두고\n친구와 함께 세요.", [("wd", "dday"), ("say", "nari", "나리", "벌써 나흘 남았어?"), ("me", "응, 연습 좀 해 와 ㅋㅋ")]),
         ("안부 남기기", "문득 생각난 친구에게\n방명록 한 줄만\n남기고 와요.", [("sys", "내 방명록에 새 글이 있어요"), ("wd", "guestbook"), ("me", "좋아, 끝나고 보자!")])],
    wid_h="플래터에는 이런 걸 놓아요", wid_p="오늘 마음에 든 것 하나면 충분해요.\n크기와 자리는 언제든 바꿀 수 있어요.",
    wid=[("사진", "오늘 찍은 사진 한 장을 그대로 걸어요."), ("플레이리스트", "요즘 듣는 노래를 묶어 친구에게 들려줘요."), ("포스트", "하고 싶은 말이 길어지면 글로 남겨요."),
         ("디데이", "기다리는 날까지 며칠 남았는지 세요."), ("방명록", "놀러 온 친구가 한마디를 남기고 가요."), ("스티커", "좋아하는 스티커로 빈자리를 채워요.")],
    wid_n="영상, GIF, 할 일, 기분 위젯도 있어요.",
    scn_label="앱 화면", prev="이전 화면", next="다음 화면", nth="%d번째 화면: %s",
    scn=[("platter", "좋아하는 것만 모은\n나만의 공간", ["사진, 음악, 글이 한 화면에 모여요", "위젯 크기와 자리를 마음대로 바꿔요", "친구가 들러 댓글과 방명록을 남겨요"], "사진과 음악 위젯이 놓인 플래터 화면"),
         ("ditto", "마음에 들면\n내 플래터에도 쏙", ["사진, GIF, 영상을 가져올 수 있어요", "누구에게서 왔는지 함께 남아요", "내가 허용한 것만 가져갈 수 있어요"], "강아지 사진 위젯을 디토하는 화면"),
         ("feed", "친한 친구 소식만\n한곳에", ["친구가 새로 올린 위젯이 모여요", "위젯마다 댓글로 이야기해요", "모르는 사람의 글은 섞이지 않아요"], "친구가 올린 위젯이 모인 친구 화면"),
         ("chat", "사진도 위젯도\n바로 보내는 대화방", ["친한 친구들과 여럿이 이야기해요", "내 위젯을 대화에 바로 보내요", "답장하고 이모지로 반응해요"], "친구들과 음악 위젯을 나누는 그룹 대화 화면"),
         ("frequency", "자주 오가다 보면\n새로운 친구로", ["친구의 친구가 주파수로 보여요", "댓글, 대화, 디토가 쌓이면 또렷해져요", "충분히 쌓이면 친구 신청이 열려요"], "주변 친구와의 주파수를 보여 주는 화면")],
    fq_h="팔로우 한 번으로는\n친해질 수 없으니까", fq_p="태율은 친구의 친구예요. 아래 버튼을 눌러 태율과 가까워져 보세요.",
    fq_b=[("댓글 달기", "1.5"), ("같이 이야기하기", "2"), ("디토하기", "3")], fq_send="친구 신청 보내기", fq_n="실제로는 여러 날에 걸쳐 천천히 켜져요. 점수는 보여 주지 않아요.",
    why=["팔로워는 318명,\n편하게 연락할\n친구는 세 명.", "보여 주는 피드 말고\n놀러 오는 공간.", "한 번의 팔로우 말고\n천천히 쌓는 우정.", "친한 친구와\n더 오래, 더 가까이."],
    faq_h="자주 묻는 질문",
    faq=[("디토는 어떤 앱인가요?", "친한 친구끼리 쓰는 소셜 앱이에요. 사진, 음악, 글을 위젯으로 놓아 내 공간을 꾸미고, 친구 공간에 들러 댓글을 남기거나 마음에 드는 사진을 가져와요."),
         ("다른 SNS와 무엇이 다른가요?", "많은 사람에게 보여 주는 피드 대신, 친한 친구와 머무는 공간을 만들어요. 팔로워 수나 순위가 없고, 친구는 15명까지 맺을 수 있어요."),
         ("친구가 내 사진을 디토하면 어떻게 되나요?", "내 사진은 그대로 있고, 출처가 담긴 사본이 친구 플래터에 놓여요. 누가 가져갔는지 알려 드려요. 디토는 내가 허용한 위젯만 할 수 있어요."),
         ("누가 내 플래터를 볼 수 있나요?", "디토에 로그인한 사람이면 볼 수 있어요. 불편한 사람은 신고하거나 차단할 수 있고, 차단하면 서로의 플래터가 보이지 않아요."),
         ("그룹 대화는 얼마나 보관되나요?", "메시지, 사진, 영상은 보낸 날부터 30일 동안만 보관하고 지워요."),
         ("디토는 무료인가요?", "네, 앱은 App Store에서 무료로 받을 수 있어요."),
         ("초대장이 있어야 하나요?", "아니요. 이제 초대장 없이 바로 시작할 수 있어요. 친구에게 받은 초대장이 있다면 그 링크로 들어와 주세요."),
         ("어떤 기기에서 쓸 수 있나요?", "iOS 18 이상인 iPhone에서 쓸 수 있어요. 안드로이드 앱은 준비하고 있고, 이메일을 남겨 주시면 나올 때 알려 드릴게요."),
         ("몇 살부터 쓸 수 있나요?", "만 14세 이상이면 가입할 수 있어요."),
         ("탈퇴는 어떻게 하나요?", "앱의 설정에서 회원 탈퇴를 누르면 돼요.")],
    ideas=["요즘 듣는 노래", "여행 사진 한 장", "시험 끝나는 날", "친구 생일 디데이", "오늘의 기분", "다 읽은 책", "우리 집 강아지", "단골 카페 기록", "합주 플레이리스트", "친구에게 한마디", "이번 주 할 일", "네컷 사진", "스티커로 채운 벽", "길게 쓴 글 한 편", "자꾸 보는 GIF"],
    end_h="생각나는 친구가 있다면\n오늘 디토해요", say="통하면 디토해!\n친한 친구끼리 쓰는 소셜 앱",
    privacy="개인정보 처리방침", terms="이용약관", contact="문의하기", archive="졸업전시 아카이브", foot="바닥글",
    and_h="안드로이드는 준비하고 있어요", and_p="이메일을 남겨 주시면 앱이 나올 때 가장 먼저 알려 드릴게요.", email="이메일 주소",
    agree="안드로이드 출시 알림을 받기 위해 이메일을 모으는 데 동의해요. 알림을 보낸 뒤 바로 지워요.", close="닫기",
    menu=["플래터", "디토", "주파수", "아날로그", "초대장"],
    js=dict(stage=["고요함", "선명함", "곧 열림", "열림"], line=["아직은 서로 조용해요", "조금씩 서로가 보여요", "조금만 더 가까워지면 돼요", "이제 친구 신청을 보낼 수 있어요"], day="%d일째", act=["태율의 사진에 댓글을 달았어요", "그룹 대화에서 같이 이야기했어요", "태율의 사진을 디토했어요"], friend="이제 태율과 친구예요!", again="처음부터 다시", menu="메뉴", close="닫기", hold="하트를 꾹 눌러 보세요", holding="계속 누르세요", early="조금만 더 길게 눌러 보세요", done="디토됐어요!", sending="보내는 중", join="출시 알림 받기",
            joined="신청이 완료됐어요", already="이미 신청해 주셨어요", joinedSub="안드로이드 앱이 나오면 아래 주소로 알려 드릴게요. 메일을 보낸 뒤에는 바로 지워요.", ok="확인",
            badMail="이메일 주소를 다시 확인해 주세요.", fail="지금은 보내지 못했어요. 잠시 뒤에 다시 눌러 주세요.", andShort="출시 알림", andLong="안드로이드 출시 알림 받기"),
)
EN = dict(
    lang="en", url="https://ditto.place/en/", other="/", other_lang="ko", other_name="한국어", locale="en_US",
    title="Ditto! A social app for close friends", desc="Fill a space of your own with music, photos, and words, and press and hold a friend’s photo to bring it home. Ditto is a social app for close friends.",
    skip="Skip to content", home="Ditto home", cta="Get the app", store="Get it on the App Store", android="Tell me when Android is ready",
    kind="A social app for close friends", h1="When it clicks, Ditto!", sub="Fill your own space with music, photos, and words.\nLove a friend’s photo? Press and hold to keep it.",
    heart="Ditto icon. Hold for 1.5 seconds and the heart spins into a Ditto",
    core_h="Just three things to know", core_p="",
    core=[("Platter", "Your profile, filled only with what you love", "Instead of lining up photos in identical squares, pick photos, music, and notes in any size and serve them on one platter. Friends drop by to see what you’re into."),
          ("Ditto", "Saying “me too!” and bringing it home", "Press and hold a photo you love on a friend’s Platter and it lands on yours. More than a passing like, it leaves a mark for both of you."),
          ("Frequency", "A signal that lights up as you get closer", "Comment, chat, and Ditto with a friend of a friend and it gets clearer. Once it’s fully lit, a friend request opens.")],
    use_h="When you’d open Ditto", use_p="Tap to see how each one goes.",
    use=[("Share a photo", "Photos you took together\nbelong in your space,\nnot lost in a chat.", [("say", "jiu", "Jiu", "Three of us, one mirror 📷"), ("wd", "image"), ("me", "I want this on my Platter too"), ("ok", "Dittoed! We let Jiu know")]),
         ("Play a song", "What you’re into lately,\nas a playlist,\nnot just a link.", [("say", "jun", "Jun", "Try this on your way home"), ("wd", "playlist"), ("me", "The second song is so good"), ("say", "jun", "Jun", "Right? That’s my favorite too")]),
         ("Count the days", "Hang up the day\nyou’re waiting for\nand count down together.", [("wd", "dday"), ("say", "nari", "Nari", "Only four days left?"), ("me", "Yep, better practice haha")]),
         ("Say hi", "Thinking of a friend?\nLeave one line\nin their guestbook.", [("sys", "There’s a new note in your guestbook"), ("wd", "guestbook"), ("me", "Sure, see you after!")])],
    wid_h="What goes on a Platter", wid_p="One thing you liked today is enough.\nMove and resize things whenever you like.",
    wid=[("Photo", "Hang up a photo you took today, just as it is."), ("Playlist", "Gather the songs you’re into and share them."), ("Post", "When you have more to say, write it down."),
         ("D-Day", "See how many days until the one you’re waiting for."), ("Guestbook", "Friends who drop by can leave a note."), ("Stickers", "Fill the empty spots with stickers you love.")],
    wid_n="There are video, GIF, to-do, and mood widgets too.",
    scn_label="App screens", prev="Previous screen", next="Next screen", nth="Screen %d: %s",
    scn=[("platter", "All your favorites,\nin one place", ["Photos, music, and notes on one screen", "Move and resize widgets as you like", "Friends drop by with comments and notes"], "A Platter with photo and music widgets"),
         ("ditto", "Love it?\nKeep it on your Platter", ["Works with photos, GIFs, and videos", "It always shows who it came from", "People can only take what you allow"], "Dittoing a widget with a photo of a puppy"),
         ("feed", "Only news from\nclose friends", ["New widgets from friends, together", "Talk in the comments on each one", "No posts from strangers mixed in"], "The Friends tab with friends’ new widgets"),
         ("chat", "Send photos and widgets\nright in the chat", ["Talk with a group of close friends", "Send your widgets into the chat", "Reply and react with emoji"], "A group chat sharing a music widget"),
         ("frequency", "Cross paths often,\nbecome new friends", ["See friends of friends by Frequency", "It clears up as you comment and chat", "In time, a friend request opens"], "Frequencies with people nearby")],
    fq_h="One follow doesn’t\nmake a friend", fq_p="Taeyul is a friend of a friend. Tap below to get closer.",
    fq_b=[("Comment", "1.5"), ("Chat together", "2"), ("Ditto", "3")], fq_send="Send a friend request", fq_n="In the app this builds slowly over many days. We never show a score.",
    why=["318 followers.\nThree friends\nyou’d really call.", "Not a feed to scroll.\nA place to drop by.", "Not a single tap.\nA friendship that\nbuilds slowly.", "Longer and closer,\nwith the friends\nyou love."],
    faq_h="Questions and answers",
    faq=[("What kind of app is Ditto?", "It’s a social app for close friends. You fill your own space with photos, music, and notes as widgets, then visit friends’ spaces to comment or bring back a photo you love."),
         ("How is it different from other social apps?", "Instead of a feed for a big audience, you make a place to spend time with close friends. There are no follower counts or rankings, and you can have up to 15 friends."),
         ("What happens when a friend Dittos my photo?", "Yours stays where it is, and a copy that credits you lands on their Platter. We’ll tell you who took it. Only widgets you allow can be Dittoed."),
         ("Who can see my Platter?", "Anyone signed in to Ditto can. You can report or block people, and once you block someone, neither of you can see the other’s Platter."),
         ("How long are group chats kept?", "Messages, photos, and videos are kept for 30 days from when they were sent, then deleted."),
         ("Is Ditto free?", "Yes. The app is free to download on the App Store."),
         ("Do I need an invite?", "No. You can start right away without one. If a friend sent you an invite, open the app through that link."),
         ("Which devices does it work on?", "iPhones with iOS 18 or later. The app is in Korean for now. We’re working on Android, and if you leave your email we’ll tell you when it’s out."),
         ("How old do I have to be?", "You can sign up if you’re 14 or older."),
         ("How do I delete my account?", "Open Settings in the app and choose to delete your account.")],
    ideas=["Songs on repeat", "One travel photo", "Last day of exams", "A friend’s birthday", "Today’s mood", "Books I finished", "My dog", "Favorite café", "Band playlist", "A note for a friend", "This week’s to-dos", "Photo booth strip", "A wall of stickers", "A long post", "That one GIF"],
    end_h="Thinking of a friend?\nDitto them today", say="When it clicks, Ditto!\nA social app for close friends",
    privacy="Privacy policy", terms="Terms", contact="Contact", archive="Graduation show archive", foot="Footer",
    and_h="Android is on its way", and_p="Leave your email and you’ll be the first to know when it’s out.", email="Email address",
    agree="I agree to Ditto collecting my email to tell me about the Android launch. It’s deleted right after.", close="Close",
    menu=["Platter", "Ditto", "Frequency", "Analog", "Invites"],
    js=dict(stage=["Quiet", "Clear", "Almost open", "Open"], line=["It’s quiet between you for now", "You’re starting to notice each other", "Just a little closer", "You can send a friend request now"], day="Day %d", act=["You commented on Taeyul’s photo", "You talked in a group chat", "You Dittoed Taeyul’s photo"], friend="You and Taeyul are friends!", again="Start over", menu="Menu", close="Close", hold="Press and hold the heart", holding="Keep holding", early="Hold a little longer", done="Dittoed!", sending="Sending", join="Notify me",
            joined="You’re on the list", already="You’re already on the list", joinedSub="We’ll write to the address below when the Android app is out, then delete it.", ok="OK",
            badMail="Please check your email address.", fail="We couldn’t send that. Please try again in a moment.", andShort="Notify me", andLong="Tell me when Android is ready"),
)

# 디토 아이콘 (원본: 앱 저장소 web/studio/js/heart.js, 앱 DittoHeartIcon.swift)
S = 40; Hh = S / (2 * math.sqrt(2)); C = 38.14; D = S / math.sqrt(2); K = 4.2 / math.sqrt(2)


def shape():
    out = ""
    for x in (38.15, 71.85):
        out += (f'<path d="M{x-D:.2f} {C}L{x:.2f} {C-D:.2f}L{x+D:.2f} {C}L{x+K:.2f} {C+D-K:.2f}Q{x:.2f} {C+D:.2f} {x-K:.2f} {C+D-K:.2f}Z"/>'
                f'<circle cx="{x-Hh:.2f}" cy="{C-Hh:.2f}" r="20"/><circle cx="{x+Hh:.2f}" cy="{C-Hh:.2f}" r="20"/>')
    return out


def glass(i):
    sh = lambda k, cx, cy, rx, ry, rot, a: (f'<radialGradient id="{i}{k}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate({cx} {cy}) rotate({rot}) scale({rx} {ry})">'
        f'<stop stop-color="#fff" stop-opacity="{.95*a:.3f}"/><stop offset=".5" stop-color="#fff" stop-opacity="{.62*a:.3f}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')
    defs = (f'<clipPath id="{i}c">{shape()}</clipPath><radialGradient id="{i}g" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(30 18) rotate(-24) scale(46 26)"><stop stop-color="#fff" stop-opacity=".46"/><stop offset=".45" stop-color="#fff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            + sh("a", 15.4, 12.8, 9, 3.6, -43, 1) + sh("b", 95.4, 12.4, 4.6, 2, 42, .9) + sh("d", 88, 52.5, 13, 2.8, -45, .3) + sh("e", 21.5, 52.5, 9, 2.2, 45, .18)
            + f'<filter id="{i}r" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur in="SourceAlpha" stdDeviation="2.2" result="b"/><feComposite in="SourceAlpha" in2="b" operator="arithmetic" k2="1" k3="-1" result="e"/><feFlood flood-color="#F7F0FF" flood-opacity=".95"/><feComposite in2="e" operator="in"/></filter>')
    body = f'<g filter="url(#{i}r)" fill="#fff">{shape()}</g>' + "".join(f'<rect width="110" height="71" fill="url(#{i}{k})"/>' for k in "gabde")
    return defs, body


def mini(i):
    defs, body = glass(i)
    mesh = [(.38, .18, .60, .70, "#AA4AF4", .94), (.08, .72, .55, .65, "#6655D2", .9), (.90, .76, .55, .65, "#FA97E2", .9)]
    for n, (x, y, rx, ry, c, a) in enumerate(mesh):
        defs += f'<radialGradient id="{i}m{n}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate({x*110:.1f} {y*71:.1f}) scale({rx*110:.1f} {ry*71:.1f})"><stop stop-color="{c}" stop-opacity="{a}"/><stop offset=".7" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    fill = '<rect width="110" height="71" fill="#EBD5FC"/>' + "".join(f'<rect width="110" height="71" fill="url(#{i}m{n})"/>' for n in range(3))
    return f'<svg class="mini" viewBox="0 0 110 71" aria-hidden="true"><defs>{defs}</defs><g clip-path="url(#{i}c)">{fill}{body}</g></svg>'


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
ICONS = ['<circle cx="9" cy="8" r="3.5"/><path d="M2.5 19.5c.6-3.6 3.200-5.500 6.500-5.500s5.900 1.900 6.500 5.500M16 4.800a3.500 3.500 0 0 1 0 6.400M18.200 14.600c1.900.8 3 2.500 3.300 4.900"/>',
         '<circle cx="12" cy="12" r="9"/><path d="M12 7v5.200l3.400 2"/>', '<circle cx="12" cy="12" r="9"/><path d="M5.800 5.800l12.400 12.400"/>']
APPLE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.050 20.280c-.980.950-2.050.800-3.080.350-1.090-.460-2.090-.480-3.240 0-1.440.620-2.200.440-3.060-.350C2.790 15.250 3.510 7.590 9.050 7.310c1.350.070 2.290.740 3.080.800 1.180-.240 2.310-.930 3.570-.840 1.510.120 2.650.720 3.400 1.800-3.120 1.870-2.380 5.980.480 7.130-.570 1.500-1.310 2.990-2.540 4.090l.010-.010zM12.030 7.250c-.150-2.230 1.660-4.070 3.740-4.250.290 2.580-2.340 4.500-3.740 4.250z"/></svg>'
TICK = f'<svg {LINE % 2.4}><path d="M5 12.500l4.500 4.500L19 7.500"/></svg>'
CHEV = f'<svg {LINE % 2}><path d="M6 9l6 6 6-6"/></svg>'


def ver(p):
    return hashlib.sha1((ROOT / p.lstrip("/")).read_bytes()).hexdigest()[:8]


def v(p):
    return f"{p}?v={ver(p)}"


STK = ['bubble-duck', 'jelly-saturn', 'ice-dolphin', 'jelly-egg', 'butterfly-bonbon', 'ice-cursor']


def jelly(i):
    d, b = glass(i)
    return f'<div class="jelly"><div class="turn"><div class="face"><div class="liq"><i></i><i></i><i></i></div><svg viewBox="0 0 110 71" aria-hidden="true"><defs>{d}</defs><g clip-path="url(#{i}c)">{b}</g></svg></div></div></div>'


def page(t):
    e = html.escape
    pill = lambda ct, small=False: f'<a class="pill{" s" if small else ""}" href="{e(STORE % ct)}">{"" if small else APPLE}{e(t["cta"] if small else t["store"])}</a>'
    W = "/assets/cast/widgets/"
    core = "".join(f'<li class="w{n+1}"><h3>{e(k)}</h3><p class="def">{e(a)}</p><p>{e(b)}</p><div class="shot {s}"><img src="{v("/assets/home/screen-"+s+".webp")}" alt="" width="900" height="1954" loading="lazy"></div></li>' for n, (s, (k, a, b)) in enumerate(zip(["platter", "ditto", "frequency"], t["core"])))
    def bit(x):
        k = x[0]
        if k == "say": return f'<p class="say"><img src="/assets/rooms/rav-{x[1]}.webp" alt="" width="40" height="40" loading="lazy"><span><small>{e(x[2])}</small>{e(x[3])}</span></p>'
        if k == "wd": return f'<div class="uw"><img src="{W}{x[1]}.webp" alt="" width="350" height="350" loading="lazy"></div>'
        if k == "freq": return freq()
        return f'<p class="{k}"><span>{mini("u") if k == "ok" else ""}{e(x[1])}</span></p>'
    tabs = "".join(f'<button type="button" role="tab" id="ut{n}" aria-controls="up{n}" aria-selected="{str(n==0).lower()}"{"" if n == 0 else " tabindex=-1"}>{e(u[0])}</button>' for n, u in enumerate(t["use"]))
    uses = "".join(f'<div class="up" role="tabpanel" id="up{n}" aria-labelledby="ut{n}"{"" if n == 0 else " hidden"}><h3>{e(u[1])}</h3><div class="stage w{n+1}">{"".join(bit(x) for x in u[2])}</div></div>' for n, u in enumerate(t["use"]))
    rows = "".join(f'<div class="row"><div>{"".join(f"<span>{e(x)}</span>" for x in t["ideas"][n*5:n*5+5] * 4)}</div></div>' for n in range(3))
    names = ["image", "playlist", "block", "dday", "guestbook", "sticker"]
    wid = "".join(f'<li><div class="pic w{n+1}"><img class="wd" src="{W}{k}.webp" alt="" width="350" height="350" loading="lazy"></div><h3>{e(a)}</h3><p>{e(b)}</p></li>' for n, (k, (a, b)) in enumerate(zip(names, t["wid"])))
    on = lambda n: ' class="on"' if n == 0 else ""
    says = "".join(f'<div{on(n)}><h2>{e(a)}</h2><ul class="pts" role="list">{"".join(f"<li>{TICK}{e(x)}</li>" for x in b)}</ul></div>' for n, (_, a, b, _x) in enumerate(t["scn"]))
    dots = "".join(f'<button type="button" aria-label="{e(t["nth"] % (n+1, s[3]))}" aria-current="{str(n==0).lower()}"></button>' for n, s in enumerate(t["scn"]))
    phs = "".join(f'<img{on(n)} src="{v("/assets/home/screen-"+k+".webp")}" alt="{e(alt)}" width="900" height="1954" loading="lazy" decoding="sync">' for n, (k, _a, _b, alt) in enumerate(t["scn"]))
    fqb = "".join(f'<button type="button" data-p="{x}">{e(a)}</button>' for a, x in t["fq_b"])
    why = "".join(f'<p><span>{"</span><span>".join(e(x) for x in w.split(chr(10)))}</span></p>' for w in t["why"])
    stk = "".join(f'<img class="stk s{n+1}" src="/assets/cast/pack-stickers/01-jelly/{k}.webp" alt="" width="420" height="420" draggable="false">' for n, k in enumerate(STK))
    faq = "".join(f'<details{" open" if n == 0 else ""}><summary>{e(q)}{CHEV}</summary><p>{e(a)}</p></details>' for n, (q, a) in enumerate(t["faq"]))
    arc = "/archive/en/" if t["lang"] == "en" else "/archive/"
    spots = [("#platter", "platter", ""), ("#screens", "ditto", "1"), ("#frequency", "frequency", ""), (arc + "#h8-analog", "analog", ""), (arc + "#tm", "invitation", "")]
    eng = ["Platter", "Ditto!", "Frequency", "Analog", "Invitation"] if t["lang"] == "ko" else [""] * 5
    menu = "".join(f'<li><a href="{href}" data-img="/assets/cast/menu/{img}.webp?v=2"' + (f' data-go="{go}"' if go else "") + (f' data-e="{en}"' if en else "") + f'>{e(n)}</a></li>' for n, (href, img, go), en in zip(t["menu"], spots, eng))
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
<body class="{t["lang"]}">
<a class="sr" href="#main">{e(t["skip"])}</a>
<header class="gnb x-isl" id="gnb"><div class="x-isl-box" id="xIsl">
  <div class="x-isl-bar"><a class="logo" href="#main" aria-label="{e(t["home"])}"><img src="/assets/wordmark.svg" alt="" width="66" height="24"></a>
    <button type="button" class="x-isl-t" id="xIslT" aria-expanded="false" aria-controls="xIslP"><svg viewBox="0 0 22 22" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6"/></svg><span id="xIslL">{e(t["js"]["menu"])}</span></button>
    <a class="cta store" href="{e(STORE % "home_header")}" aria-label="{e(t["store"])}">{e(t["cta"])}</a></div>
  <nav class="x-isl-p tabs-nav" id="xIslP" aria-label="{e(t["js"]["menu"])}"><ul id="tabs">{menu}</ul>
    <div class="x-isl-pic" aria-hidden="true"><picture><source media="(max-width: 480px)" srcset="/assets/cast/menu/platter-narrow.webp?v=2"><img src="/assets/cast/menu/platter.webp?v=2" alt="" width="480" height="680"></picture></div></nav>
</div></header>
<main id="main">
<section class="hero field">
  <div class="stks" aria-hidden="true">{stk}</div>
  <div class="hero-t"><p class="kind">{e(t["kind"])}</p><h1>{e(t["h1"]).replace(" 디토", "<wbr> 디토")}</h1><p class="sub br">{e(t["sub"])}</p>
    <div class="act">{pill("home_hero")}<button type="button" class="txt" data-and>{e(t["android"])}</button></div></div>
  <div class="heart" role="button" tabindex="0" aria-label="{e(t["heart"])}">
    {jelly("h")}
    <div class="hint" aria-live="polite"><span>{e(t["js"]["hold"])}</span></div>
  </div>
  <template id="bit"><svg class="bit" viewBox="0 0 110 71" aria-hidden="true"><g fill="#C27BF8">{shape()}</g><ellipse cx="17" cy="14" rx="8" ry="3.500" transform="rotate(-43 17 14)" fill="#fff" opacity=".8"/></svg></template>
</section>
<section class="sec" id="platter"><h2>{e(t["core_h"])}</h2><ul class="grid core" role="list">{core}</ul></section>
<section class="sec use" id="use"><h2>{e(t["use_h"])}</h2><p class="lead">{e(t["use_p"])}</p><div class="tabs" role="tablist" aria-label="{e(t["use_h"])}">{tabs}</div>{uses}</section>
<section class="fq" id="frequency"><h2>{e(t["fq_h"])}</h2><p class="lead">{e(t["fq_p"])}</p>
  <div class="fq-w"><canvas aria-hidden="true"></canvas><p class="fq-d"></p></div>
  <div class="fq-s" aria-live="polite"><img src="/assets/cast/taeyul/avatar.webp" alt="" width="48" height="48" loading="lazy"><p><b></b><span></span></p></div>
  <div class="fq-b">{fqb}</div><p class="note">{e(t["fq_n"])}</p></section>
<section class="scn" id="screens" aria-label="{e(t["scn_label"])}"><div class="scn-in">
  <div class="scn-l"><div class="st" aria-live="polite">{says}</div>
    <div class="ctl"><button type="button" class="ar prev" aria-label="{e(t["prev"])}"><svg {LINE % 2}><path d="M15 6l-6 6 6 6"/></svg></button><div class="dots">{dots}</div><button type="button" class="ar next" aria-label="{e(t["next"])}"><svg {LINE % 2}><path d="M9 6l6 6-6 6"/></svg></button></div></div>
  <div class="ph"><div class="st">{phs}</div></div>
</div></section>
<section class="sec"><h2>{e(t["wid_h"])}</h2><p class="lead">{e(t["wid_p"])}</p><ul class="grid" role="list">{wid}</ul><p class="note">{e(t["wid_n"])}</p></section>
<section class="why field"><div class="why-b" aria-hidden="true"><div class="why-h"><div class="big">{jelly("y")}</div></div></div><div class="why-t">{why}</div></section>
<section class="sec faq"><h2>{e(t["faq_h"])}</h2><div class="qs">{faq}</div></section>
<section class="end field">{mini("z")}<h2>{e(t["end_h"])}</h2><div class="act">{pill("home_footer")}<button type="button" class="txt" data-and>{e(t["android"])}</button></div><div class="ideas" aria-hidden="true">{rows}</div></section>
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
    (ROOT / "assets/home/heart-mask.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 110 71" preserveAspectRatio="none">{shape()}</svg>')
    out = {"index.html": page(KO), "en/index.html": page(EN)}
    font("".join(out.values()))
    for p, s in out.items():
        (ROOT / p).parent.mkdir(exist_ok=True); (ROOT / p).write_text(s, encoding="utf-8")
        print(p, len(s) // 1024, "KB")


if __name__ == "__main__":
    main()
