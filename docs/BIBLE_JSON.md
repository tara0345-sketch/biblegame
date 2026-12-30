# 성경 JSON 구조와 변환 방법

앱에서 성경을 읽으려면 본문이 JSON 파일로 있어야 합니다.
이 저장소에는 변환 도구와 구조 예시만 들어 있고, 성경 본문은 들어 있지 않습니다.
개역한글·현대인성경 등 번역본은 저작권이 있으므로, 본인이 사용할 권리가 있는
파일만 변환해서 쓰세요. 공개 저장소에 전문을 올리면 저작권 문제가 될 수 있습니다.

## 변환 방법

본인 컴퓨터에서 텍스트 파일을 준비한 뒤 실행합니다.

```bash
python3 tools/convert_bible.py gaeyeok.txt gaeyeok-hangul
python3 tools/convert_bible.py hyundaein.txt hyundaein
```

지원하는 줄 형식 (한 줄에 한 절):

```
창1:1 본문...
창세기 1:1 본문...
[창1:1] 본문...
창 1장 1절 본문...
```

인코딩은 UTF-8과 CP949를 자동으로 감지합니다.

## 결과 구조

```
data/
  gaeyeok-hangul/
    index.json          책 목록, 장 수, 절 수
    01-genesis.json     창세기
    02-exodus.json      출애굽기
    ...
    66-revelation.json  요한계시록
  hyundaein/
    ...
```

책 파일 하나는 이렇게 생겼습니다. (`data/sample.json` 참고)

```json
{
  "version": "gaeyeok-hangul",
  "order": 1,
  "name": "창세기",
  "abbr": "창",
  "chapters": {
    "1": { "1": "본문...", "2": "본문..." }
  }
}
```

## 앱에서 읽는 법

```js
const index = await (await fetch('data/gaeyeok-hangul/index.json')).json();
const genesis = await (await fetch('data/gaeyeok-hangul/01-genesis.json')).json();
const verse = genesis.chapters['1']['1'];  // 창세기 1장 1절
```

책별로 파일이 나뉘어 있어서, 필요한 책만 불러오면 앱이 가볍습니다.
