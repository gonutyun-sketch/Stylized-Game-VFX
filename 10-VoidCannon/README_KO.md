# 10 · VOID CANNON

**Dotmoss · Unity 6 URP · [English](README.md)**

![힘을 모으는 검은 태양, 푸른 육각형 방어막에 닿은 어두운 광선, 한계에서 주황색으로 달아오른 방어막](Preview.jpg)

검은 태양이 힘을 모아 어두운 광선을 쏘고, 육각형 방어막이 붉게 달아오를 때까지 파고듭니다. 프리팹은 두 개입니다. 파티클 시스템이나 스프라이트 시트를 쓰지 않고, 매 프레임 숫자 몇 개로 셰이더가 모든 것을 계산합니다. 그림은 모두 Unity에서 실시간으로 그린 화면입니다.

[Unity 패키지 내려받기](Unity/VoidCannon.unitypackage?raw=true) · [소스 보기](Unity/Assets/DOTMOSS/VoidCannon/) · [시험 결과](TEST_REPORT_KO.md) · [라이선스](LICENSE.md)

## 필요한 환경

- Unity 6, **Universal Render Pipeline 17** (Universal Renderer). Built-in 파이프라인, HDRP, 2D Renderer는 지원하지 않습니다.
- URP 에셋의 **HDR**이 켜져 있어야 합니다(기본값). Bloom은 Threshold 1.0~1.1, Intensity 0.2~0.3 정도가 잘 맞습니다.
- 그 밖에 따로 켤 설정은 없습니다. 장면의 깊이와 색이 필요하면 효과가 화면에 보이는 동안에만 스스로 요청합니다.

Windows, Direct3D 12에서 Unity 6000.6.6f1과 URP 17.6으로 시험했습니다(Forward, Forward+, Deferred+). 다른 Unity 버전, macOS, 콘솔, 모바일, WebGL, VR은 **시험하지 않았습니다.**

## 시작하기

1. [`VoidCannon.unitypackage`](Unity/VoidCannon.unitypackage?raw=true)를 가져옵니다(Assets > Import Package > Custom Package).
2. `Assets/DOTMOSS/VoidCannon/Demo/VoidCannon_Demo` 장면을 열고 Play를 누릅니다. 왼쪽 위 버튼으로 자동 연출을 끄고 직접 쏠 수 있습니다. Play를 누르지 않아도 *Demo* 오브젝트의 **Preview** 값을 움직이면 원하는 순간을 볼 수 있습니다.

내 장면에서 쓰려면:

1. `Prefabs/VoidCannon`을 장면에 놓습니다. 파란 화살표가 광선의 방향입니다. **Target**을 지정하면 알아서 조준합니다.
2. 보호할 오브젝트의 자식으로 `Prefabs/VoidShield`를 넣고 **Fit around the parent object**를 누릅니다.
3. Inspector에서 **Charge and fire**를 누릅니다. Play를 누르지 않은 상태에서도 재생됩니다(소리는 나지 않습니다).

광선은 방어막과 콜라이더에서 멈춥니다. 오브젝트의 크기를 바꾸면 효과 전체의 크기가 바뀝니다. 불꽃이 바닥을 뚫지 않게 하려면 **Ground**에 바닥을 지정하세요.

## 코드에서 쓰기

```csharp
using DOTMOSS.VoidCannon;

public VoidCannon cannon;
public VoidShield shield;

cannon.target = enemy;
cannon.Play();                              // 충전한 뒤 발사
cannon.Pulse(1.2f);                         // 에너지 파동이 광선을 타고 흐름
cannon.Stop();                              // 광선이 끝까지 흘러가며 사라짐
float damage = cannon.ContactEnergy * 50f * Time.deltaTime;

shield.Hit(hit.point, 0.3f);                // 총알 한 발, 1은 강한 타격
shield.onLimit.AddListener(shield.Break);   // 또는 "Break At Limit" 체크

// 콜라이더 없이 총알 판정
foreach (var s in VoidShield.Active)
    if (s.Raycast(ray, out float distance, out Vector3 normal)) s.Hit(ray.GetPoint(distance), 0.3f);
```

| VoidCannon | |
| --- | --- |
| `Play()` `Charge()` `Fire()` | 충전 후 발사 · 충전하고 대기 · 즉시 발사 |
| `Pulse(strength)` `Stop()` `Clear()` | 파동 · 종료 · 즉시 제거 |
| `Phase` `Charge01` `Energy` `ContactEnergy` | 지금 상태. 피해량, UI, 카메라 흔들림에 사용 |
| `HitPoint` `HitNormal` `HitShield` `HitCollider` | 광선이 닿은 곳 |
| `onFire` `onContact` `onStop` | 이벤트 |

