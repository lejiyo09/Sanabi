# ASSET_MANIFEST — 원본 Unity 프로젝트 분석

- 분석 대상: `https://github.com/20171193/2D-Project-Sanabi` (`master`, 커밋 `93d4275`)
- 분석 방법: 저장소 전체를 받아 C# 85개, `.anim` 217개, `.controller` 60개, `.prefab` 79개, `.unity` 5개, ProjectSettings를 직접 파싱했습니다.
- 표기 규칙
  - **[코드]**: 원본 C# 스크립트에서 직접 확인한 사실
  - **[데이터]**: Prefab, Scene, Anim, ProjectSettings(Unity YAML)에서 추출한 수치나 정보
  - **[신규]**: 원본 자료가 없어 HTML5 버전에서 새로 설계하는 부분
- 원본 스크립트 일부는 CP949(한국어 레거시 인코딩)여서 UTF-8로 변환한 뒤 분석했습니다.

---

## 0. 가장 중요한 결론: 그림·소리 파일은 저장소에 없음

| 폴더 | 상태 |
|---|---|
| `09. Sprites` | `.meta` 파일만 있고 폴더가 없음. 스프라이트 이미지 0개 |
| `11. Sound` | `.meta` 파일만 있고 폴더가 없음. 오디오 파일 0개 |
| `99. Imports` | `.meta` 파일만 있고 폴더가 없음. 타일 팔레트, 외부 에셋 0개 |

- 저장소의 PNG는 `TextMesh Pro/Sprites/EmojiOne.png` 1개뿐입니다(Unity 기본 패키지, 게임과 무관).
- **[정정]** PHASE 1 초판에는 "`.gitignore`에 이 폴더들을 제외하는 규칙이 없다"고 적었습니다. 이는 파일 앞부분만 읽어서 생긴 오류입니다.
  - 실제로는 저자가 세 폴더를 직접 `.gitignore`에 추가했습니다(`99. Imports`는 2024-02-18 초기 커밋, `09. Sprites`는 2024-03-04 `9ded620`, `11. Sound`는 2024-03-10 `a77f878`).
  - 전체 이력(커밋 293개, 브랜치 6개)에도 이 폴더의 내용은 한 번도 커밋된 적이 없습니다.
  - 자세한 내용은 [missing_asset_sources.md](missing_asset_sources.md)에 있습니다.
- GameScene_1 타일맵이 참조하는 **타일 에셋 GUID 189종**(초판의 "184종"은 집계 오류)은 저장소 어디에도 정의되어 있지 않습니다.
  - 각 타일은 개별 텍스처 1장(텍스처 189장)을 씁니다.
  - 세 폴더 중 어디에 있었는지는 기록이 없어 확정할 수 없습니다.
  - 타일의 그림은 없지만 **타일 좌표(지형 형태)는 남아 있습니다.**
- 애니메이션 클립의 스프라이트 키프레임도 GUID만 남아 있습니다. 프레임 수와 타이밍은 추출할 수 있지만 그림은 복원할 수 없습니다.

**→ HTML5 버전의 그래픽과 사운드는 전부 새로 만듭니다.** 원작 상업 게임의 캐릭터와 배경은 복제하지 않고, 독자적인 캐릭터·적·보스 디자인을 픽셀 아트로 직접 만듭니다. 원본에서 가져오는 것은 **게임 시스템, 물리 수치, 상태 전환, 타이밍, 레벨 지형 데이터**입니다.

---

## 1. 리소스 분류 (요청된 11개 항목)

