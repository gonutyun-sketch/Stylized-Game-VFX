# Healing VFX 유니티 사용법

Unity 6 URP 프로젝트의 **Assets → Import Package → Custom Package**에서 HealingVFX_URP.unitypackage를 선택하고 전체를 가져오세요. 수동으로 설치할 때는 Unity/Assets/HealingVFX 폴더와 같은 이름의 meta 파일을 프로젝트 Assets에 복사하세요. 두 방법 중 하나만 사용하세요.

## 미리보기

1. 빈 3D 씬에 Assets/HealingVFX/Demo/HealingVFXGallery.prefab을 놓고 Play를 누르세요. 데모는 메인 카메라 위치를 바꾸므로 별도 씬에서 사용하세요.
2. 왼쪽부터 RisingCross, VitalPulse, LifeConvergence, EmeraldSpiral 순으로 캡슐 네 개에 효과가 반복됩니다. 카메라를 움직여 앞뒤 가림과 표면의 빛을 확인하세요.
3. 콘솔에서 누락된 참조와 셰이더 오류를 확인하세요. Bloom을 켜면 발광이 부드럽게 번집니다.

## 플레이어에 적용

Assets/HealingVFX/Prefabs에서 원하는 효과를 캐릭터 루트의 자식으로 놓고 원점을 발밑에 맞추세요. 로컬 회전은 0, 스케일은 1로 시작하고 Character Height에 로컬 기준 키를 입력하세요. 기본값은 1.838입니다. Targets에 몸체의 MeshRenderer 또는 SkinnedMeshRenderer를 직접 지정하면 장비에 빛이 번지는 것을 막을 수 있습니다. 비워 두면 부모 계층에서 자동으로 찾습니다.

컴포넌트는 `Dotmoss.HealingVFX.HealingVFXPlayer`입니다. 활성화하면 자동 재생됩니다. Play()는 재시작, Stop()은 중지, RefreshTargets()는 대상 재검색입니다. Loop를 켜면 반복되며 매 주기 끝에 Finished 이벤트가 발생합니다. 기본 재생 시간은 약 2.67초입니다. 체력이나 공격력 수치는 게임 로직에서 별도로 변경하세요.

불투명 메시를 기준으로 설계했습니다. 투명·컷아웃 재질, 셰이더 변형과 비균일 스케일에서는 표면이 어긋날 수 있습니다. 스킨 메시의 아우라는 매 프레임 CPU에서 메시를 계산합니다. 다수의 캐릭터에 적용할 때는 Aura Strength를 0으로 설정하거나 Local Light를 꺼서 비용을 줄이세요. 주변 광원 표현에는 URP 추가 조명과 조명에 반응하는 재질이 필요합니다.

## 확인 범위

두 패키지의 C#을 함께 컴파일하고 8종의 재생 데이터를 검사했습니다. 셰이더는 대체 변환 함수를 사용한 별도 문법 검사만 했습니다. Unity 편집기에서의 임포트, URP 셰이더 컴파일, 화면 재생과 성능은 미검증입니다. MP4는 Blender와 별도 렌더러로 제작했습니다. 출처 표기는 LICENSE.md를 참고하세요.
