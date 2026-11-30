# 나리 대시보드

김포·수원 영통동 날씨와 미세먼지, 택배 배송 현황, 오늘 챙길 것을 한 화면에서 보는 대시보드입니다.
수원 쪽 날씨는 영통동 기준(`Yeongtong-dong, Suwon, Gyeonggi-do, South Korea`)이고, 대기질은 AirKorea 영통동 측정소 값을 씁니다.
아이소메트릭 방(수수, 창문, 모니터, 메모보드, 택배 상자)은 직접 그린 SVG이고, 방 안의 물건을 누르면 각 섹션으로 이어집니다.

- 주소: https://choi586.github.io/dash/
- 아이폰: 사파리로 열고 **공유 → 홈 화면에 추가** 하면 앱처럼 전체 화면으로 열립니다.

## 파일

| 파일 | 설명 |
| --- | --- |
| `index.html` | 대시보드 본체. 아이소메트릭 방 SVG와 앱 메타태그, 화면 로직이 모두 들어 있습니다. |
| `data.json` | 최신 날씨·대기질·배송 데이터. 화면은 이 파일을 캐시 없이 불러옵니다. |
| `manifest.json` | 홈 화면 웹앱 설정(PWA). |
| `icons/` | 홈 화면 아이콘(수수 ㅅ 캐릭터). |
| `room.svg` | 방 그림 원본(생성 결과). |
| `tools/update_data.py` | 날씨·대기질을 받아 `data.json`과 `index.html` 내장 기본 데이터를 갱신. |
| `tools/make_room.py` | 아이소메트릭 방 SVG 생성. |
| `tools/make_icons.py` | 앱 아이콘 PNG 생성. |

## 매일 아침 갱신

```bash
python3 tools/update_data.py          # data.json + index.html 내장 데이터
git commit -am "chore: 아침 날씨 갱신" && git push
```

`data.json`의 `deliveries`(배송)와 `slots`(관심사)는 `update_data.py`가 덮어쓰지 않고 기존 값을 이어받습니다.
배송 현황은 쿠팡 주문목록에서 확인한 값을 `deliveries`에 적어 주면 됩니다.

## 출처

- 날씨: [ Weather](https://developer.apple.com/weatherkit/data-source-attribution/) (Apple WeatherKit)
- 대기질: [AirKorea · 한국환경공단](https://www.airkorea.or.kr/)
