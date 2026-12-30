#!/usr/bin/env python3
"""성경 텍스트 파일을 앱에서 읽을 수 있는 JSON으로 변환합니다.

사용법:
    python3 tools/convert_bible.py <입력.txt> <버전이름> [출력폴더]

예:
    python3 tools/convert_bible.py gaeyeok.txt gaeyeok-hangul
    python3 tools/convert_bible.py hyundaein.txt hyundaein

지원하는 줄 형식 (한 줄에 한 절):
    창1:1 태초에 ...
    창세기 1:1 태초에 ...
    [창1:1] 태초에 ...
    창 1장 1절 태초에 ...

출력:
    data/<버전이름>/index.json          책 목록과 장 수
    data/<버전이름>/01-genesis.json     책별 파일 (장 -> 절 -> 본문)

인코딩은 UTF-8과 CP949(EUC-KR)를 자동으로 감지합니다.
"""
import json
import re
import sys
from pathlib import Path

# (약어, 정식 이름, 영문 슬러그, 장 수)
BOOKS = [
    ("창", "창세기", "genesis", 50), ("출", "출애굽기", "exodus", 40),
    ("레", "레위기", "leviticus", 27), ("민", "민수기", "numbers", 36),
    ("신", "신명기", "deuteronomy", 34), ("수", "여호수아", "joshua", 24),
    ("삿", "사사기", "judges", 21), ("룻", "룻기", "ruth", 4),
    ("삼상", "사무엘상", "1-samuel", 31), ("삼하", "사무엘하", "2-samuel", 24),
    ("왕상", "열왕기상", "1-kings", 22), ("왕하", "열왕기하", "2-kings", 25),
    ("대상", "역대상", "1-chronicles", 29), ("대하", "역대하", "2-chronicles", 36),
    ("스", "에스라", "ezra", 10), ("느", "느헤미야", "nehemiah", 13),
    ("에", "에스더", "esther", 10), ("욥", "욥기", "job", 42),
    ("시", "시편", "psalms", 150), ("잠", "잠언", "proverbs", 31),
    ("전", "전도서", "ecclesiastes", 12), ("아", "아가", "song-of-songs", 8),
    ("사", "이사야", "isaiah", 66), ("렘", "예레미야", "jeremiah", 52),
    ("애", "예레미야애가", "lamentations", 5), ("겔", "에스겔", "ezekiel", 48),
    ("단", "다니엘", "daniel", 12), ("호", "호세아", "hosea", 14),
    ("욜", "요엘", "joel", 3), ("암", "아모스", "amos", 9),
    ("옵", "오바댜", "obadiah", 1), ("욘", "요나", "jonah", 4),
    ("미", "미가", "micah", 7), ("나", "나훔", "nahum", 3),
    ("합", "하박국", "habakkuk", 3), ("습", "스바냐", "zephaniah", 3),
    ("학", "학개", "haggai", 2), ("슥", "스가랴", "zechariah", 14),
    ("말", "말라기", "malachi", 4),
    ("마", "마태복음", "matthew", 28), ("막", "마가복음", "mark", 16),
    ("눅", "누가복음", "luke", 24), ("요", "요한복음", "john", 21),
    ("행", "사도행전", "acts", 28), ("롬", "로마서", "romans", 16),
    ("고전", "고린도전서", "1-corinthians", 16), ("고후", "고린도후서", "2-corinthians", 13),
    ("갈", "갈라디아서", "galatians", 6), ("엡", "에베소서", "ephesians", 6),
    ("빌", "빌립보서", "philippians", 4), ("골", "골로새서", "colossians", 4),
    ("살전", "데살로니가전서", "1-thessalonians", 5), ("살후", "데살로니가후서", "2-thessalonians", 3),
    ("딤전", "디모데전서", "1-timothy", 6), ("딤후", "디모데후서", "2-timothy", 4),
    ("딛", "디도서", "titus", 3), ("몬", "빌레몬서", "philemon", 1),
    ("히", "히브리서", "hebrews", 13), ("약", "야고보서", "james", 5),
    ("벧전", "베드로전서", "1-peter", 5), ("벧후", "베드로후서", "2-peter", 3),
    ("요일", "요한일서", "1-john", 5), ("요이", "요한이서", "2-john", 1),
    ("요삼", "요한삼서", "3-john", 1), ("유", "유다서", "jude", 1),
    ("계", "요한계시록", "revelation", 22),
]

NAME_TO_BOOK = {}
for i, (abbr, name, slug, chapters) in enumerate(BOOKS, start=1):
    info = {"order": i, "abbr": abbr, "name": name, "slug": slug, "chapters": chapters}
    NAME_TO_BOOK[abbr] = info
    NAME_TO_BOOK[name] = info

# 긴 이름부터 매칭해야 '삼상'이 '삼'보다, '요한일서'가 '요'보다 먼저 잡힌다
NAMES = sorted(NAME_TO_BOOK, key=len, reverse=True)
LINE_RE = re.compile(
    r"^\[?\s*(" + "|".join(map(re.escape, NAMES)) + r")\s*"
    r"(\d+)\s*(?:[:장]\s*(\d+)\s*절?)?\]?\s+(.+)$"
)


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp949", "euc-kr"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def convert(input_path: Path, version: str, out_root: Path) -> dict:
    books: dict[str, dict] = {}
    skipped = 0
    for line in read_text(input_path).splitlines():
        line = line.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m or m.group(3) is None:
            skipped += 1
            continue
        book_name, chapter, verse, text = m.group(1), m.group(2), m.group(3), m.group(4).strip()
        info = NAME_TO_BOOK[book_name]
        book = books.setdefault(info["slug"], {
            "order": info["order"], "name": info["name"],
            "abbr": info["abbr"], "chapters": {},
        })
        book["chapters"].setdefault(chapter, {})[verse] = text

    out_dir = out_root / version
    out_dir.mkdir(parents=True, exist_ok=True)
    index = {"version": version, "books": []}
    total_verses = 0
    for slug, book in sorted(books.items(), key=lambda kv: kv[1]["order"]):
        filename = f"{book['order']:02d}-{slug}.json"
        payload = {"version": version, **book}
        (out_dir / filename).write_text(
            json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        verses = sum(len(v) for v in book["chapters"].values())
        total_verses += verses
        index["books"].append({
            "order": book["order"], "name": book["name"], "abbr": book["abbr"],
            "file": filename, "chapters": len(book["chapters"]), "verses": verses,
        })
    (out_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"books": len(books), "verses": total_verses, "skipped_lines": skipped,
            "out_dir": str(out_dir)}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    result = convert(Path(sys.argv[1]), sys.argv[2],
                     Path(sys.argv[3]) if len(sys.argv) > 3 else Path("data"))
    print(f"완료: 책 {result['books']}권, 절 {result['verses']}개, "
          f"건너뛴 줄 {result['skipped_lines']}개 -> {result['out_dir']}")
