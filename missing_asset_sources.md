# 누락 에셋 출처 역추적 보고서

- 대상: `20171193/2D-Project-Sanabi`, 전체 이력(브랜치 6개, 커밋 293개). 현재 상태는 `master` `93d4275` 기준입니다.
- 도구:
  - `tools/unity-extract/guid_audit.py`: 프로젝트의 GUID 참조 전수 조사
  - `tools/unity-extract/package_guids.py`: 실제 패키지 소스에서 GUID 수집
- 결과 파일:

| 파일 | 내용 |
|---|---|
| `missing_asset_guids.txt` | 누락 GUID 2,831개. GUID, 그룹, 추정 유형, 사용 여부, 참조 수 |
| `missing_asset_guid_index.csv` | 참조 단위 색인(누락 GUID 6,349행 + 패키지/내장 GUID 행). 참조 파일, 객체 클래스, 소유 객체 이름, 속성 경로, fileID, type, RefCount, 횟수, 사용 여부 |
| `docs/missing-assets/missing_tile_sprite_map.csv` | Tilemap 캐시에서 추출한 "타일 에셋 GUID → 스프라이트(텍스처 GUID + fileID)" 대응표 |
| `docs/missing-assets/verified_package_guids.json` | 실제 패키지 소스에서 확인된 GUID 20개와 그 파일 경로 |

**원칙: 이 문서와 결과 파일에는 파일 이름을 만들어 넣지 않았습니다.**
- 이름이 나오는 곳은 모두 프로젝트 파일 안에 실제로 적혀 있는 문자열입니다(객체 이름, 클립 이름, 코드나 씬 안의 문자열).
- GUID와 연결된 실제 파일 이름은 원본 `.meta` 파일이 없어 **확인할 수 없습니다.**

---

## 1. 결론

1. **세 폴더의 내용은 어떤 커밋에도 들어간 적이 없습니다.**
   - 브랜치 6개, 커밋 293개 전체 이력에 이 폴더 아래 파일 경로가 하나도 없습니다.
   - 저장소에 들어간 것은 폴더의 `.meta` 3개뿐입니다.
   - 저자가 `.gitignore`에 각 폴더를 직접 추가했습니다(§2). 실수로 빠진 것이 아니라 **의도적으로 제외**한 것입니다.
2. 프로젝트가 참조하지만 저장소 어디에도 정의되지 않은 GUID는 **2,831개**입니다.
   - 실제 사용 중: 2,771개
   - 사용되지 않음: 60개
3. 이 밖에 **20개는 Unity 패키지 파일**임을 실제 패키지 소스와 대조해 확인했습니다. 저장소에 패키지가 들어 있지 않아 누락처럼 보였을 뿐입니다. 2개는 Unity 내장 리소스입니다.
4. 누락 GUID 대부분은 개별 스프라이트 이미지입니다(2,533개). 모두 `fileID 21300000`이므로 **이미지 한 장 = 스프라이트 하나** 구조입니다(시트를 잘라 쓰지 않음).
5. 타일맵(GameScene_1)의 누락 타일 에셋은 **189종**입니다. 각 타일은 정확히 하나의 개별 텍스처를 씁니다(텍스처 189장).
   - PHASE 1 매니페스트에 적은 "184종"은 제 집계 오류이며, 이 문서와 함께 수정했습니다.
6. 저장소 안에서 확인할 수 있는 실제 이름 단서
   - 오디오 클립 이름 9개(코드와 씬의 문자열)
   - 오디오를 참조하는 AudioSource 오브젝트 이름 50여 개
   - 스크립트 클래스 이름 1개(`GlitchEffect`, 코드에서 참조)
   - UGUI 컴포넌트 8종(직렬화 필드 구성으로 식별)
   - **이 단서들을 특정 GUID에 확정적으로 연결할 수 있는 데이터는 없습니다.**
7. 에셋의 **원래 출처**(직접 제작, 구매, 기타 경로)를 증명하는 데이터는 저장소 안에 없습니다.

---

## 2. Git 이력 조사 (`git log --all --full-history`)

