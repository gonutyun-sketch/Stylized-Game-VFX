# Celestial Judgment 제작 가이드

**Stylized Game VFX 004 · Painterly 3D** · Blender 5.2.2 LTS · Unity 6000.6.6f1, URP 17.6

![위는 Blender 뷰포트, 아래는 렌더링된 이펙트](Preview.jpg)

## 1. 프로젝트 소개
거대한 빛의 검이 하늘에서 만들어져 낙하하고, 지면에 꽂히며 충격파를 낸 뒤 빛으로 부서집니다. 길이는 6초(360프레임, 60fps)입니다. 편집 가능한 Blender 씬과, 같은 메시·셰이더·타이밍을 실시간으로 재생하는 Unity URP 프리팹으로 제공합니다.

## 2. 아트 디렉션
- 검은 금속이 아니라 빛입니다. 좌우로 나뉜 결정과 가운데 코어 사이의 틈이 실루엣을 지켜 줍니다.
- Bloom은 약하게 쓰고 밀도, 가장자리, 면으로 형태를 보여 줍니다.
- 에너지는 곧게 떨어지고 곧게 퍼집니다.
- 검 주변의 어두운 공간이 빛기둥에 검이 묻히지 않게 합니다.

![주요 프레임](Screenshots/Timeline_Frames.jpg)

## 3. 색상 팔레트
코어 `#FFF6D6`, `#FFFDF4` · 금색 `#F5CB68` · 호박색 `#D99A35` · 청동색 `#93622C` · 하늘색 `#B9D5F5`

## 4. 레이어 구조
Divine Core(검 본체), Blade Aura(검을 감싼 빛), Celestial Veils(빛의 막), Ground Seal(지면 문양), Energy Streams(모여드는 흐름), Descent Trail(낙하 궤적), Impact Flash(충돌 섬광), Light Pillar(빛기둥), Ground Shockwave(충격파), Divine Fragments(결정 파편), Residual Energy(잔류 에너지), Dynamic Lighting(조명)까지 12개입니다. Blender 컬렉션과 Unity 레이어 스위치의 이름이 같습니다.

## 5. 마법검 모델링
모든 정점은 `forms.py`가 계산합니다. `width(s)`가 검신의 윤곽, `gap(s)`가 좌우 결정 사이의 간격입니다. `width`의 숫자를 바꾸고 다시 빌드하면 실루엣이 바뀝니다.

![검 와이어프레임](Screenshots/Wireframe_Sword.jpg)

## 6. 지면 문양
`energy.py`의 `motif()`가 충돌 지점에서 뻗어 나가는 갈라진 빛의 날을 만듭니다. 텍스처가 아닌 실제 메시입니다.

![지면 와이어프레임](Screenshots/Wireframe_Seal.jpg)

## 7. 에너지 셰이더
Emission이 빛을 더하고, 투명 부분이 배경을 얼마나 가릴지 정합니다. 검신은 표면 뒤 세 깊이에서 흐르는 노이즈를 읽어, 얇은 곳은 푸르게 두꺼운 곳은 상아색으로 보입니다.

![검 머티리얼 노드](Screenshots/Nodes_Blade.jpg)

## 8. 파동 셰이더
금색과 하늘색 Color Ramp를 오브젝트별 값으로 섞습니다. 움직이는 형태는 Geometry Nodes가 만듭니다.

![파동 머티리얼](Screenshots/Nodes_Wave.jpg)
![파동 Geometry Nodes](Screenshots/GeometryNodes_Wave.jpg)

## 9. 마력 응축
0–117프레임입니다. 검의 양쪽이 바깥에서 돌아 들어와 코어에서 맞물립니다. 각 부품은 `dissolve` 값이 1에서 0으로 줄며 나타나므로 갑자기 튀어나오지 않습니다.

## 10. 하강과 충돌
117프레임에 낙하를 시작해 141프레임에 지면에 닿습니다. 닿는 순간까지 계속 가속합니다. 충돌 직전 검이 좁고 길어졌다가, 충돌 후 눌리고 안정됩니다.

![타임라인](Screenshots/Timeline_Blender.jpg)
![충격파 와이어프레임](Screenshots/Wireframe_Impact.jpg)

## 11. 결정 파편
시뮬레이션 캐시가 없습니다. `rigs.py`의 `burst()`가 시간만으로 위치를 계산하므로 어느 프레임을 열어도 결과가 같습니다.

![파티클 Geometry Nodes](Screenshots/GeometryNodes_Particles.jpg)

