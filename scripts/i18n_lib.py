"""영문판 빌드에 쓰는 도구: 한국어 문구 찾기(추출)와 사전 바꿔 끼우기(치환).

HTML은 주석을 빼고 글자 덩어리(태그 사이 글)와 속성 값을, 스크립트는 주석을 빼고 문자열 리터럴을 본다.
한글이 들어 있는 조각만 번역 대상이다.
"""
import re

HANGUL = re.compile(r"[가-힣ㄱ-ㆎ]")


def js_strings(src):
    """JS 소스에서 (start, end, text) 문자열 리터럴 목록. 주석은 건너뛴다. 템플릿은 ${...}까지 통째로."""
    out, i, n = [], 0, len(src)
    prev_sig = ""  # 정규식 리터럴 판별용: 마지막 의미 있는 글자
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c == "/" and (prev_sig == "" or prev_sig in "(,=:[!&|?{};+-*%<>~^"):
            # 정규식 리터럴
            j, cls = i + 1, False
            while j < n:
                d = src[j]
                if d == "\\":
                    j += 2
                    continue
                if d == "[":
                    cls = True
                elif d == "]":
                    cls = False
                elif d == "/" and not cls:
                    break
                elif d == "\n":
                    break
                j += 1
            i = j + 1
            prev_sig = "/"
            continue
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                elif src[j] == "\n":
                    break
                j += 1
            out.append((i + 1, j, src[i + 1:j]))
            i = j + 1
            prev_sig = c
            continue
        if c == "`":
            j, depth = i + 1, 0
            while j < n:
                d = src[j]
                if d == "\\":
                    j += 2
                    continue
                if depth == 0 and d == "`":
                    break
                if d == "$" and j + 1 < n and src[j + 1] == "{":
                    depth += 1
                    j += 2
                    continue
                if depth and d == "{":
                    depth += 1
                elif depth and d == "}":
                    depth -= 1
                elif depth and d in "'\"":  # ${} 안 문자열
                    k = j + 1
                    while k < n and src[k] != d:
                        if src[k] == "\\":
                            k += 1
                        k += 1
                    j = k
                elif depth and d == "`":  # 중첩 템플릿: 짝 찾기
                    k = j + 1
                    while k < n and src[k] != "`":
                        if src[k] == "\\":
                            k += 1
                        k += 1
                    j = k
                j += 1
            out.append((i + 1, j, src[i + 1:j]))
            i = j + 1
            prev_sig = "`"
            continue
        if not c.isspace():
            prev_sig = c
        i += 1
    return out


def html_parts(src):
    """HTML을 (kind, start, end) 구간으로: 'script' / 'style' / 'comment' / 'html'."""
    parts, i = [], 0
    pat = re.compile(r"<!--.*?-->|<script\b[^>]*>(.*?)</script>|<style\b[^>]*>(.*?)</style>", re.S | re.I)
    for m in pat.finditer(src):
        if m.start() > i:
            parts.append(("html", i, m.start()))
        t = m.group(0)
        if t.startswith("<!--"):
            parts.append(("comment", m.start(), m.end()))
        elif t[:7].lower() == "<script":
            parts.append(("script", m.start(1), m.end(1)))
        else:
            parts.append(("style", m.start(2), m.end(2)))
        i = m.end()
    if i < len(src):
        parts.append(("html", i, len(src)))
    return parts


ATTR = re.compile(r"""(\s[\w:-]+=)("([^"]*)"|'([^']*)')""")


def html_segments(chunk, base=0):
    """HTML 글 덩어리 안 번역 조각 (start, end, text): 태그 사이 글과 따옴표 속성 값."""
    out = []
    for m in re.finditer(r">([^<]+)<", chunk):
        if HANGUL.search(m.group(1)):
            t = m.group(1)
            ls = len(t) - len(t.lstrip())
            rs = len(t.rstrip())
            out.append((base + m.start(1) + ls, base + m.start(1) + rs, t.strip()))
    for tm in re.finditer(r"<[a-zA-Z][^>]*>", chunk):
        for am in ATTR.finditer(tm.group(0)):
            v = am.group(3) if am.group(3) is not None else am.group(4)
            if v and HANGUL.search(v):
                s = base + tm.start() + am.start(2) + 1
                out.append((s, s + len(v), v))
    return out