| # | 분류 | 원본에 있는 것 | 원본에 없는 것 | HTML5 처리 |
|---|---|---|---|---|
| 1 | 플레이어 스프라이트 | Prefab의 렌더러 구조(Body/Arm/Aim 분리), 콜라이더 크기 | 이미지 전부 | [신규] 독자 캐릭터 픽셀 아트 |
| 2 | 캐릭터 애니메이션 | `.anim` 클립 이름, 길이, 프레임 수, 루프 여부, Animator 상태 | 프레임 이미지 | [데이터] 타이밍 재사용 + [신규] 프레임 제작 |
| 3 | 배경·타일셋 | 타일 좌표 13,130개 | 타일 이미지 189종, 배경 이미지 | [데이터] 지형 형태 재사용 + [신규] 타일셋·배경 |
| 4 | 지형·플랫폼 | 훅 가능면 19, 벽 16, 피해 지역 9, 이동/고정/순찰/스윙 플랫폼 스크립트 | 플랫폼 이미지 | [데이터] 배치 재사용 |
| 5 | 적 | Trooper·Turret 스크립트, 수치, FSM, 스포너 | 이미지 | [코드]+[데이터] 로직 재현 |
| 6 | 보스 | 보스(Justice) FSM 14개 상태, 페이즈 데이터 2개, 약점 시스템, 처형 QTE | 이미지, `Counter` 상태 내용 | [코드]+[데이터] 재현, 디자인은 독자 보스 |
| 7 | 와이어·그래플링 | `Hook.cs`, `PlayerHooker.cs`, `HookAim.cs`, DistanceJoint2D 설정 | 체인 텍스처 | [코드]+[데이터] 물리 재현 |
| 8 | 파티클·VFX | VFX Prefab 15종의 이름과 용도, 재생 시간 | 이미지, 파티클 텍스처 | [신규] 절차적 파티클 |
| 9 | UI·아이콘 | HP 4칸 HUD 애니메이션 구조, 로프포스 HUD, QTE HUD | 이미지, 폰트(LiberationSans 제외) | [신규] |
| 10 | 사운드·음악 | AudioSource 오브젝트 이름(SFX_Jump, SFX_HookShoot 등 25종 이상), AudioMixer | 오디오 파일 전부 | [신규] WebAudio 절차적 합성 |
| 11 | 기타 오브젝트 | 세이브 포인트, 챕터 문, 레일카 8종, 보스방 기둥 | 이미지 | [데이터] 로직 재현 |

---

## 2. 전역 물리 설정 [데이터] (`ProjectSettings`)

| 항목 | 값 |
|---|---|
| 중력 (`Physics2DSettings.m_Gravity`) | **(0, −30)** 유닛/s² |
| 고정 시간 간격 (`TimeManager.Fixed Timestep`) | **0.02초 (50Hz)** |
| 속도 반복 / 위치 반복 | 8 / 3 |
| Default Contact Offset | 0.01 |
| 타일 셀 크기 | 1 유닛 (오버레이로 검증, §7) |
| 메인 카메라 Orthographic Size | 보스 씬에서 5와 9 확인. 게임 씬은 Cinemachine 설정이 Prefab 쪽에 있어 확정하지 못함 |

물리 레이어 27개: `Player, Ground, HookingPlatform, Wall, PlayerInvincible, HookingGround, DamagedGround, Enemy, EnemyBullet, PlayerHook, Boss, BossWeakness, BossAttack, CeilingChecker, PlayerGrabing, BossGroggy, DeadZone, Confiner` 외.

---

## 3. 플레이어 시스템

### 3.1 수치 [데이터] (`Player_SNB.prefab` + 씬 오버라이드)

| 필드 | 값 | 사용처 [코드] |
|---|---|---|
| Rigidbody2D mass / gravityScale / linearDrag | 1 / 1 / 0 | 회전 고정 (`m_Constraints: 4`) |
| 본체 CapsuleCollider2D | 0.747 × 2.338, offset (−0.150, −0.004) | 충돌 크기 |
| `movePower` | 60 | 지상·공중 가로 이동 힘 (`AddForce`) |
| `maxMoveSpeed` | 12 | 지상·공중 가로 속도 상한 |
| `hztBrakePower` | 30 | 입력이 없을 때 반대 방향 힘 |
| `jumpPower` | 15 | 일반 점프 (기존 vy에 **더함**) |
| `hittedJumpPower` | 15 | 피격 중 점프 (조준 방향 임펄스) |
| `climbPower` / `slidingPower` | 8 / 10 | 벽 오르기 / 미끄러지기 |
| `ropeMovePower` | 3 | 로프 매달림 중 가로 힘 |
| `currentMaxRopingPower` / `maxRopingPower` | 25 / 50 | 로프 중 가로 속도 상한 (상태를 나갈 때 50으로 재설정) |
| `ceilingMovePower` / `maxCeilingMovePower` | 30 / 10 | 천장 매달림 이동 |
| `holdingMovePower` / `maxHoldingMoveSpeed` | 15 / 8 | 적을 잡은 상태의 이동 |
| `maxHP` | 4 | 체력 |
| `drawRay_ground / wall / ceiling` | 1.38 / 0.68 / 1.42 | 바닥, 벽, 천장 레이캐스트 길이 (씬 오버라이드) |
| `MoveForce_Threshold` / `JumpForce_Threshold` | 0.1 / 0.05 | 상태 전환 임계값 (상수) |
| 사용되지 않는 필드 | `flyMovePower`(주석 처리), `vtcBrakePower`, `slowMotionTime`(0) | — |