## 12. 동적 조명
검, 충돌, 하늘, 빛기둥, 지면의 조명 5개를 씁니다. 충돌 조명은 1–2프레임 만에 최고점에 오른 뒤 빠르게 줄어듭니다. 뒤쪽의 차가운 조명이 화면 전체가 노랗게 되는 것을 막습니다.

## 13. Blender 작업 방법
1. Blender 5.2.2 LTS에서 `CelestialJudgment.blend`를 엽니다. 다른 버전은 미검증입니다.
2. Space로 재생하거나 타임라인 마커로 이동합니다.
3. `Source` 폴더에서 다음 명령으로 씬 전체를 다시 만들 수 있습니다.

```
blender -b --factory-startup -P build.py -- MyScene.blend
```

최종 화면은 1080×960 패널 두 개입니다. 아래는 EEVEE 64샘플 렌더링, 위는 실제 Blender 뷰포트이며 업스케일은 하지 않았습니다.

## 14. Unity 설치
Windows, Direct3D 12, Unity 6000.6.6f1, URP 17.6에서 검증했습니다.

1. URP 프로젝트를 엽니다.
2. `Unity/Assets/CelestialJudgment` 폴더와 `CelestialJudgment.meta`를 프로젝트의 `Assets`에 복사합니다. `.meta` 파일도 함께 유지합니다.
3. URP 에셋에서 **Depth Texture**와 **HDR**을 켭니다. 4x MSAA를 권장합니다.
4. `Demo/CelestialJudgment_Demo.unity`를 열고 Play를 누릅니다.

![Unity 실행 화면](Screenshots/Unity_Game.jpg)

## 15. 프리팹 사용
`CelestialJudgment.prefab`을 지면에 놓으면 검이 프리팹 원점에 꽂힙니다. 높이는 약 22유닛이 필요합니다.

```csharp
fx.Play();          // 처음부터 재생
fx.Seek(2.35f);     // 충돌 시점으로 이동(초)
fx.ResetEffect();   // 멈추고 숨김, 같은 인스턴스 재사용 가능
```

`On Impact`는 충돌할 때, `On Finished`는 끝날 때 한 번 호출됩니다.

![Inspector](Screenshots/Unity_Inspector.jpg)

## 16. 색상, 크기, 속도 변경
- **Size**: 조명을 포함한 전체 크기
- **Speed**: 재생 속도
- **Aftermath Duration**: 충돌 이후 구간만 늘림
- **Recolour, Warm Colour, Cool Colour**: 금색과 하늘색을 다른 색으로 교체
- **Brightness, Highlight Control**: 밝기와 겹친 부분의 디테일. 밝은 씬에서는 Highlight Control을 올립니다.

## 17. 성능
GTX 1660 SUPER, i5-9400F, 16GB RAM, 1920×1080, Direct3D 12, 개발 빌드, 4x MSAA에서 측정했습니다. 전체 프레임의 GPU 시간(ms)입니다.

| 설정 | 중앙값 | 95% | 99% |
| --- | --- | --- | --- |
| 이펙트 없음 | 0.73 | 0.74 | 0.75 |
| High | 1.71 | 3.52 | 4.00 |
| Medium | 1.20 | 2.06 | 2.48 |
| Low | 1.01 | 1.62 | 1.90 |
| High 3개 동시 | 3.13 | 7.26 | 8.30 |

테스트 씬은 거의 비어 있으며, 카메라가 가까우면 비용이 늘어납니다.

## 18. 알려진 제한사항
- 다른 Unity 버전과 그래픽 API, 모바일, VR, Unreal, Godot은 미검증입니다.
- Built-in 파이프라인과 HDRP는 지원하지 않습니다.
- 어둡거나 중간 밝기의 배경에서 가장 잘 보입니다.
- 지면 빛은 평평한 바닥을 기준으로 합니다.
- Blender 렌더의 화면 왜곡은 Unity 버전에 없습니다.

## 19. 저작권과 라이선스
Blender 스크립트(`Source/*.py`)는 GPL-3.0-or-later, 나머지는 Celestial Judgment Asset License v1.0입니다. 출처를 표시하면 상업용 게임에 사용할 수 있고, 에셋 자체의 유료 판매는 금지합니다. 자세한 내용은 [LICENSE.md](LICENSE.md)를 확인하세요.

출처 표기: **Celestial Judgment — Painterly 3D**

코드, 절차적 디자인, 반복 개선, 테스트와 문서 작성에 AI(Claude)의 도움을 받았습니다. 외부 모델, 텍스처, 이미지, 영상은 사용하지 않았습니다.
