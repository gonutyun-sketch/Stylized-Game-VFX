# DIMENSIONAL SHIELD
**Dotmoss · 8초 · 60 fps · 1080 × 1920 · 무음**

방벽은 58개의 비대칭 조각이 접혀 만들어진다. 앞선 충격으로 들린 판이 제자리로 돌아오는 동안 다음 마법이 다른 면을 때린다. 가장 강한 충돌은 마지막 일격보다 앞선 245프레임에 온다. 458프레임부터 조각이 다시 열리며 다음 루프의 결합으로 이어진다.

[Unity 소스 ZIP](DIMENSIONAL_SHIELD_SOURCE.zip?raw=true) · [프리팹 패키지](DimensionalShield.unitypackage?raw=true) · [English](README.md)

## 영상 보기

| 영상 | 확인할 부분 |
|---|---|
| [PROCESS / FINAL](DIMENSIONAL_SHIELD_Process_Final_1080x1920_60FPS_Silent.mp4?raw=true) | 위아래 각각 1080 × 960. 194·197프레임의 연속 충돌과 회복을 같은 시점에서 비교한다. |
| [FINAL](DIMENSIONAL_SHIELD_Final_1080x1920_60FPS_Silent.mp4?raw=true) | 하단 반사, 굴절, 조각 사이로 보이는 내부 공간을 전체 세로 화면으로 본다. |
| [PROCESS](DIMENSIONAL_SHIELD_Process_1080x1920_60FPS_Silent.mp4?raw=true) | 실시간으로 변형되는 삼각형, 주황색 균열과 청록색 파면을 본다. |

세 파일을 반복 재생으로 열면 479프레임에서 바로 0프레임으로 돌아간다. 비교본은 각 패널의 비율에 맞춰 시야를 넓혔다. 모든 영상에서 충돌 시각은 같다.

## 사운드 작업 인계

[JSON](AUDIO_EVENT_TIMELINE.json)은 각 이벤트의 시간, 위치, 강도, 움직임, 중첩 ID를 포함한다. [큐시트](AUDIO_EVENT_TIMELINE.md) 첫 표에서 27개의 충돌을 먼저 찾을 수 있다. 한 번의 충돌은 상하단에 동시에 보인다. 같은 사운드를 두 번 배치할 필요가 없다.

프레임은 0부터 세고 구간의 끝은 제외한다. 첫 접촉 H01-HIT는 27프레임, 0.450초다. 48 kHz 작업 시 프레임 번호에 800을 곱하면 시작 샘플이 된다. 한 루프의 길이는 384,000샘플이다. 영상에 소리와 오디오 트랙을 넣지 않았다.

## 편집과 검증

- [Unity 적용 가이드](UNITY_GUIDE.md)에서 프로젝트와 프리팹 사용법을 확인한다. Unity Hub에서 UnityProject 폴더를 열고 Sanctuary 또는 Arena 씬을 선택한다.
- [품질 검증](QUALITY_REPORT.md)과 [성능 측정](PERFORMANCE_REPORT.md)에 반복 재생, 동기화, 가져오기와 성능 조건을 기록했다.
- [에셋 라이선스](LICENSE.md)와 [제작 리소스](NOTICES.md)를 확인한다. **Dimensional Shield — Dotmoss** 출처 표기 등 조건을 지키면 상업 프로젝트에 사용하고 무료로 재배포할 수 있다. 에셋 단독 판매는 금지한다.