def _expr_end(t, i):
    """t[i]가 '${'의 '$'일 때 짝이 맞는 '}' 다음 위치."""
    depth, j = 0, i + 1
    while j < len(t):
        if t[j] == "{":
            depth += 1
        elif t[j] == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        elif t[j] in "'\"`":
            q, j = t[j], j + 1
            while j < len(t) and t[j] != q:
                j += 2 if t[j] == "\\" else 1
        j += 1
    return len(t)


def units(t):
    """태그나 ${}가 섞인 문자열을 번역 단위로 쪼갠다: 태그·식 사이 글, 태그 속 속성 값, 식 속 문자열.
    반환 [(start, end, text)] (t 기준)."""
    out, i, run = [], 0, 0

    def flush(a, b):
        seg = t[a:b]
        if HANGUL.search(seg):
            ls = len(seg) - len(seg.lstrip())
            rs = len(seg.rstrip())
            out.append((a + ls, a + rs, seg.strip()))

    while i < len(t):
        if t.startswith("${", i):
            flush(run, i)
            e = _expr_end(t, i)
            inner = t[i + 2:e - 1]
            for s, ee, x in js_strings(inner):
                if HANGUL.search(x):
                    for s2, e2, x2 in (units(x) if ("<" in x or "${" in x) else [(0, len(x), x)]):
                        out.append((i + 2 + s + s2, i + 2 + s + e2, x2))
            i = run = e
            continue
        if t[i] == "<" and re.match(r"</?[a-zA-Z!]", t[i:i + 3]):
            flush(run, i)
            e = t.find(">", i)
            e = len(t) if e < 0 else e + 1
            tag = t[i:e]
            for am in ATTR.finditer(tag):
                v = am.group(3) if am.group(3) is not None else am.group(4)
                if v and HANGUL.search(v):
                    s = i + am.start(2) + 1
                    out.append((s, s + len(v), v))
            i = run = e
            continue
        i += 1
    flush(run, len(t))
    return out


def segments(src, kind):
    """파일 전체에서 번역할 조각 목록 [(start, end, text, sub)]. sub = 쪼갠 단위 목록(없으면 None)."""
    raw = []
    if kind == "js":
        raw = [s for s in js_strings(src) if HANGUL.search(s[2])]
    else:
        for k, a, b in html_parts(src):
            if k == "html":
                raw += [(s, e, t, None) for s, e, t in html_segments(src[a:b], a)]
            elif k == "script":
                raw += [(a + s, a + e, t) for s, e, t in js_strings(src[a:b]) if HANGUL.search(t)]
    out = []
    for r in raw:
        if len(r) == 4:
            out.append(r)
            continue
        s, e, t = r
        sub = [(s + a, s + b, x) for a, b, x in units(t)] if ("<" in t or "${" in t) else None
        out.append((s, e, t, sub))
    return sorted(out)


def keys(src, kind):
    """사전에 넣을 열쇠: 통째 문자열 또는 쪼갠 단위."""
    ks = []
    for s, e, t, sub in segments(src, kind):
        if sub:
            ks += [x for _, _, x in sub]
        else:
            ks.append(t)
    return ks


INLINE_BEFORE = re.compile(r"</(b|mark|span|em|strong|i|a|small|u|s)>$")
INLINE_AFTER = re.compile(r"^<(b|mark|span|em|strong|i|a|small|u|s)\b")


def _spaced(src, s, e, en):
    """한국어는 조사가 태그에 붙지만 영어는 띄어 써야 한다: 인라인 태그와 맞닿으면 공백을 넣는다."""
    if not en:
        return en
    before, after = src[max(0, s - 12):s], src[e:e + 12]
    if INLINE_BEFORE.search(before) and en[0].isalnum():
        en = " " + en
    if INLINE_AFTER.search(after) and en[-1].isalnum():
        en = en + " "
    return en


def apply(src, kind, table, missing):
    """조각을 사전으로 바꿔 끼운다. 사전에 없으면 원문을 두고 missing에 넣는다."""
    reps = []  # (start, end, text)
    for s, e, t, sub in segments(src, kind):
        if t in table:
            reps.append((s, e, table[t] if sub is not None or kind == "js" else _spaced(src, s, e, table[t])))
        elif sub:
            for a, b, x in sub:
                if x in table:
                    reps.append((a, b, _spaced(src, a, b, table[x])))
                else:
                    missing.append(x)
        else:
            if sub is None and kind != "js" and False:
                pass
            missing.append(t)
    reps.sort()
    res, i = [], 0
    for s, e, x in reps:
        if s < i:
            continue
        res.append(src[i:s])
        res.append(x)
        i = e
    res.append(src[i:])
    return "".join(res)