```
git fetch --unshallow                      # 293 commits, 6 branches
git log --all --full-history -- "Assets/09. Sprites"   -> 0 commits
git log --all --full-history -- "Assets/11. Sound"     -> 0 commits
git log --all --full-history -- "Assets/99. Imports"   -> 0 commits
git log --all --full-history --name-only | grep '^Assets/(09|11|99)\.'
   -> Assets/09. Sprites.meta, Assets/11. Sound.meta, Assets/99. Imports.meta (only)
git log --all --full-history --name-only | grep -iE '\.(png|psd|jpg|wav|mp3|ogg|aseprite)$'
   -> Assets/TextMesh Pro/Sprites/EmojiOne.png (only; part of TMP essentials)
```

`.gitignore`에 규칙이 추가된 커밋(저자 Shim Jae Chun, 시간은 +0900):

| 폴더 | 추가된 규칙 | 커밋 | 날짜 | 커밋 메시지 |
|---|---|---|---|---|
| `99. Imports` | `/Assets/99. Imports` | `a13c007` | 2024-02-18 21:52 | 초기 커밋. |
| `09. Sprites` | `/Assets/09. Sprites` | `9ded620` | 2024-03-04 15:12 | Feat : add Chapter1 Level balancing, gitignore |
| `11. Sound` | `/Assets/11. Sound` | `a77f878` | 2024-03-10 15:30 | chore : gitignore |

- 각 폴더의 `.meta`는 규칙이 추가된 커밋(또는 그 머지 커밋)에서 함께 커밋되었습니다. 폴더 내용은 처음부터 무시되었습니다.
- Git LFS는 사용하지 않았습니다(`.gitattributes`는 줄바꿈과 diff 설정뿐).
- 저장소의 고아 `.meta`(대상 파일이 없는 `.meta`)는 이 세 개뿐입니다. 이 파일들에는 폴더 GUID만 있고, 하위 파일 이름은 들어 있지 않습니다.

> 정정: PHASE 1 `ASSET_MANIFEST.md`에는 "`.gitignore`에 위 폴더를 제외하는 규칙이 없다"고 썼습니다. 당시 파일 앞부분만 읽어서 생긴 **오류**입니다. 규칙은 파일 끝에 있습니다.

---

## 3. 수집 방법

1. `Assets/`와 `ProjectSettings/` 아래 YAML 파일 419개(`.unity .prefab .asset .anim .controller .mat .playable .mixer` 등)에서 `{fileID, guid, type}` 참조를 모두 수집했습니다. 외부 GUID 참조는 6,731건입니다.
2. 저장소의 모든 `.meta`에서 GUID와 경로의 대응표를 만들고, 저장소 안에서 정의된 GUID는 제외했습니다.
3. 남은 GUID를 세 가지로 분류했습니다.
   - **builtin**: Unity 내장 리소스의 고정 GUID(`0000000000000000e000…`, `…f000…`)
   - **package**: 실제 패키지 소스의 `.meta`에서 발견된 GUID(§4)
   - **missing**: 그 밖의 모든 GUID
4. 참조마다 다음을 기록했습니다.
   - 참조 파일, YAML 객체 클래스(`SpriteRenderer`, `AnimationClip`, `Tilemap` 등)
   - 소유 객체 이름(GameObject `m_Name` 또는 프리팹 인스턴스 오버라이드 이름)
   - 속성 경로. 예: `SpriteRenderer.m_Sprite`, `anim:m_Sprite@Arm/ArmRenderer`, `Tilemap.m_TileAssetArray`, `override:m_audioClip`
5. **유형 추정 근거**
   - Unity 메인 객체의 로컬 ID 규칙(`fileID = classID × 100000`)을 적용했습니다. 예: `21300000` Sprite, `2800000` Texture2D, `8300000` AudioClip, `11500000` MonoScript, `11400000` ScriptableObject/.asset.
   - 그 다음으로 속성 이름을 봤습니다. 예: `m_TileAssetArray`이면 타일 에셋입니다.
   - 근거는 CSV의 `kind_basis` 열에 남겼습니다.
6. **사용 여부 판정**
   - 출발점: `EditorBuildSettings`의 활성 씬(Title, GameScene_1, GameScene_Boss), `Resources/` 폴더, `ProjectSettings`
   - 이 출발점에서 GUID 참조를 따라가 도달할 수 있는 파일을 모두 찾았습니다.
   - 도달 가능한 파일에서 RefCount가 0보다 큰 참조가 하나라도 있으면 **USED**, 아니면 **UNUSED**입니다.
   - UNUSED 이유는 CSV `status` 열에 있습니다: `unused (file not reachable from build)` 또는 `unused (RefCount 0 slot)`.

