# DIMENSIONAL SHIELD · Unity 작업 가이드

## 바로 재생하기

검증 환경은 Windows, Unity **6000.6.6f1**, Built-in Render Pipeline, Gamma, Direct3D 11이다. 방벽은 Shader Model 4.5와 GrabPass를 쓴다. 기존 URP 또는 HDRP 프로젝트에 바로 가져오면 재질 호환 문제가 생길 수 있다.

1. 원본 압축을 풀고 Unity Hub에서 **UnityProject** 폴더를 연다. 다른 Built-in 프로젝트에서 시험하려면 대신 **DimensionalShield.unitypackage**를 Assets → Import Package → Custom Package로 가져온다. 두 경로 중 하나만 사용한다.
2. Project 창의 **Assets/DimensionalShield/Sanctuary.unity**를 열고 Game 뷰를 9:16으로 설정한 뒤 Play를 누른다. 런타임에 메시와 반사 카메라가 생성된다. 편집 화면에서는 방벽이 비어 보일 수 있다.
3. PROCESS를 보려면 재생을 멈추고 Eight second loop 오브젝트의 Chamber → Technical을 켠 후 다시 시작한다. 와이어용 삼각형 좌표를 시작할 때 만든다. FINAL로 복귀할 때도 같은 순서를 사용한다.
4. **Arena.unity**에서는 A로 자동 연사를 끄거나 켠다. 방벽을 왼쪽 클릭하면 강도 0.74, 오른쪽 클릭하면 1.30으로 반응한다. Space로 해제하거나 다시 전개한다. 뒤쪽 기둥은 굴절 정도를 확인하는 기준물이다.

## 프리팹 연결

**DimensionalShield.prefab**을 씬에 놓는다. 로컬 −Z 방향이 앞이다. 균일 스케일을 유지하고 Radius로 크기를 정한다. 실제 충돌 판정과 피해 처리는 사용하는 게임에서 담당한다. ArenaExample.Cast는 마우스 광선과 휴지 상태의 포물면을 교차해 파편이 들리는 동안에도 입력을 받는다.

```csharp
using Dotmoss;
using UnityEngine;

public sealed class BarrierDriver : MonoBehaviour
{
    [SerializeField] DimensionalShield shield;

    void Start()
    {
        shield.radius = 1.4f;
        shield.quality = DimensionalShield.Detail.Medium;
        shield.refraction = 0.8f;
        shield.glow = 1.0f;
        shield.particleDensity = 0.75f;
        shield.Show();
    }

    public void OnImpact(Vector3 hitPoint, float strength)
        => shield.Strike(hitPoint, strength);

    public void TestBurst()
    {
        shield.StrikeLocal(new Vector2(-0.28f, 0.42f), 1.1f);
        shield.StrikeLocal(new Vector2(0.51f, -0.18f), 0.7f);
    }

    public void Dismiss() => shield.Hide();
    public void Restore() => shield.Show();
}
```

BarrierDriver.cs를 별도로 만들고 씬의 방벽 인스턴스를 Shield 슬롯에 연결한다. 게임의 충돌 콜백에서 OnImpact를 호출한다. Show와 Hide는 각각 약 0.47초간 전개 상태를 바꾼다. Hide가 끝나면 하위 메시를 비활성화한다. 인스턴스는 풀링을 위해 유지된다.

| 입력 | 범위와 동작 |
|---|---|
| Strike / StrikeLocal | 월드 지점 또는 중심 기준 XY. 크기는 반지름 단위다. 가장자리에서 중심으로부터 0.94까지 제한한다. WorldPoint로 표면 좌표를 얻는다. |
| power | 0.05–1.5. 값이 커지면 면의 변위, 균열 길이, 파편과 전체 진동이 커진다. |
| radius, blue, violet | 반지름은 최소 0.05. HDR 색 두 개로 방벽의 기저색을 정한다. 투사체와 배경 팔레트는 별도다. |
| refraction, glow, particleDensity | 순서대로 0–2, 0–3, 0–2. 굴절을 0으로 해도 화면 캡처 패스는 유지된다. |
| quality | Low, Medium, Film. 변경 시 메시를 다시 만들므로 매 프레임 변경하지 않는다. 프리팹은 Medium, 영상 씬은 Film이다. |
| formOnStart | 켜면 시작할 때 결합한다. 끄면 처음부터 펼쳐져 있다. |

