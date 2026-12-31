"""커뮤니티 가이드라인과 문의하기 페이지(한국어, 영어)를 만들고, 처리방침과 약관에도 같은 아래 줄을 붙인다.

내용의 근거: 이용약관 제7조, 제8조, 제10조, 제12조, 개인정보 처리방침(신고 확인 범위), 앱의 신고와 차단, 이용 제한 화면.
약관이나 앱의 규칙이 바뀌면 여기도 같이 고친다. 실행: python3 scripts/build_info.py
"""
import hashlib, html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape
DATE = {"ko": "마지막 수정 2026년 12월 23일", "en": "Last updated December 23, 2026"}
NAMES = {"ko": ("커뮤니티 가이드라인", "개인정보 처리방침", "이용약관", "문의하기"), "en": ("Community guidelines", "Privacy policy", "Terms", "Contact")}


def dock(lang, here=""):
    p = "/en" if lang == "en" else ""
    items = zip(NAMES[lang], (p + "/guidelines/", "/privacy/", "/terms/", p + "/contact/"))
    return f'<nav class="dock" aria-label="{"안내" if lang == "ko" else "Help and policies"}">' + "".join(
        f'<a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if u == here else ""}>{e(n)}</a>' for n, u in items) + "</nav>"


def css():
    b = (ROOT / "assets/home/dock.css").read_bytes()
    return f'<link rel="stylesheet" href="/assets/home/dock.css?v={hashlib.md5(b).hexdigest()[:8]}">'


