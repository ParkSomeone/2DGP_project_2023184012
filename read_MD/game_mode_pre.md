# 게임 모드 개발 현황 (`game_mode_pre.md`)

이 문서는 게임 모드 전체의 개발 진척도를 확인하고 관리한다. 모드 간의 흐름 설명은 각 모드별 MD로 이전할 계획이므로 이 문서에는 두지 않는다.

## 모드 목록 및 상태

| 게임 모드 | 모드 MD | 개발 파일 | 상태 | 근거 및 메모 |
|---|---|---|---|---|
| 타이틀 | `prd_MD/GameMode_title.md` | `sorce/title_mode.py` | MD 파일의 내용이 반영된 개발 진행됨 | 마우스 클릭으로 게임 시작·종료를 처리함. 설정 항목은 별도 PRD가 생길 때까지 비활성화함 |
| 로딩 | `prd_MD/GameMode_load.md` | `sorce/load_mode.py` | 개발 파일이 존재하지만 최신 MD 파일 반영안됨 | 초기 실행 후 3초가 지나면 타이틀로 전환함. 공통 리소스 선로딩은 아직 없으며 기존 오브젝트가 각 장면에서 자원을 읽음 |
| 옵션 | 없음 | 없음 | MD 파일 없음 | 전용 설계 문서와 모드 소스가 확인되지 않음 |
| 캐릭터선택 | `prd_MD/GameMode_character_select.md`, `prd_MD/charator.md`, `prd_MD/charater_type1.md`, `prd_MD/charater_type2.md` | `sorce/character_select_mode.py`, `sorce/game_progress.py`, `sorce/character_data.py`, `image/character_type1.png`, `image/character_type2.png` | 개발 파일이 존재하지만 최신 MD 파일 반영안됨 | 선택 종류에 따라 `Player`의 스프라이트와 액티브 스킬 메타데이터가 달라짐. 각 스킬의 실제 타격 모양·범위 등 종류별 효과는 추가 구현이 필요함 |
| 게임(추격) | `prd_MD/chase_stage.md`, `prd_MD/charator_pre_prd.md`, `prd_MD/charater_type1.md`, `prd_MD/charater_type2.md`, `prd_MD/skill.md`, `pre_prd_MD/stage_mode_pre_prd.md`, `read_MD/play_mode.md` | `sorce/play_mode.py`, `sorce/player.py`, `sorce/stage_ui.py`, `sorce/stage_objects.py`, `sorce/stage_config.py`, 관련 스테이지 모듈 | 개발 파일이 존재하지만 최신 MD 파일 반영안됨 | 근접·원거리 6종 액티브 동작과 종류별 조준 표시를 구현하고 미정 범위는 `stage_config.py` 임시값으로 분리함. 발도는 경로 판정 후 조준 좌표로 순간이동함. 새 게임 버튼에서만 런 데이터를 초기화하며, 추격 모드 전환 시 플레이어 주요 능력치·재화 데이터를 저장·복원함. 세이브·로드, 패시브 효과, 밸런스 검증은 미완료 |
| 스테이지 선택 | `prd_MD/GmaeMode_stage_node.md` | `sorce/stage_node_mode.py`, `sorce/game_progress.py` | 개발 파일이 존재하지만 최신 MD 파일 반영안됨 | 초기 5개 레벨, 루트의 5개 연결, 4레벨 이후 레벨 추가·화면 이동, 경로·클리어 이력 보존, 보스 종점과 직전 노드의 대체 경로를 구현함. 일반 노드 선택은 추격 모드로 연결됨. 같은 라인 필수 연결·인접 라인별 독립 25% 확률 연결과 종점 직전 대체 경로 보장을 구현함. 특수효과, 보스전 진입 및 보스전 이후 라인 감소는 미구현임 |
| 게임(보스전) | 없음 | 없음 | MD 파일 없음 | 추격 프로토타입 안의 보스 객체는 별도 보스전 모드 개발 파일로 보지 않음 |
| 강화 | `prd_MD/GameMode_upgrade.md` | 없음 | MD 파일만 존재함 | 레벨업·보물상자 획득 시 추격/보스전 화면 위에 진입해 4개 강화 분류에서 카드 3장 중 1장을 선택하고 복귀하는 규칙을 문서화함. 액티브 스킬은 강화 스택 5회마다 해당 스킬 레벨이 1 상승함. 추격 모드는 `upgrade_requested` 이벤트를 생성하지만 전용 강화 모드와 보스전 모드 연동은 아직 없음 |
| 일시정지 | 없음 | 없음 | MD 파일 없음 | 프레임워크의 모드 스택 기능은 있으나 일시정지 화면 모드는 없음 |

## 상태 정의

- **MD 파일 없음**: 해당 모드의 전용 설계 MD가 확인되지 않는다.
- **MD 파일만 존재함**: 전용 MD는 있으나 대응하는 모드 개발 파일이 확인되지 않는다.
- **MD 파일의 내용이 반영된 개발 진행됨**: 개발 파일이 있고, 현재 개발 내용이 최신 전용 MD의 범위와 규칙을 반영하고 있다.
- **개발 파일이 존재하지만 최신 MD 파일 반영안됨**: 개발 파일은 있으나 최신 전용 MD의 변경 내용이 아직 코드에 반영되지 않았다.

공통 프레임워크나 재사용 객체만 존재하는 경우에는 개별 모드의 개발 파일이 있는 것으로 세지 않는다. 상태를 변경할 때에는 확인한 MD와 개발 파일을 근거 및 메모에 기록한다.

## 목록 밖의 결과 화면

기존 흐름 초안에는 게임오버와 클리어가 언급되어 있지만, 위 모드 목록에는 독립 모드로 등록되어 있지 않다. 결과 화면을 별도 모드로 관리할지 결정한 뒤 목록에 추가한다.