---

## 4. 패키지 GUID 확인 (누락이 아님) — 20개

`Packages/packages-lock.json`에 적힌 버전의 실제 소스를 받아(GitHub `needle-mirror/<package>`의 버전 태그) `.meta` 4,487개의 GUID와 대조했습니다.

| 패키지@버전 | 확인된 GUID 수 | 예 (패키지 내부 경로) |
|---|---|---|
| com.unity.cinemachine@2.8.9 | 9 | `Runtime/Behaviours/CinemachineBrain.cs`, `CinemachineVirtualCamera.cs`, `CinemachineConfiner2D.cs`, `Runtime/Impulse/CinemachineImpulseSource.cs` 등 |
| com.unity.textmeshpro@3.0.6 | 5 | `Scripts/Runtime/TextMeshProUGUI.cs`, `TMP_FontAsset.cs`, `TMP_Settings.cs` 등 |
| com.unity.inputsystem@1.4.4 | 3 | `PlayerInput.cs`, `InputSystemUIInputModule.cs`, `DefaultInputActions.inputactions` |
| com.unity.2d.tilemap.extras@2.2.4 | 1 | `Runtime/Tiles/RuleTile/RuleTile.cs` (`02. Tilemap/RuleTile/*.asset`의 스크립트) |
| com.unity.timeline@1.6.4 | 2 | `Runtime/TimelineAsset.cs`, `Editor/inspectors/TimelineProjectSettings.cs` |

전체 목록은 `docs/missing-assets/verified_package_guids.json`에 있습니다.

**확인하지 못한 패키지**
- `com.unity.ugui@1.0.0`, `com.unity.visualeffectgraph@12.1.10`은 Editor 내장(builtin) 패키지라 미러 태그가 없습니다.
- `Unity-Technologies/uGUI` 저장소의 최신 태그(2018.4.3f1)에는 `.meta`가 없습니다.
- 따라서 이 두 패키지의 GUID는 "missing"으로 남겨 두고, §8에서 직렬화 필드로 식별한 결과를 따로 적었습니다.

---

## 5. 누락 GUID 분류 — 2,831개

| 추정 유형 | GUID 수 | USED | UNUSED |
|---|---:|---:|---:|
| Sprite (`fileID 21300000`, 이미지 한 장 = 스프라이트 하나) | 2,533 | 2,492 | 41 |
| Tile 에셋 (`Tilemap.m_TileAssetArray`, `fileID 11400000`) | 205 | 189 | 16 |
| AudioClip (`fileID 8300000`) | 64 | 64 | 0 |
| Texture2D (`fileID 2800000`, 머티리얼 `_MainTex`와 조준 스프라이트) | 10 | 8 | 2 |
| MonoScript (`fileID 11500000`, §8) | 9 | 8 | 1 |
| 가져온 파일의 하위 에셋, 유형 불명 (VFXManager 셰이더 4개) | 4 | 4 | 0 |
| Material (`fileID 2100000`) | 2 | 2 | 0 |
| AnimationClip (`fileID 7400000`, `Justice_Weakness.controller`의 `CommaStart` 상태) | 1 | 1 | 0 |
| Shader (`fileID 4800000`, Main Camera의 글리치 컴포넌트 `Shader` 필드) | 1 | 1 | 0 |
| ScriptableObject/.asset (VFXManager `m_RuntimeResources`) | 1 | 1 | 0 |
| Sprite (텍스처의 하위 스프라이트) | 1 | 1 | 0 |
| **합계** | **2,831** | **2,771** | **60** |

> 타일 텍스처(타일 스프라이트가 들어 있는 텍스처) 205개는 위 "Sprite" 행에 포함되어 있습니다. `missing_asset_guids.txt`에서는 `tile-texture` 그룹으로 따로 표시했습니다.

### 5.1 스프라이트 GUID를 참조하는 위치 (참조 파일 폴더별, GUID 수)