### 3.2 이동 계산식 [코드]

- **지상 이동(Run)**: 매 고정 프레임마다 `F = moveHzt × 60`을 가한 뒤 `vx`를 ±12로 제한합니다.
  - 질량 1, 50Hz 기준으로 프레임당 Δv = 60 × 0.02 = 1.2입니다. 정지 상태에서 최고 속도까지 약 0.2초가 걸립니다.
- **제동(RunStop, 공중 무입력)**: `|vx| > 0.1`이면 반대 방향으로 30의 힘을 줍니다(마찰 대신 힘으로 감속). RunStop은 0.2초 뒤 Idle로 바뀝니다.
- **공중 제어(Jump/Fall/HookingJump)**: 지상과 같은 식(힘 60, 상한 12, 무입력 시 제동 30)을 씁니다.
- **점프**: `vy += 15`입니다. 중력 30이면 최고 높이 ≈ 15² / (2 × 30) = **3.75 유닛**, 체공 시간 ≈ 1초입니다.
- **낙하 전환**: `vy < −0.05`이고 지면에 있지 않으면 Fall로 바뀝니다(AnyState 전환).
- **벽 점프**: `v = (−바라보는 방향 × 3, 15)`, gravityScale = 1.
- **벽 타기(WallSlide)**: gravityScale = 0, 속도 0. 위/아래 입력으로 위치를 직접 `Lerp`합니다(힘을 쓰지 않음). 벽 위쪽 끝을 벗어나면 위쪽으로 임펄스 10을 줍니다.
- **착지**: 바닥 트리거에 들어가면 `vy = −0.01`(소프트 랜딩). 로프가 연결된 상태면 자동으로 해제됩니다.

### 3.3 플레이어 FSM [코드] (`PlayerFSM.cs`, 상태 21개)

`Idle, Run, RunStop, Jump, Fall, HookShoot, Roping, HookingJump, Dash, Grab, WallSlide, CeilingStickStart, CeilingStickIdle, CeilingStickMove, Damaged, DamagedDie, DeadZoneDie, Respawn, CutSceneMode, Execute`

| 전환 | 조건 |
|---|---|
| Idle → Run | `|moveHzt| > 0.1` |
| Run → RunStop | 입력 없음 |
| RunStop → Idle | 0.2초 뒤, 입력 없음 |
| Jump → Fall | `vy < −0.05` |
| Any → Fall | 공중, `vy < −0.05`, 특수 상태(로프, 벽, 그랩, 컷신 등)가 아님 |
| Fall → Idle / Run | 착지 + 입력 여부 |
| Roping → Idle | 착지 + 로프 연결 없음 |
| HookingJump → Idle | 착지 |
| WallSlide → Idle | 착지 또는 벽에서 벗어남 |

- **훅 발사 가능 상태**: `Idle, Run, RunStop, Jump, Fall` 중 하나이면서 로프 연결이나 천장 매달림 상태가 아니어야 합니다.

### 3.4 피격·사망 [코드]

- **피격**: HP를 1 깎고 Damaged 상태(`timeScale 0.5`)로 바뀝니다. 0.5초 동안 무적이고 글리치 효과가 0.3초 나옵니다. 연결된 로프는 강제로 해제됩니다.
- **피격 중 점프(HitJump)**: 속도를 0으로 만들고 조준 방향으로 임펄스 15를 줍니다. 무적과 글리치는 즉시 해제됩니다.
- **피해 지형 접촉**: 속도를 0으로 만들고 `지형.right × 12 + 플레이어.right × −5`의 임펄스를 준 뒤 피격 처리합니다.
- **HP 1에서 피격**: DamagedDie(`timeScale 0.4`, 줌 카메라)를 거쳐 2초 뒤 리스폰합니다.
- **DeadZone(추락)**: DeadZoneDie(`timeScale 0.8`)를 거쳐 1초 뒤 리스폰합니다.
- **리스폰**: 마지막 세이브 포인트 위치로 이동하고 HP를 가득 채웁니다. 페이드 후 3초 동안 입력이 잠깁니다.

---

## 4. 그래플링 시스템 (최우선)

### 4.1 구조 [코드]