GUIDE = dict(
    ko=dict(title="커뮤니티 가이드라인", desc="디토에서 서로 편하게 지내기 위한 약속",
        lead="디토는 친한 친구와 취향을 나누는 곳이에요. 모두가 편하게 머물 수 있도록 아래 약속을 지켜 주세요. 플래터, 위젯, 댓글, 방명록, 그룹 대화까지 디토의 모든 곳에 적용돼요.",
        toc="목차", tail='이 가이드라인은 <a href="/terms/">이용약관</a>을 쉽게 풀어 쓴 글이에요. 내용이 서로 다르면 약관을 따라요.',
        s=[("friends", "친구를 존중해 주세요", "다른 사람을 괴롭히거나 위협하지 마세요.", ["욕설, 따돌림, 협박을 하지 않아요", "출신, 성별, 장애, 종교, 성적 지향을 이유로 차별하거나 혐오하는 말을 하지 않아요", "싫다는 사람에게 계속 말을 걸거나 디토로 괴롭히지 않아요"]),
           ("photos", "허락받은 사진만 올려 주세요", "친구가 나온 사진은 올리기 전에 먼저 물어봐 주세요.", ["다른 사람의 사진이나 개인정보를 동의 없이 올리지 않아요", "전화번호, 주소, 학교처럼 누군가를 찾아낼 수 있는 정보를 퍼뜨리지 않아요", "그룹 대화의 내용을 허락 없이 밖으로 옮기지 않아요"]),
           ("safety", "누구도 다치지 않게 해 주세요", "아래 내용은 이유와 상관없이 올릴 수 없어요.", ["아동과 청소년을 성적으로 표현하거나 이용하는 모든 내용", "동의 없이 찍거나 퍼뜨린 성적인 사진과 영상, 음란물", "잔인하거나 폭력적인 장면, 범죄를 돕거나 부추기는 내용", "자해나 자살을 부추기는 내용"]),
           ("real", "있는 그대로 만나 주세요", "디토는 실제 친구끼리 쓰는 곳이에요.", ["다른 사람인 척하지 않아요", "같은 메시지를 여러 사람에게 반복해서 보내거나 광고하지 않아요", "계정을 팔거나 빌려주지 않아요", "만 14세부터 쓸 수 있어요"]),
           ("rights", "만든 사람을 아껴 주세요", "내가 만들었거나 써도 되는 것만 올려 주세요.", ["다른 사람의 사진, 그림, 글, 음악을 내 것처럼 올리지 않아요", "디토로 가져온 위젯에는 누구에게서 왔는지 이름이 남아요"]),
           ("report", "불편하면 바로 알려 주세요", "프로필, 방명록, 그룹 대화의 메시지에서 신고할 수 있어요.", ["플래터에서는 더 보기를 누르고 ‘신고하기’를 골라요", "그룹 대화에서는 메시지를 길게 눌러 신고해요", "신고를 확인하고, 조치하면 알려 드려요", "그룹 대화는 신고된 메시지와 앞뒤 3줄만 확인해요", "차단하면 서로 플래터를 볼 수 없고 친구 신청도 할 수 없어요"]),
           ("action", "약속을 어기면", "내용을 지우고, 정도에 따라 이용을 제한해요.", ["경고, 일시 정지, 영구 정지 순서로 제한해요", "다른 사람의 안전을 크게 해치면 경고 없이 바로 정지할 수 있어요", "잘못된 조치라고 생각되면 support@ditto.place로 알려 주세요"]),
           ("help", "지금 위험하다면", "디토에 신고하기 전에 먼저 도움을 받으세요.", ["긴급한 위험이나 범죄는 경찰 112", "마음이 많이 힘들 때는 자살예방 상담전화 109"])]),
    en=dict(title="Community guidelines", desc="How we keep Ditto comfortable for everyone",
        lead="Ditto is a place to share what you love with close friends. These guidelines keep it comfortable for everyone. They apply everywhere on Ditto: Platters, widgets, comments, guestbooks, and group chats.",
        toc="Contents", tail='These guidelines explain our <a href="/terms/">Terms</a> (in Korean) in plain words. If the two differ, the Terms apply.',
        s=[("friends", "Respect your friends", "Don’t bully or threaten anyone.", ["No insults, exclusion, or blackmail", "No hate or discrimination based on origin, gender, disability, religion, or sexual orientation", "Don’t keep contacting someone who has said no, and don’t use Ditto to harass them"]),
           ("photos", "Only post photos you have permission for", "If a friend is in the photo, ask before you post it.", ["Don’t post other people’s photos or personal information without consent", "Don’t spread details that could be used to find someone, like a phone number, address, or school", "Don’t take group chats outside the group without permission"]),
           ("safety", "Keep everyone safe", "None of this is allowed, whatever the reason.", ["Anything that sexualizes or exploits children or teens", "Sexual photos or videos taken or shared without consent, and pornography", "Graphic violence, or anything that helps or encourages crime", "Anything that encourages self-harm or suicide"]),
           ("real", "Be yourself", "Ditto is for real friends.", ["Don’t pretend to be someone else", "Don’t send the same message to lots of people, and don’t advertise", "Don’t sell or lend your account", "You need to be at least 14"]),
           ("rights", "Credit the people who make things", "Only post what you made or are allowed to use.", ["Don’t post someone else’s photos, art, writing, or music as your own", "A widget you Ditto keeps the name of the person it came from"]),
           ("report", "Tell us when something feels wrong", "You can report profiles, guestbook notes, and group chat messages.", ["On a Platter, open the more menu and choose Report", "In a group chat, press and hold the message", "We review reports and let you know when we’ve acted", "In group chats we only see the reported message and three lines on either side", "When you block someone, neither of you can see the other’s Platter or send a friend request"]),
           ("action", "If someone breaks the rules", "We remove the content and limit the account, depending on how serious it is.", ["We go from a warning to a temporary suspension to a permanent ban", "If someone’s safety is at serious risk, we may suspend right away", "If you think we got it wrong, write to support@ditto.place"]),
           ("help", "If you’re in danger now", "Please get help before you report it to us.", ["In Korea, call 112 for the police", "In Korea, call 109 for the suicide prevention line", "Elsewhere, call your local emergency number"])]))

ASK = dict(
    ko=dict(title="문의하기", desc="디토에 궁금한 점이나 불편한 점을 알려 주세요",
        lead="궁금한 점이나 불편한 점을 메일로 보내 주세요. 디토를 만드는 사람이 직접 읽어요.", btn="메일 쓰기", copy="주소 복사", copied="복사했어요",
        s=[("이렇게 보내 주시면 더 빨리 도와드릴 수 있어요", ["어떤 화면에서 무슨 일이 있었는지", "쓰고 있는 iPhone 기종과 iOS 버전", "화면을 찍은 사진이나 영상"]),
           ("앱에서 바로 할 수 있는 일", ["사람이나 메시지 신고: 플래터의 더 보기, 또는 메시지를 길게 누르기", "차단 풀기: 설정의 차단 관리", "탈퇴: 설정의 회원 탈퇴"])],
        pv='개인정보에 관한 문의는 <a href="mailto:privacy@ditto.place">privacy@ditto.place</a>로 보내 주세요.'),
    en=dict(title="Contact", desc="Questions or problems with Ditto? Let us know",
        lead="Send us an email with any question or problem. The people who make Ditto read every one.", btn="Write an email", copy="Copy address", copied="Copied",
        s=[("It helps if you include", ["Which screen you were on and what happened", "Your iPhone model and iOS version", "A screenshot or screen recording"]),
           ("Things you can do in the app", ["Report a person or message: the more menu on a Platter, or press and hold a message", "Unblock someone: Settings, then blocked people", "Leave Ditto: Settings, then delete account"])],
        pv='For privacy questions, write to <a href="mailto:privacy@ditto.place">privacy@ditto.place</a>.'))