| 참조 위치 | GUID 수 | 비고 |
|---|---:|---|
| `04. Animation/02. Enemy` (보스, Trooper, Turret, VFX 클립) | 960 | 애니메이션 프레임 |
| `04. Animation/01. Player` | 697 | 애니메이션 프레임 |
| `01. Scenes/GameScene` (씬에 직접 배치한 SpriteRenderer) | 280 | 배경, 소품 |
| `04. Animation/03. Platform` (레일카, 무버 등) | 224 | |
| `04. Animation/00. Chapter` | 189 | |
| `02. Tilemap/*` (RuleTile, Ground/DamageGround 프리팹) | 236 | 빌드에서 도달 불가 → UNUSED 포함 |
| `PergeStart.anim`, `CommaLoop/End.anim` (Assets 루트) | 89 | |
| `04. Animation/04. UI` | 49 | |
| 그 외 (프리팹, 매니저, 오브젝트 애니메이션) | ~80 | |

한 GUID가 여러 곳에서 참조되므로 합계는 GUID 수와 다릅니다.

---

## 6. 타일 (최우선 항목)

GameScene_1의 Tilemap "Ground"(레이어 Ground)를 다시 집계했습니다.

| 항목 | 값 |
|---|---|
| `m_TileAssetArray` 슬롯 | 190 (빈 슬롯 1 + 타일 GUID **189**) |
| RefCount > 0인 타일 GUID | 189 (모두 사용 중) |
| RefCount 합계 | 13,130 (= 배치된 타일 수) |
| `m_TileSpriteArray` 텍스처 GUID | 189 |
| 타일당 스프라이트 | 모든 타일이 정확히 1개, 모두 `fileID 21300000` |

- **타일 1종 = 개별 텍스처 1장**입니다. 189장의 개별 이미지에서 만든 타일입니다.
- 타일 GUID와 텍스처 GUID의 대응은 `docs/missing-assets/missing_tile_sprite_map.csv`에 있습니다. 이 대응표는 Tilemap의 `m_TileIndex`/`m_TileSpriteIndex` 캐시에서 추출한 **실제 데이터**입니다.
- 텍스처나 타일 GUID 쪽에 파일 이름 정보는 없습니다.

그 밖의 타일맵:

| 파일 | 타일 GUID | 배치 수 | 사용 여부 |
|---|---:|---:|---|
| `02. Tilemap/Ground.prefab` | 64 | 177 | 빌드에서 도달 불가 → UNUSED |
| `02. Tilemap/DamageGround.prefab` | 145 | 145 | 빌드에서 도달 불가 → UNUSED |
| `01. Scenes/TestScene.unity` | 3 | 825 | 빌드에 없음. RuleTile이라 한 타일이 여러 스프라이트를 씀 |

- 여러 타일맵에 같은 GUID가 겹치므로, 누락 타일 GUID는 모두 합쳐 **205개**입니다(USED 189 / UNUSED 16).
- `02. Tilemap/RuleTile/*.asset`(7개)은 저장소에 **있는** 파일이고, 스크립트는 패키지 RuleTile입니다. 이 파일들이 참조하는 스프라이트 31개는 누락이며, 빌드에서 도달할 수 없습니다.

---

## 7. 오디오 — AudioClip GUID 64개 (전부 USED)

| 참조 방식 | 건수 |
|---|---:|
| `AudioSource.m_audioClip` | 56 |
| 프리팹 인스턴스 오버라이드 `m_audioClip` | 5 |
| `SoundManager.prefab` 배열 `bgm` | 6 GUID |
| `SoundManager.prefab` 배열 `amb` | 3 GUID |

**AudioClip을 참조하는 오브젝트 이름**은 클립 파일 이름이 아니라 GameObject 이름입니다.

`SFX_AttackReady, SFX_CeilingStick, SFX_CeilingStickStart, SFX_CloackingEnd, SFX_CloackingStart, SFX_Connecting, SFX_Damaged, SFX_Dash, SFX_DashAttack, SFX_DashBoss, SFX_Death, SFX_DeathByDeadZone, SFX_Disconnecting, SFX_FallBody, SFX_Flights, SFX_Footstep, SFX_Footstep2, SFX_GrabEnd, SFX_GrabSword, SFX_Grabbed, SFX_Hit, SFX_Hit2, SFX_HookShoot, SFX_Jump, SFX_Justice, SFX_Landing, SFX_Parrying, SFX_PowerOn, SFX_PunchReady, SFX_PunchSwing, SFX_PunchWhoosh, SFX_RopeForce, SFX_Slash, SFX_Spark, SFX_SwingSword, SFX_WallClimb, SFX_WallClimbStepA, SFX_WallClimbStepB, SFX_WallJump, SFX_WallSliding, SFX_WeaknessBreak, SFX_WingsOn, SFX_overdrive, Crak1, Crak2, Spark1–4, MagoWelcome, SavePoint, SavePoint (1), Player_SNB, Audio Source, SoundManager, UIManager`