1. **조준(`PlayerHooker.OnMousePos`)**
   - 매 프레임 플레이어 중심에서 마우스 방향으로 `Physics2D.Raycast`를 쏩니다. 사거리는 `rayLength = 20`입니다.
   - 레이어에 따라 대상을 구분합니다: 적·약점·그로기 보스 → `Enemy`, `HookingPlatform` → `Interactable`, 나머지 → `Ground`.
   - 가이드 라인과 도착 조준점을 표시합니다. 대상 종류마다 머티리얼과 스프라이트가 다릅니다.
   - `rayBlockObjectLM`에 막히면 조준할 수 없습니다.
   - 조준기(HookAim)는 플레이어 중심에서 조준 방향으로 **1.7 유닛** 떨어진 위치에 놓입니다. 훅의 발사 위치(muzzle)이기도 합니다.
2. **발사(`HookShoot`)**
   - 클릭을 누르면 발사합니다. 쿨다운은 `hookShootCoolTime = 0.3초`입니다.
   - 상태가 HookShoot으로 바뀌고 **플레이어 속도는 0이 됩니다.**
3. **훅 비행(`Hook.TrailRoutine`)**
   - 물리를 쓰지 않습니다. muzzle에서 레이캐스트 명중점까지 `Lerp`로 이동합니다.
   - 속도는 `trailSpeed = hookShootPower = 70` 유닛/s입니다. 소요 시간 = 거리 / 70.
   - 날아가는 도중 클릭을 떼면 연결이 취소되고 Idle로 돌아갑니다.
4. **명중 판정(도착 시 대상 레이어별)**
   - `HookingGround` → **Grip(지면 고정)**
   - `HookingPlatform`, `Enemy`, `BossGroggy` → **Grab(대상 잡기)**
   - `BossWeakness` → **Attack(약점 파괴)**
5. **Grip(로프 연결, `Hook.Connecting`)**
   - 훅 Rigidbody를 kinematic으로 고정하고 **`DistanceJoint2D`를 켭니다.**
   - `distance = min(현재 거리, maxRopeLength = 12)`로 설정한 뒤 **1을 더 줄입니다**(살짝 끌어올리는 효과).
   - 플레이어에 **위쪽 임펄스 5**를 줍니다.
   - 상태는 `Roping`, `IsJointed = true`가 됩니다.
6. **스윙(`PlayerRoping.FixedUpdate`)**
   - 가로 입력으로 `F = moveHzt × ropeMovePower(3)`를 가하고 `vx`를 ±`currentMaxRopingPower`로 제한합니다.
   - 진자 운동은 **중력(−30)과 조인트 구속을 Box2D가 직접 계산합니다.** 별도의 진자 공식은 없습니다.
7. **해제**
   - **클릭을 떼면 `HookingJump`**: 조인트를 해제하고 gravityScale = 1로 둔 뒤, 조준 방향(`hookAim.up`)으로 **임펄스 `ropeJumpPower = 8`**을 줍니다. 기존 운동량은 **유지되고 더해집니다.**
   - 착지, 벽 접촉, 피격, Fall 상태 진입 시에도 해제됩니다.
8. **RopeForce(Shift, `PlayerSkill.RopeForce`)**
   - 로프 연결 중 **연결당 1회**만 쓸 수 있습니다.
   - 바라보는 방향으로 **임펄스 10**을 주고, 가로 속도 상한을 0.5초 동안 +10 늘립니다.
   - 잔상 파티클이 나옵니다. 훅이 해제되면 다시 쓸 수 있습니다.
9. **CeilingStick(로프 중 Space, `PlayerSkill.CeilingStick`)**
   - 조인트 거리를 0.8로 줄여 고정점까지 빠르게 끌려 올라갑니다.
   - CeilingChecker가 훅 가능 천장에 닿으면 `CeilingStickIdle` 상태(중력 0)로 바뀝니다.
   - 천장을 따라 이동할 때는 힘 30, 상한 10을 씁니다. Space로 떨어집니다(`v = (moveHzt × 3, −0.5)`).
10. **Grab → Dash → 잡기(적이나 플랫폼에 명중, `PlayerSkill.Dash`)**
    - 속도 0, 중력 0, 무적 레이어로 바꿉니다.
    - 조인트 distance를 **매 프레임 `dashPower(40) × dt`씩 줄여** 대상까지 끌려갑니다.
    - 0.1에 도달하면 대상 위치로 스냅하고 `Grab` 상태가 됩니다. 대상은 `RelativeJoint2D`로 플레이어에 붙습니다.
    - 대상에는 훅 방향으로 `knockBackPower = 15`의 넉백이 가해집니다.