STYLE = """<style>
  :root{--bg:#F3F0F7;--dk:#F3F0F7;--ink:#1C1722;--text:#443651;--subtle:#6D5F7D;--border:#E7E1EE;--brand:#862FC6;color-scheme:light}
  *{margin:0;padding:0;box-sizing:border-box}html{background:var(--bg);scroll-behavior:smooth}
  body{font-family:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,sans-serif;background:var(--bg);color:var(--text);-webkit-font-smoothing:antialiased;line-height:1.7;font-size:16px;word-break:keep-all;overflow-wrap:break-word}
  a{color:var(--brand)}main{max-width:720px;margin:0 auto;padding:max(24px,env(safe-area-inset-top)) 16px 48px}
  .top{display:flex;justify-content:space-between;align-items:center;padding:8px 0}.top a{display:inline-flex;align-items:center;min-height:44px;font-size:14px;font-weight:500;color:var(--subtle);text-decoration:none}.top img{height:24px;width:auto}
  h1{margin-top:56px;font-size:clamp(32px,5vw,40px);line-height:1.3;font-weight:700;letter-spacing:-.02em;color:var(--ink);text-align:center;text-wrap:balance}
  .meta{margin-top:12px;font-size:13px;color:var(--subtle);text-align:center}.lead{margin:32px 0 0;text-align:center;text-wrap:pretty}
  .toc{margin-top:48px}.toc h2,.sec h2{font-size:20px;line-height:1.4;font-weight:700;color:var(--ink)}
  .toc ol{margin-top:12px;padding-left:24px;columns:2;column-gap:32px}.toc li{break-inside:avoid}.toc li::marker{color:var(--subtle)}.toc a{display:inline-block;padding:6px 0;color:var(--text);text-underline-offset:4px;text-decoration-color:#C9BDD8}.toc a:hover{color:var(--brand)}
  .card{margin-top:32px;padding:8px 24px;background:#fff;border-radius:24px}.sec{padding:28px 0;scroll-margin-top:16px}.sec+.sec{border-top:1px solid var(--border)}
  .sec p{margin-top:4px}.sec ul{margin-top:12px;padding-left:20px}.sec li+li{margin-top:6px}.sec li::marker{color:#B79AD6}
  .note{margin-top:24px;font-size:14px;color:var(--subtle);text-align:center}.note+.note{margin-top:4px}
  .mail{margin-top:32px;padding:32px 24px;background:#fff;border-radius:24px;text-align:center}.mail b{display:block;font-size:clamp(20px,5vw,24px);font-weight:700;color:var(--ink);user-select:all}
  .mail div{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:20px}.mail a,.mail button{display:inline-flex;align-items:center;min-height:48px;padding:0 24px;border:0;border-radius:999px;font:inherit;font-weight:700;text-decoration:none;cursor:pointer;background:#F2E8FF;color:var(--brand)}.mail a{background:#161616;color:#fff}
  a:focus-visible,button:focus-visible{outline:2px solid #AA4AF4;outline-offset:3px;border-radius:8px}.mail :focus-visible{border-radius:999px}
  @media (max-width:560px){.toc ol{columns:1}.card{padding:4px 20px}h1{margin-top:40px}}
  @media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style>"""


