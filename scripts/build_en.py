#!/usr/bin/env python3
"""졸업전시 아카이브(/archive/) 영문판 만들기: archive/index.html과 그 스크립트에서 /archive/en/ 을 찍어 낸다.
첫 화면(/, /en/)은 이 스크립트가 아니라 scripts/build_home.py 가 만든다.

  python3 scripts/build_en.py          # archive/en/index.html, assets/en/** 를 새로 만든다
  python3 scripts/build_en.py --check  # 만들지 않고 번역이 빠진 문구만 보여 준다

사전
  scripts/i18n/en.tsv       한국어<TAB>영어 (빈 번역은 ∅, 줄바꿈은 \\n)
  scripts/i18n/en-sim.tsv   relationship-ontology/sim.js 전용 (en.tsv보다 먼저 본다)
  scripts/i18n/en-pre.json  어순이 달라 조각으로 못 옮기는 문장: 파일마다 [원문, 영어] 를 통째로 먼저 바꾼다

한국어 랜딩 문구를 바꾸면 이 스크립트를 다시 돌리고, 빠진 문구를 en.tsv에 더한다.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from i18n_lib import HANGUL, apply, html_parts, js_strings  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
I18N = ROOT / "scripts/i18n"

# 원본 → 영문 사본. 스크립트는 assets/en/ 아래에 같은 모양으로 둔다.
JS = [
    "assets/v5.js", "assets/v6.js", "assets/v7.js",
    "assets/cast/landing-scenes.js", "assets/cast/sticker-packs.js",
    "assets/v8/fx.js", "assets/v8/home.js", "assets/v8/intro-platters.js", "assets/v8/media.js",
    "assets/v8/platter-grid.js", "assets/v8/platter-render.js", "assets/v8/platter.js",
    "assets/v8/platters.js", "assets/v8/x.js",
]
SIM = ("relationship-ontology/sim.js", "assets/en/ro-sim.js")
KEEP = {"한국어"}  # 영문판에 일부러 남기는 한글 (한국어판으로 가는 링크)


def en_path(p):
    return "assets/en/" + p[len("assets/"):]


def load_tsv(path):
    table = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        k, v = line.split("\t", 1)
        un = lambda s: s.replace("\\n", "\n").replace("\\t", "\t")
        v = "" if v == "∅" else un(v)
        v = re.sub(r"(?<=[A-Za-z])'(?=[A-Za-z])", "’", v)  # Today's → Today’s (JS 따옴표와 안 부딪히게)
        if not re.search(r"[<>]|\$\{", v):  # 글 조각이면 남은 곧은 따옴표도 둥근 따옴표로
            v = v.replace("'", "’")
            v = re.sub(r'"([^"]*)"', "“\\1”", v)
        table[un(k)] = v
    return table


def pre(src, rel, rules, errors):
    for old, new in rules.get(rel, []):
        if old not in src:
            errors.append(f"{rel}: 통째 교체할 원문을 못 찾았어요: {old[:60]}")
            continue
        src = src.replace(old, new)
    return src


def abs_urls(src):
    """/en/ 에서 열려도 같은 파일을 가리키도록 상대 경로를 / 로 시작하게 바꾼다."""
    def attr(m):
        v = m.group(3)
        if re.match(r"(/|#|[a-z]+:|\$|\{|\?)", v) or v == "":
            return m.group(0)
        return f'{m.group(1)}{m.group(2)}/{v}'
    src = re.sub(r'(\s(?:src|href|poster|data-src|action)=)(["\'])([^"\']*)', attr, src)
    src = re.sub(r'(srcset=["\'])([^"\']+)', lambda m: m.group(1) + ", ".join(
        ("/" + p.strip() if not re.match(r"(/|[a-z]+:)", p.strip()) else p.strip()) for p in m.group(2).split(",")), src)
    src = re.sub(r"(?<![\w.])url\((['\"]?)(?!/|data:|https?:|#)([\w./-]+\.(?:woff2?|otf|ttf|png|webp|jpe?g|svg|gif|avif))", r"url(\1/\2", src)
    src = re.sub(r"(['\"`(])(assets|relationship-ontology|download|privacy|terms|splup|og)/", r"\1/\2/", src)
    return src


def leftovers(src, kind):
    """번역이 안 된 채 화면에 나올 수 있는 한글 (주석 제외)."""
    out = []
    if kind == "js":
        out += [t for _, _, t in js_strings(src) if HANGUL.search(t)]
        return out
    for k, a, b in html_parts(src):
        chunk = src[a:b]
        if k == "html":
            out += [m.group(0) for m in re.finditer(r"[^<>\"']*[가-힣][^<>\"']*", chunk)]
        elif k == "script":
            out += [t for _, _, t in js_strings(chunk) if HANGUL.search(t)]
    return out


def main():
    check = "--check" in sys.argv
    table = load_tsv(I18N / "en.tsv")
    sim_table = {**table, **load_tsv(I18N / "en-sim.tsv")}
    rules = json.loads((I18N / "en-pre.json").read_text(encoding="utf-8"))
    errors, missing = [], {}
    outputs = {}

    # 스크립트
    for rel in JS:
        src = pre((ROOT / rel).read_text(encoding="utf-8"), rel, rules, errors)
        miss = []
        out = apply(src, "js", table, miss)
        out = abs_urls(out).replace("toLocaleString('ko-KR')", "toLocaleString('en-US')")
        out = out.replace("Intl.Segmenter('ko'", "Intl.Segmenter('en'")
        missing[rel] = miss
        outputs[en_path(rel)] = out
    src = (ROOT / SIM[0]).read_text(encoding="utf-8")
    miss = []
    outputs[SIM[1]] = apply(src, "js", sim_table, miss)
    missing[SIM[0]] = miss

    # 첫 화면
    src = pre((ROOT / "archive/index.html").read_text(encoding="utf-8"), "index.html", rules, errors)
    miss = []
    out = apply(src, "html", table, miss)
    missing["index.html"] = miss
    out = abs_urls(out)
    for rel in JS:  # 영문 스크립트를 부르게
        out = re.sub(r'(src=["\'])/' + re.escape(rel) + r'(\?[^"\']*)?(["\'])',
                     lambda m: f'{m.group(1)}/{en_path(rel)}{m.group(2) or ""}{m.group(3)}', out)
    out = out.replace('<html lang="ko"', '<html lang="en"', 1)
    out = out.replace("toLocaleString('ko-KR')", "toLocaleString('en-US')")
    out = re.sub(r'(<meta property="og:locale" content=")ko_KR', r"\1en_US", out)
    out = re.sub(r'(<link rel="canonical" href=")https://ditto\.place/archive/?(")', r"\1https://ditto.place/archive/en/\2", out)
    out = re.sub(r'(<meta property="og:url" content=")https://ditto\.place/archive/?(")', r"\1https://ditto.place/archive/en/\2", out)
    outputs["archive/en/index.html"] = out

    # 가운뎃점 대신 쉼표와 & (디토 문구 규칙). 원본 코드가 이어 붙이는 구분자도 영문판에서는 바꾼다.
    for rel in outputs:
        o = outputs[rel].replace(" · ", ", ").replace("<i>·</i>", "<i>&amp;</i>").replace("'<em>·</em>", "'<em></em>")
        outputs[rel] = o

    # 보고
    total = 0
    for rel, miss in missing.items():
        uniq = list(dict.fromkeys(miss))
        total += len(uniq)
        for m in uniq:
            print(f"번역 없음  {rel}  {m[:90]!r}")
    for e in errors:
        print("주의 ", e)
    left = 0
    for rel, out in outputs.items():
        kind = "html" if rel.endswith(".html") else "js"
        for t in dict.fromkeys(leftovers(out, kind)):
            if t.strip() in KEEP:
                continue
            left += 1
            print(f"한글 남음  {rel}  {t.strip()[:90]!r}")
    print(f"빠진 번역 {total}개, 남은 한글 {left}곳, 주의 {len(errors)}건")
    if check:
        return
    for rel, out in outputs.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(out, encoding="utf-8")
    print("만든 파일:", ", ".join(outputs))


if __name__ == "__main__":
    main()