11. **Grab 해제(클릭을 뗌)**: `HookingJump`(임펄스 8)를 실행하고 잡은 대상의 `GrabEnd()`를 호출합니다. **적은 이때 사망**하는데, 이것이 플레이어의 유일한 공격 수단입니다.

### 4.2 DistanceJoint2D 설정 [데이터] (`Hook.prefab`)

| 항목 | 값 | 의미 |
|---|---|---|
| `m_MaxDistanceOnly` | **1** | **최대 거리만 구속합니다. 거리가 짧아지는 것은 허용하므로 로프가 느슨해질 수 있습니다.** 강체 막대가 아니라 로프입니다. |
| `m_AutoConfigureDistance` | 0 | 거리를 코드에서 직접 설정 |
| `m_Distance` (기본값) | 12 | maxRopeLength와 같음 |
| `m_EnableCollision` | 0 | 훅과 플레이어 사이 충돌 없음 |
| 훅 Rigidbody gravityScale | 0 | 훅 자체에는 중력이 없음 |

### 4.3 원본 그래플링의 한계 [코드에서 확인]

- 로프가 지형 모서리에 **감기지 않습니다**(wrap 없음). 조인트는 직선 하나입니다.
- **로프 길이를 감거나 풀 수 없습니다**(W/S 입력은 벽 타기에만 사용). 길이가 바뀌는 경우는 연결 시 −1, CeilingStick(0.8), Dash(40/s 감소)뿐입니다.
- 레이캐스트 사거리 20 > 로프 최대 길이 12입니다. 12보다 먼 곳에 걸면 연결 순간 조인트가 길이를 12로 고정하므로 플레이어가 끌려갑니다.
- 훅 비행 중에는 플레이어 속도가 0으로 고정되어 공중에 멈춥니다.

---

## 5. 적·전투 [코드]+[데이터]

### 5.1 공통

- **플레이어에게 근접 공격은 없습니다.** 공격 방법은 "훅으로 적 잡기 → Dash → 잡은 채로 이동 → 클릭을 떼서 처치" 하나입니다.
- 적 탄환(`EnemyBullet.prefab`)
  - 트리거 0.22 × 0.53, 중력 0, 5초 뒤 자동 소멸
  - 플레이어 명중 시 `(±1, 0.5) × 5` 넉백을 주고 피격 처리
- 적은 오브젝트 풀링으로 관리됩니다(`PooledObject`, `ObjectPooler`).

### 5.2 Trooper (보병)

- 수치: `attackCoolTime 5`, `attackDelay 2`, `bulletPower 5`(임펄스), 사망 후 3초 뒤 풀로 반환됩니다.
- FSM: `Detect → (Grabbed) → Die`
- 행동 루프
  1. 플레이어를 계속 조준하며 50 유닛 길이의 조준선을 표시합니다. 플레이어 쪽을 바라봅니다.
  2. 5초 대기 → 조준선을 고정(Aiming)하고 경고 마커를 표시합니다.
  3. 2초 대기 → 발사합니다.
  4. 1.5초 대기 → 다시 조준합니다.
- 잡히면 `RelativeJoint2D`로 플레이어에 붙고, 이동할 수 있습니다(`IsMoveable = true`).
- **TrooperSpawner**: `spawnCount 5`. 한 번에 1마리만 내보내고, 그 1마리가 죽으면 다음을 소환합니다(애니메이션 이벤트로 트리거).

### 5.3 Turret (포탑)

- 수치: Trooper와 같고(5 / 2 / 5), 추가로 `grabbedYPos 1.2`, 콜라이더 1.27 × 1.27입니다.
- FSM: `PopUp(3초) → Detect → (Grabbed) → Die`
- 조준과 사격 루프는 Trooper와 같습니다.
- 잡혀도 이동할 수 없습니다(`IsMoveable = false`). 플레이어가 그 자리에 매달립니다.
- **TurretSpawner**: `enabledSpawnCount 3`, `maxSpawnCount 3`. 빈 슬롯 중 무작위 위치에 생성합니다.

### 5.4 챕터(전투 구역) [코드]