한 인스턴스에 최근 충돌 12개를 보관한다. 13번째 입력은 가장 오래된 충돌을 교체하며 각각 약 0.97초 후 정리된다. 일반 게임에서는 Chamber가 없는 프리팹을 사용한다. Sanctuary의 타임라인은 매 프레임 연출용 상태를 직접 평가한다.

## 소스 위치

| 파일 | 역할 |
|---|---|
| Lattice.cs, Fold.shader | 굴절면과 내부 공간, 조각별 피벗, 구조선과 외곽 장식. 충돌 위치에서 변형·균열·재결합을 계산한다. |
| DimensionalShield.cs | 상태와 최근 접촉들, 메시 구성, MaterialPropertyBlock, 기술 시각화용 삼각형 좌표. |
| Embers.cs, Sparks.shader | 투사체 궤적, 에너지 전달, 순간 광점과 파편. |
| Volley.cs | 60 Hz 기준 발사체 표. Bolt의 인수는 접촉 프레임, x, y, 강도, 각도, 접근 프레임 수 순이다. |
| Chamber.cs, Sanctum.shader, Optics.shader | 주 카메라와 반사 카메라, 무대, 환경광, 빛 번짐과 톤 매핑. |
| Editor/Film.cs, Editor/Cues.cs, Editor/GameCheck.cs | 출력, 카메라 투영 데이터, 예제 씬 생성과 측정. |

## 다시 출력하기

Unity 재생에는 FFmpeg가 필요 없다. 영상 파일로 내보낼 때만 libx264와 drawtext가 포함된 FFmpeg를 PATH에 넣거나 **DS_FFMPEG**에 실행 파일을 지정한다. 비교본은 Windows의 Segoe UI Semibold 파일을 참조하므로 설치 환경이 다르면 Film.cs의 fontfile을 수정한다. **DS_FOLDER**로 저장 폴더를 지정할 수 있다. 기본값은 프로젝트 루트의 Shots다.

작업을 저장하고 Play를 끈 뒤 **Dotmoss** 메뉴의 Render 540 preview, Render 1080 master, Render wireframe 또는 Render split comparison을 사용한다. 내보내기는 Sanctuary 씬을 다시 열며 같은 이름의 결과물을 교체한다. Build demonstration scene과 Build game example은 제작 초기화용이므로 기존 씬을 유지할 때는 누르지 않는다.

타임라인의 위치나 시각이 바뀌었다면 Unity를 닫고 프로젝트 루트에서 실행한다. 아래 예시는 UNITY_EDITOR 환경 변수에 Unity 실행 파일 경로를 지정한 PowerShell 환경 기준이다. DS_FOLDER를 변경했다면 Shots도 해당 경로로 바꾼다.

```powershell
Start-Process -FilePath $env:UNITY_EDITOR -ArgumentList @('-batchmode','-force-d3d11','-projectPath',('"' + (Get-Location).Path + '"'),'-executeMethod','Dotmoss.Editor.Film.Cues','-quit') -WindowStyle Hidden -Wait
python Tools/timeline.py Shots/trajectory.jsonl Shots
```

기본 제공 생성기는 현재 27개 충돌과 480프레임에 맞춰져 있다. 충돌 수와 길이를 바꿀 때는 Tools/timeline.py의 개수 검사, 길이 상수, 영상 인코더와 루프 시계도 함께 조정한다. 충돌 프레임은 정확한 접촉 기준이며 균열과 복구의 끝은 주요 시각 효과가 보이는 구간을 표시한다.
