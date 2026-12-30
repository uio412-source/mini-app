# Mr. Hub — Telegram Mini App

안현정님 전용 Telegram 미니앱. 단일 `index.html`, 빌드 없음.

- 열기: https://uio412-source.github.io/mini-app/
- 구성: 시장 지표(`data/ungjup/index.json`) · 사이트 바로가기 · 인사이트 유튜브 4줄 요약(`data/ungjup/youtube_live.json`)
- 데이터는 운영 사이트 `https://mr-series.pages.dev/` 에서 읽고, 실패하면 GitHub Pages 본으로 넘어감.
- Telegram WebApp SDK 로 테마·헤더색을 맞추고, 일반 브라우저에서는 미리보기로 동작.

## 이지스탁(`easystock.html`)의 목소리

화면을 옮기면 지금 보이는 것을 요약해 읽는다. 오른쪽 위 스피커로 끄고 켠다(휴대폰에 기억). 금액 가리기를 켜면 소리로도 금액을 말하지 않는다. 화면마다 읽을 말은 `easystock.html`의 `TELL`. `mini.html`은 같은 파일이므로 한쪽을 고치면 다른 쪽에도 그대로 옮긴다.

목소리는 읽기만 하고 주문을 내지 않는다. '마지막 확인' 창에서는 무엇을 얼마나 사고파는지와 '누르면 바로 주문이 나가요'를 말한다. 목소리에서 오류가 나도 화면과 주문은 그대로 움직인다.

- **증시 소식·차트**: `.github/workflows/voice.yml`이 매시간 공개 자료를 보고 바뀐 것만 새로 만들어 `voice` 브랜치에 올린다(늘 커밋 하나). 대본 규칙은 `tools/voice/speech.py`.
- **내 돈·주문**: 밖으로 보내지 않는다. `voice/`의 숫자·이름·말 토막을 휴대폰 안에서 이어 붙인다. 잔고는 천 원 단위로 줄여 읽고, 주문 금액은 줄이지 않는다. 종목 이름은 `tools/voice/names.json`에 추가하고, `voice` 브랜치의 `b/`가 새로 만들어지면 `voice/`로 옮긴다.
- 목소리: Supertonic 3 F3(공개 모델, OpenRAIL-M, API 키 없음). 바꾸려면 `tools/voice/build.py`의 `VOICE`.
- `easystock.html`의 스크립트를 고치면 맨 위 `Content-Security-Policy`의 `sha256-…`도 새로 계산해 넣어야 화면이 열린다.
- 시험: `cd tools/voice && python3 -m unittest -v`

## 수정

`index.html` 를 고쳐 main 에 푸시하면 GitHub Pages 가 자동 배포한다.