**실제 AudioClip 파일 이름(확장자 제외)으로 확인된 문자열**
- `SoundManager.OnEnable()`은 `AudioClip.name`을 사전 키로 등록하고, `PlaySound(type, name)`은 그 이름으로 클립을 찾습니다. Unity에서 `AudioClip.name`은 에셋 파일 이름(확장자 제외)입니다.
- 따라서 아래 문자열은 `bgm`/`amb` 배열에 있는 클립 중 하나의 파일 이름으로 **의도된** 값입니다.

| 문자열 | 위치 |
|---|---|
| `Title_Loop`, `BossScene`, `Boss_Intro`, `Boss_Loop` (BGM) | C# 코드 리터럴 |
| `Scene2_Rumble`, `Scene2_CarRail` (AMB) | C# 코드 리터럴 |
| `Scene1_Intro` (introBGM), `Scene1_Loop` (loopBGM), `Scene1_Raining` (loopAMB[0]) | `GameScene_1.unity`의 직렬화 값 |

- `PlaySound`는 키가 없으면 조용히 돌아가므로, 이 이름의 클립이 실제로 배열에 있었는지는 **확인할 수 없습니다.**
- 이 이름과 `bgm`/`amb` 배열의 GUID 9개를 1:1로 연결할 데이터도 **없습니다.**

---

## 8. 스크립트 — 패키지로 확인되지 않은 MonoScript GUID 9개

컴포넌트의 직렬화 필드 이름은 씬과 프리팹에 실제로 기록된 데이터입니다.

| GUID | 사용처 | 직렬화 필드 | 식별 결과 |
|---|---|---|---|
| `fe87c0e1cc204ed48ad3b37840f39efc` | UI 오브젝트 90곳 | `m_Sprite, m_Type, m_FillMethod, m_FillAmount, m_PreserveAspect …` | UGUI `Image`의 필드 구성 |
| `0cd44c1031e13a943bb63640046fad76` | Canvas 7곳 | `m_UiScaleMode, m_ReferenceResolution, m_ScreenMatchMode …` | UGUI `CanvasScaler` |
| `4e29b1a8efbd4b44bb3f3716e73f07ff` | Button 6곳 | `m_Navigation, m_Transition, m_TargetGraphic, m_OnClick` | UGUI `Button` |
| `76c392e42b5098c458856cdf6ecaaaa1` | EventSystem | `m_FirstSelected, m_sendNavigationEvents, m_DragThreshold` | UGUI `EventSystem` |
| `dc42784cf147c0c48a680349fa168899` | Canvas | `m_IgnoreReversedGraphics, m_BlockingObjects, m_BlockingMask` | UGUI `GraphicRaycaster` |
| `67db9e8f0e2ae9c40bc1e2b64352a6b4` | Slider | `m_FillRect, m_HandleRect, m_MinValue, m_MaxValue, m_WholeNumbers` | UGUI `Slider` |
| `4f231c4fb786f3946a6b90b886c48677` | EventSystem (TestScene, UNUSED) | `m_HorizontalAxis, m_SubmitButton, m_InputActionsPerSecond …` | UGUI `StandaloneInputModule` |
| `8a8695521f0d02e499659fee002a26c2` | TextGroup | `m_CellSize, m_Spacing, m_Constraint, m_ConstraintCount …` | UGUI `GridLayoutGroup` |
| `32f671244cba4024ea0304a4a384e67f` | Main Camera (GameScene_1, GameScene_Boss) | `displacementMap, Shader, intensity, flipIntensity, colorIntensity` | 아래 설명 |