- `GameChapter`: 구역에 들어가면 문이 닫히고 스포너가 켜집니다. **모든 스포너가 소진되면 문이 열리고 세이브합니다.**
- `GameChapterController`: 챕터를 순서대로 진행시킵니다. 세이브 데이터에 진행 단계(phaseNumber)를 기록합니다.

### 5.5 보스 (원본 이름 "Justice") [코드]+[데이터]

- FSM 14개 상태: `PowerOff → PowerOn → BeforeBattleMode → BattleMode(컷신) → Track ⇄ Teleport → Charge → Attack → … → Groggy → Grabbed → GrabbedEnd → PhaseChange → LastStanding`

**페이즈 데이터 [데이터]**

| 항목 | Phase 1 | Phase 2 |
|---|---|---|
| maxHp | 1 | 1 |
| moveSpeed | 5 | 8 |
| trackingTime | 5 | 2 |
| slashCount (대시 베기 전 베기 횟수) | 3 | 1 |
| slash 충전 | 2초 | 1초 |
| circle 충전 | 3초 | 1초 |
| dashSlash 충전 | 4초 | 2초 |
| teleport 지연 | 1.5초 | 0.7초 |
| 공격 후 지연 | 3초 | 2초 |

**행동 흐름**

- **Track**: 플레이어 방향으로 등속 이동합니다(물리가 아닌 `Translate`). 사거리 안에 들어오면 Charge로 넘어갑니다.
  - 판정 거리 = `attackRange − Attack_Threshold(3)`
  - `trackingTime`이 지나면 Teleport로 넘어갑니다.
- **Teleport**: 사라졌다가 지연 시간 뒤 **플레이어 위치에 나타납니다.** 공격 종류는 `CloakingSlash`(원형 베기)가 됩니다.
- **Charge**: 공격 종류별 충전 시간 동안 경고 VFX를 표시합니다. 베기와 대시 베기는 충전 중 계속 조준합니다.
- **Attack**
  - Slash: 조준 방향 베기
  - DashSlash: 조준 방향으로 임펄스 50 → 0.3초 뒤 정지
  - 원형 베기: 중심 주변 전체
  - 공격 후 지연 시간이 지나면 Track으로 돌아갑니다.
- **약점(Weakness)**
  - 3개가 보스 주위를 **반지름 5**, 120° 간격으로 회전합니다.
  - 나타난 뒤 2초가 지나야 활성화되고, 활성 상태에서만 훅으로 파괴할 수 있습니다.
- **모든 약점 파괴 → Groggy**
  - 보스 레이어가 `BossGroggy`로 바뀌어 훅으로 잡을 수 있게 됩니다(잡기 위치는 보스 위 +2.5).
  - Grabbed(`timeScale 0.7`) 상태에서 클릭을 떼면 GrabbedEnd로 넘어가 HP −1.
- **HP 0 → PhaseChange**: 다음 페이즈 데이터를 불러옵니다. 페이즈가 더 없으면 LastStanding으로 넘어갑니다.
- **LastStanding → 처형 QTE (`ExecuteController`)**
  - 1단계: 클릭
  - 2단계: 꾹 누르기(게이지 증가 속도 `dt × phase / 10`, 떼면 `dt × 2`로 감소)
  - 3단계: 타이틀로 이동
- **패링**: 약점이 아닌 보스 본체에 훅이 닿으면 패링 VFX와 함께 **훅 공격 실패** 상태가 됩니다. `hookAttackFailedTime = 5초` 동안 팔이 고장 나 훅을 쓸 수 없습니다(ArmJammed HUD).
- **보스방(`BossRoomController`)**
  - 바닥과 기둥 3열이 계속 위로 스크롤됩니다.
  - 기둥에 레일카(발판, 8종)가 붙어 나옵니다. 레일카는 보스 공격에 닿으면 파괴됩니다.

**원본에 없거나 미완성인 부분**

- `Counter` 상태와 `Justice.Counter()`는 **본문이 비어 있습니다.**
- `CircleSlash`는 어떤 코드 경로에서도 선택되지 않습니다. 실제로는 텔레포트 후의 `CloakingSlash`만 원형 베기 애니메이션을 씁니다.
- `Chapter2.unity`는 8KB짜리 빈 씬입니다.

---

## 6. 플랫폼·오브젝트 [코드]