def shell(lang, slug, d, body, script=""):
    p, o = ("/en", "") if lang == "en" else ("", "/en")
    home = "/en/" if lang == "en" else "/"
    alt = "".join(f'<link rel="alternate" hreflang="{h}" href="https://ditto.place{x}/{slug}/">' for h, x in (("ko", ""), ("en", "/en"), ("x-default", "")))
    return f'''<!doctype html>
<html lang="{lang}" class="info">
<head>
<meta charset="utf-8">
<!-- scripts/build_info.py 가 만든 파일이에요. 문구는 그 스크립트에서 고쳐요 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-C48LYYMB80"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-C48LYYMB80');</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(d["title"])} | Ditto!</title>
<meta name="description" content="{e(d["desc"])}">
<link rel="canonical" href="https://ditto.place{p}/{slug}/">{alt}
<meta property="og:title" content="{e(d["title"])} | Ditto!"><meta property="og:description" content="{e(d["desc"])}"><meta property="og:image" content="https://ditto.place/assets/og/home-front.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="675"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3F0F7">
<link rel="icon" href="/favicon.ico?v=d5cd6e2bb3" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://cdn.jsdelivr.net">
<link href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" rel="stylesheet" media="print" onload="this.media='all'"><noscript><link href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" rel="stylesheet"></noscript>
{STYLE}
{css()}
</head>
<body>
<main>
  <div class="top"><a href="{home}" aria-label="{"디토 홈" if lang == "ko" else "Ditto home"}"><img src="/assets/wordmark.svg" alt="" width="66" height="24"></a><a href="{o}/{slug}/" lang="{"en" if lang == "ko" else "ko"}">{"English" if lang == "ko" else "한국어"}</a></div>
{body}
</main>
{dock(lang, f"{p}/{slug}/")}
{script}</body>
</html>
'''


def guide(lang):
    d = GUIDE[lang]
    toc = "".join(f'<li><a href="#{i}">{e(h)}</a></li>' for i, h, _, _ in d["s"])
    sec = "".join(f'<section class="sec" id="{i}"><h2>{e(h)}</h2><p>{e(p)}</p><ul>{"".join(f"<li>{e(x)}</li>" for x in li)}</ul></section>\n' for i, h, p, li in d["s"])
    sec = sec.replace("support@ditto.place", '<a href="mailto:support@ditto.place">support@ditto.place</a>')
    return shell(lang, "guidelines", d, f'''  <h1>{e(d["title"])}</h1><p class="meta">{DATE[lang]}</p>
  <p class="lead">{e(d["lead"])}</p>
  <nav class="toc" aria-labelledby="toc"><h2 id="toc">{e(d["toc"])}</h2><ol>{toc}</ol></nav>
  <div class="card">
{sec}  </div>
  <p class="note">{d["tail"]}</p>''')


def ask(lang):
    d = ASK[lang]
    sec = "".join(f'<section class="sec"><h2>{e(h)}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in li)}</ul></section>\n' for h, li in d["s"])
    return shell(lang, "contact", d, f'''  <h1>{e(d["title"])}</h1>
  <p class="lead">{e(d["lead"])}</p>
  <div class="mail"><b>support@ditto.place</b><div><a href="mailto:support@ditto.place">{e(d["btn"])}</a><button type="button" id="cp" aria-live="polite" hidden>{e(d["copy"])}</button></div></div>
  <div class="card">
{sec}  </div>
  <p class="note">{d["pv"]}</p>''',
        f'''<script>(function(b){{if(!navigator.clipboard)return;b.hidden=false;var t=b.textContent,k;b.onclick=function(){{navigator.clipboard.writeText("support@ditto.place").then(function(){{b.textContent="{d["copied"]}";clearTimeout(k);k=setTimeout(function(){{b.textContent=t}},1800)}})}}}})(document.getElementById("cp"))</script>
''')


def main():
    for lang, pre in (("ko", ""), ("en", "en/")):
        for slug, f in (("guidelines", guide), ("contact", ask)):
            s = f(lang); assert "·" not in s, "가운뎃점은 쓰지 않아요"
            q = ROOT / pre / slug; q.mkdir(parents=True, exist_ok=True); (q / "index.html").write_text(s, encoding="utf-8"); print(f"{pre}{slug}/", len(s) // 1024, "KB")
    for slug in ("privacy", "terms"):   # 본문은 손대지 않고 아래 줄만 붙인다
        q = ROOT / slug / "index.html"; s = q.read_text(encoding="utf-8")
        s = re.sub(r"<!-- dock -->.*?<!-- /dock -->\n?", "", s, flags=re.S)
        s = s.replace('<html lang="ko">', '<html lang="ko" class="info">', 1)
        s = s.replace("</head>", f"<!-- dock --><style>:root{{--dk:#F3F0F7}}</style>{css()}<!-- /dock -->\n</head>", 1)
        s = s.replace("</body>", f"<!-- dock -->{dock('ko', f'/{slug}/')}<!-- /dock -->\n</body>", 1)
        q.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main()