- 앞의 8개는 필드 구성이 Unity UI 내장 컴포넌트와 일치하므로 **com.unity.ugui(내장 패키지)로 판단합니다.** 다만 GUID 자체는 소스로 대조하지 못했습니다(§4).
- `32f671…`
  - 프로젝트 코드는 `Camera.main.GetComponent<GlitchEffect>()`를 호출합니다(`Player.cs`, `CameraManager.cs`).
  - 그런데 `class GlitchEffect`는 **저장소 어디에도 정의되어 있지 않습니다.**
  - Main Camera에 붙은 스크립트 중 패키지로 확인되지 않은 것은 이 GUID 하나뿐입니다(`CinemachineBrain`은 확인됨).
  - 따라서 이 GUID가 `GlitchEffect` 클래스라는 것은 **코드와 씬 구성에서 나온 추론**입니다.
  - 이 스크립트가 쓰는 셰이더 GUID는 `3e43add21f79b6947a643ada4dec77f3`, 텍스처 필드는 `displacementMap`입니다.
  - 스크립트가 세 폴더 중 어디에 있었는지는 기록이 없어 확정할 수 없습니다.

---

## 9. 사용되지 않는 누락 GUID — 60개

| 원인 (참조 파일) | GUID 수 |
|---|---:|
| `02. Tilemap/DamageGround.prefab`: 어느 씬에서도 참조되지 않음 | 22 |
| `04. Animation/00. Chapter/chapter1_MagosignDisable.anim`: 어떤 컨트롤러에서도 쓰이지 않음 | 18 |
| `02. Tilemap/Ground.prefab`, `RuleTile/*.asset` | 11 |
| `05. Prefabs/03. Object/Guardrail.prefab` | 3 |
| `01. Scenes/TestScene.unity` (빌드 목록에 없음) | 3 |
| `DummyHook.prefab`, `VFX_PlayerWallSliding.prefab`, `MT_GroundCheckLine1.mat`, `MT_EnemyCheckLine1.mat` | 1씩 |

- 여러 파일에서 참조되는 GUID는 하나라도 USED 경로가 있으면 USED로 집계했습니다.
- RefCount 0 슬롯은 GameScene_1 Tilemap의 빈 슬롯 1개뿐이며, 이 슬롯에는 GUID가 없습니다.

---

## 10. 한계, 그리고 실제 파일을 찾을 수 있는 경로

- **GUID는 Unity가 에셋을 가져올 때 무작위로 만듭니다.** 파일 이름이나 내용에서 계산되지 않으므로, GUID만으로는 파일을 되찾을 수 없습니다.
- 원본 파일과 GUID를 연결하려면 **원본 `.meta` 파일**이 있어야 합니다. 다음 중 하나가 필요합니다.
  1. 원저자의 로컬 프로젝트(무시된 세 폴더와 그 `.meta`)
  2. 같은 프로젝트의 `Library/` 캐시(`Library/` 역시 `.gitignore`로 제외됨)
  3. 에셋이 `.unitypackage`나 Asset Store 패키지에서 왔다면 그 패키지(`.unitypackage`는 GUID를 보존함). 다만 어떤 패키지였는지 가리키는 데이터는 저장소에 없습니다.
- 원본 파일을 받게 되면 `missing_asset_guids.txt`의 GUID를 받은 파일의 `.meta`와 대조해 바로 검증할 수 있습니다.
  - 재현: `python3 -I tools/unity-extract/guid_audit.py <project> <out> <package_guids.json>`
- 에셋이 **어디서 왔는지**(직접 제작, 구매, 기타)를 증명하는 단서는 저장소 안에 없습니다. 이 문서는 출처에 대해 추측하지 않습니다.

---

## 11. 재현 절차

```bash
git clone https://github.com/20171193/2D-Project-Sanabi src && git -C src fetch --unshallow
# package sources at the locked versions (needle-mirror)
git clone --depth 1 --branch 2.8.9 https://github.com/needle-mirror/com.unity.cinemachine pkgs/com.unity.cinemachine@2.8.9
#   ... same for textmeshpro@3.0.6, inputsystem@1.4.4, timeline@1.6.4, 2d.tilemap.extras@2.2.4,
#       visualscripting@1.8.0, 2d.animation@7.0.9
python3 -I tools/unity-extract/package_guids.py pkgs/package_guids.json pkgs/*@*
python3 -I tools/unity-extract/guid_audit.py src out pkgs/package_guids.json
```