| 오브젝트 | 동작 |
|---|---|
| `Mover` | 훅이 걸리면 시작점에서 끝점까지 `moveSpeed`로 `Lerp` 이동합니다. 훅이 해제되면 0.2초 뒤 사라지고 `respawnTime` 뒤 처음 위치에 다시 나타납니다. |
| `Patroller` | 두 점 사이를 계속 왕복합니다. 훅 가능 |
| `Holder` | 플레이어나 훅이 닿으면 아래로 `holdingYpos`만큼 가라앉습니다(70%까지는 2배 속도). |
| `SwingHook` | 체인에 매달린 고리입니다. 잡을 수 있고 이동할 수 있습니다. 훅에 맞으면 넉백됩니다(흔들림). |
| `SavePoint` | 닿으면 활성화되어 리스폰 위치와 카메라 경계를 저장합니다. |
| `RailCar` | 보스방 발판. 훅을 걸 수 있고 보스 공격에 파괴됩니다. |

---

## 7. 레벨 데이터 [데이터] → JSON 변환 완료

`GameScene_1.unity`에서 직접 추출했습니다. 추출 도구는 `tools/unity-extract/`에 있습니다.

| 파일 | 내용 |
|---|---|
| `assets/maps/source/scene1_tiles.json` | Tilemap "Ground"(레이어 Ground)의 **타일 좌표 13,130개**. 범위 x[−135, 170], y[−36, 57] = 306 × 94 셀 |
| `assets/maps/source/scene1_zones.json` | 훅 가능면 19개, 벽 16개, 피해 지역 9개의 월드 사각형(Prefab 콜라이더 × 인스턴스 스케일, 회전 반영) |
| `assets/maps/source/scene1_objects.json` | 프리팹 인스턴스 배치: TrooperSpawner 6, TurretSpawner 2, SavePoint 2, Mover 2, SwingHook 2, Holder 3, Patroller 1, BossRoomEntrance 1, 플레이어 시작점, 챕터 2, 이벤트 트리거 8 |
| `assets/maps/source/scene1_overlay.png` | 검증 이미지. 타일(회색) 위에 훅면(하늘색), 벽(노랑), 피해(빨강), 스포너, 세이브, 플랫폼을 겹친 것 |

- 오버레이에서 모든 영역이 타일 경계와 정확히 맞았습니다. **셀 크기 1, 원점 (0, 0)이 확정**되었습니다.
- 원본의 지형 구분은 **타일 종류가 아니라 별도로 배치한 콜라이더 Prefab**으로 합니다.
  - 타일 자체는 모두 `Ground` 레이어(밟을 수 있음)입니다.
  - 훅을 걸 수 있는 면은 `HookingGroundCollider`가 놓인 곳뿐입니다.
  - 벽 타기는 `WallCollider`가 놓인 곳에서만 됩니다.
- `GameScene_Boss.unity`에는 Tilemap이 없고 스크롤되는 오브젝트로 구성됩니다.

---

## 8. 애니메이션 타이밍 [데이터] (주요 클립)

샘플레이트는 대부분 60fps입니다. 아래 "프레임"은 스프라이트 키프레임 수이며, 이미지는 없습니다.

| 클립 | 길이(초) | 루프 | 프레임 |
|---|---|---|---|
| Idle | 3.0 (12fps) | ○ | 16 |
| Run | 1.6 | ○ | 40 |
| RunStop | 0.43 | × | 12 |
| Jump | 0.27 | ○ | 14 |
| Fall | 0.35 | ○ | 10 |
| HookShootStart | 0.27 | × | 4 |
| RopeStart | 0.40 | × | 15 |
| Roping | 1.27 | ○ | 31 |
| RopeJump | 0.68 | ○ | 18 |
| RopePowerJump | 0.52 | ○ | 14 |
| Dash | 0.28 | × | 34 |
| GrabIdle / GrabMove | 0.27 / 0.60 | ○ | 8 / 16 |
| SlidingUp / SlidingDown | 0.77 / 0.52 | ○ | 20 / 21 |
| CeilingStickStart / Loop | 0.35 / 0.93 | × / ○ | 5 / 24 |
| CeilingMoveLoop | 0.27 | ○ | 32 |
| Damaged | 0.35 | × | 10 |
| HeroLanding | 0.77 | × | 10 |
| PlayerRespawn | 0.55 | × | 33 |
| Trooper Detect / Die | 0.27 / 0.93 | ○ / × | 4 / 12 |
| Turret PopUp / Shooting / Die | 1.1 / 1.43 / 0.43 | × | 14 / 36 / 6 |

