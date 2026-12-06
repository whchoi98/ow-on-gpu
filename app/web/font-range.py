#!/usr/bin/env python3
"""src/fonts.css를 만든다. 나눔스퀘어OTF의 @font-face 두 개와 그 unicode-range가 들어간다.

usage: uv run --no-project --with fonttools --with brotli python font-range.py

나눔스퀘어OTF는 cmap에 올린 글자 가운데 일부에만 모양이 있다. 나머지는 폭만 있는 빈 글리프여서 브라우저가
이 글꼴에 글자가 있다고 보고 대체 글꼴로 넘어가지 않는다. unicode-range에 모양이 있는 글자와 공백 문자만 적어
그 밖의 글자는 font-family의 다음 글꼴이 그리게 한다. 글꼴 파일은 고치지 않는다.
글꼴 파일을 바꾸면 다시 실행하고 fonts.test.mjs로 확인한다.
"""
import unicodedata
from pathlib import Path

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

SRC = Path(__file__).resolve().parent / "src"
FACES = [("NanumSquareOTF-Bold.woff2", "100 700"), ("NanumSquareOTF-ExtraBold.woff2", "800 900")]
# 모양이 없어야 맞는 글자: 공백, 줄과 문단 구분, 제어, 서식 문자. 이 글꼴의 폭을 그대로 쓰도록 범위에 넣는다.
BLANK_BY_DESIGN = {"Zs", "Zl", "Zp", "Cc", "Cf"}

HEADER = """/* 이 파일은 font-range.py가 만든다. 손으로 고치지 않는다.

   글자는 나눔스퀘어OTF Bold로 그리고, 강조만 ExtraBold로 그린다.
   굵기 700까지는 Bold 파일이, 800부터는 ExtraBold 파일이 받는다. 그래서 본문은 400이나 500으로 두고
   강조는 800으로 적는다. 700과 800은 두 파일의 실제 굵기와 같아서, 이 글꼴을 기준으로 그린
   flow-map.svg(본문 700, 제목 800)가 그대로 맞는다.
   방문자 장비에 글꼴이 없어도 같게 보이도록 파일을 함께 올린다. 네이버가 배포한 OTF를 WOFF2로 압축만 했고
   글자 집합은 줄이지 않았다(줄이면 OFL의 수정본이 되어 이 이름을 쓸 수 없다). 라이선스 전문은
   public/fonts/OFL-NanumSquare.txt에 있다.

   unicode-range를 적는 이유: 이 글꼴은 cmap에 {listed:,}자를 올려 두었지만 모양이 있는 글자는 {drawn:,}자다.
   나머지(한자 전부, 한글 음절 11,172자 가운데 {hangul_blank:,}자, U+2022와 U+2248 같은 기호)는 폭만 있는 빈 글리프라서,
   범위를 적지 않으면 브라우저가 대체 글꼴로 넘어가지 않고 빈칸을 그린다. Chromium은 비밀번호를 U+2022로
   가리므로 비밀번호 입력창에 아무것도 보이지 않았다. 범위에는 모양이 있는 글자와 공백 문자만 있다. */
"""

FACE = """@font-face {{
  font-family: "NanumSquareOTF";
  src: url("./fonts/{file}") format("woff2");
  font-weight: {weight};
  font-style: normal;
  font-display: swap;
  unicode-range: {ranges};
}}
"""


def survey(path):
    """글꼴의 cmap에서 (이 글꼴로 그릴 글자, 모양이 있는 글자 수, cmap의 글자 수, 모양이 없는 한글 음절 수)를 센다."""
    font = TTFont(path)
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    usable, drawn, hangul_blank = set(), 0, 0
    for code, name in cmap.items():
        pen = RecordingPen()
        glyphs[name].draw(pen)
        if pen.value:
            drawn += 1
            usable.add(code)
        elif unicodedata.category(chr(code)) in BLANK_BY_DESIGN:
            usable.add(code)
        elif 0xAC00 <= code <= 0xD7A3:
            hangul_blank += 1
    return usable, drawn, len(cmap), hangul_blank


def unicode_range(codes):
    runs = []
    for code in sorted(codes):
        if runs and code == runs[-1][1] + 1:
            runs[-1][1] = code
        else:
            runs.append([code, code])
    return ", ".join(f"U+{low:X}" if low == high else f"U+{low:X}-{high:X}" for low, high in runs)


def main():
    surveys = [survey(SRC / "fonts" / file) for file, _ in FACES]
    _, drawn, listed, hangul_blank = surveys[0]
    css = HEADER.format(listed=listed, drawn=drawn, hangul_blank=hangul_blank)
    for (file, weight), (usable, *_) in zip(FACES, surveys):
        css += "\n" + FACE.format(file=file, weight=weight, ranges=unicode_range(usable))
    (SRC / "fonts.css").write_text(css, encoding="utf-8")
    for (file, _), (usable, drawn, listed, _) in zip(FACES, surveys):
        print(f"{file}: cmap {listed}자, 모양이 있는 글자 {drawn}자, 범위에 넣은 글자 {len(usable)}자")


if __name__ == "__main__":
    main()