| VoidShield | |
| --- | --- |
| `Hit(point, strength)` | 한 번의 타격 |
| `Break()` `Restore()` | 조각나며 파괴 · 처음 상태로 복구 |
| `Heat` `Presence` `IsBroken` | 0 안정 … 1 한계(직접 지정 가능) · 0 보이지 않음 … 1 완전히 보임 |
| `onActivate` `onHit` `onLimit` `onBreak` | 이벤트 |

## 자주 쓰는 설정

| 위치 | 설정 | 효과 |
| --- | --- | --- |
| 대포 | Charge Time, Fire Time, Loop | Fire Time이 0이면 `Stop()`을 부를 때까지 발사 |
| | Power | 광선의 굵기와 에너지 |
| | Quality | Low, Medium, High (아래 표 참고) |
| 방어막 | Size, Squareness | 2는 공, 5는 모서리가 둥근 상자, 10은 거의 상자 |
| | Capacity, Cooling Time | 한계까지 버티는 시간, 식는 데 걸리는 시간(초) |
| | Rest Visibility | 0이면 맞기 전에는 보이지 않음 |
| | Break At Limit, Restore After | 한계에서 부서지고, 지정한 시간 뒤 복구 |
| 공통 | Distortion, Lights, Particles/Embers | 하나씩 끌 수 있음 |

**색 바꾸기:** 머티리얼 *VC Beam*, *VC Source*, *VC Stream*의 Core Light, Inner Glow, Outer Glow와 *VC Inflow*, *VC Motes*, *VC Sparks*의 색, 그리고 조명 색(Light 오브젝트와 Inspector)을 바꾸면 됩니다. 방어막의 여섯 단계 색은 *VC Shield Front*와 *VC Shield Back*에 있습니다.

**톤 매핑:** None, Neutral, ACES를 알아보고 어느 쪽에서도 거의 같은 색으로 보이게 맞춥니다. 직접 색 보정을 하려면 `VoidCannon.KeepColors = false`를 한 번 실행하세요. 보정하지 않은 HDR 색을 그대로 내보냅니다.

## 성능

발사 중에 효과 전체(대포와 방어막)가 한 프레임에 더하는 시간입니다. GeForce GTX 1660 SUPER의 Windows 빌드에서 측정했습니다(Direct3D 12, Forward+, MSAA 4x).

| 카메라 | Low | Medium | High |
| --- | --- | --- | --- |
| 데모 화면, 1920×1080 | 1.7 ms | 2.0 ms | 2.3 ms |
| 데모 화면, 2560×1440 | 2.5 ms | 3.1 ms | 3.7 ms |
| 광선에서 3~4 m, 화면을 가득 채움, 1920×1080 | 4.6 ms | 5.8 ms | 7.3 ms |
| 같은 조건에서 방어막 바로 앞 | 6.5 ms | 7.8 ms | 9.5 ms |
| 같은 조건에서 검은 태양 바로 앞 | 6.5 ms | 8.4 ms | 10.7 ms |

효과가 화면을 많이 덮을수록 부담이 커집니다. 충전 중에는 데모 화면에서 0.4~0.8 ms였습니다. 스크립트는 프레임당 0.1 ms 미만이고 가비지를 만들지 않습니다. 세 단계는 거의 같아 보이며 High에서 필라멘트가 더 섬세합니다. 여러 대를 한꺼번에 쏘거나 카메라가 광선에 바짝 붙는다면 Medium이나 Low부터 써 보세요.

## 알아 둘 점

- Forward 렌더링은 오브젝트 하나가 받는 조명 수가 적습니다. 대포와 방어막은 조명을 최대 6개 씁니다. Forward+(새 Unity 6 프로젝트의 기본값)를 쓰거나 *Additional Lights > Per Object Limit*을 올리세요.
- HDR이 아닌 렌더 텍스처에 그리는 카메라에서는 밝은 부분이 잘립니다.
- 다른 반투명 오브젝트는 공간 왜곡의 영향을 받지 않습니다. 반투명 효과끼리는 중심 위치를 기준으로 앞뒤가 정해집니다.
- 데모의 바닥과 큐브는 영상과 맞추려고 만든 전용 셰이더를 씁니다. 내 장면에는 필요 없으며 `Demo` 폴더는 지워도 됩니다.
- 소리는 3D 사운드이고 최소 거리는 12 m입니다. 작은 효과로 쓸 때는 *Sound*와 *Sound Loop*에서 값을 줄이세요.

라이선스: `LICENSE.md`