- 애니메이션 이벤트(`m_Events`)는 플레이어 클립에서는 발견되지 않았습니다. 스포너는 Animator의 애니메이션 이벤트로 `OnAnimationSpawn`을 호출합니다.

---

## 9. 원본 → HTML5 대응표

| 원본 (Unity) | 근거 | HTML5 재구현 | 구분 |
|---|---|---|---|
| Rigidbody2D + Box2D, 50Hz FixedUpdate | [데이터] | 자체 고정 스텝(50Hz) 물리, 누적기(accumulator) 방식 | 수치는 원본, 엔진은 신규 |
| 중력 −30, 질량 1 | [데이터] | 동일 | 원본 |
| `AddForce` / 속도 제한 / 제동력 | [코드] | 같은 식을 같은 순서로 적용 | 원본 |
| DistanceJoint2D (MaxDistanceOnly) | [데이터] | 부등식 거리 구속(로프가 팽팽할 때만 반경 방향 속도 제거, 느슨하면 자유 낙하) | 원본 동작 재현 |
| Raycast 조준(사거리 20) | [코드] | 타일 그리드 DDA 레이캐스트 + 오브젝트 AABB 레이캐스트 | 신규 구현 |
| 훅 Lerp 비행(70 u/s) | [코드] | 동일 | 원본 |
| Grip: 거리 min(d, 12) − 1, 위 임펄스 5 | [코드] | 동일 | 원본 |
| HookingJump 임펄스 8 (운동량 유지) | [코드] | 동일 | 원본 |
| RopeForce 임펄스 10, 연결당 1회 | [코드] | 동일 | 원본 |
| Dash: 조인트 길이 40/s 감소 | [코드] | 동일 | 원본 |
| CeilingStick | [코드] | 동일 | 원본 |
| 벽 타기 / 벽 점프 | [코드] | 동일 | 원본 |
| 레이어 기반 지형 구분 | [데이터] | 타일 그리드(밟기) + 영역(훅/벽/피해) | 원본 데이터 |
| Trooper / Turret / 스포너 / 챕터 문 | [코드]+[데이터] | 동일 로직, 수치 | 원본 |
| 보스 FSM, 페이즈 데이터, 약점 | [코드]+[데이터] | 동일 로직, 수치. 외형은 독자 디자인 | 로직 원본 / 그래픽 신규 |
| 보스방 스크롤 기둥 + 레일카 | [코드] | 재현 (배치 수치는 씬 데이터에서 일부 추정 필요) | 원본 + 일부 신규 |
| Cinemachine 추적 + Confiner + 블렌드 2초 | [코드] | 감쇠 추적 카메라 + 영역 경계 + 블렌드 | 신규 구현 |
| GlitchEffect, `timeScale` 연출 | [코드] | 시간 배율 + 화면 글리치 셰이딩 | 신규 구현 |
| 스프라이트 / 타일 / 배경 | **없음** | 독자 픽셀 아트(오프라인 생성 스프라이트 시트) | **신규** |
| 사운드 | **없음** | WebAudio 절차적 효과음 | **신규** |
| Animator 상태 + 클립 길이 | [데이터] | 상태 이름과 길이를 그대로 사용하는 스프라이트 애니메이터 | 타이밍 원본 / 프레임 신규 |
| 로프 감기(wrap), 길이 조절 | **원본에 없음** | 기본은 원본대로 비활성. 옵션으로만 추가 | 신규 (원본에 없다고 명시) |

---

## 10. 기술 선택

- **자체 Canvas 2D 엔진**을 씁니다(Phaser 미사용).
  - 원본은 Box2D 조인트 동작에 의존합니다. Phaser의 Arcade 물리는 거리 조인트가 없고, Matter.js는 원본 수치(힘, 임펄스, 50Hz)를 그대로 옮기기 어렵습니다.
  - 고정 50Hz 스텝을 직접 구현하면 원본 계산식을 같은 순서로 옮길 수 있습니다.
- **빌드 도구와 서버가 필요 없습니다.**
  - ES 모듈은 `file://`에서 막히므로 클래식 `<script>` 로드 방식을 씁니다.
  - 맵 데이터는 `fetch` 대신 `.js` 파일로 내보내 로컬 파일에서도 실행되게 합니다.
- **저사양 Chromebook 대응**
  - 저해상도 오프스크린 캔버스에 그린 뒤 정수배로 확대합니다(nearest-neighbor).
  - 타일은 청크 단위로 미리 렌더링합니다.
  - 파티클은 풀링합니다.
