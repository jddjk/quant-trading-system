# 원격 에이전트 런처 (`_agent/`)

이 PC를 **항상 켜져 있는 작업 기계**로 만들어, 휴대폰이나 밖에서 Claude Code로 작업을 지시하고
로컬에서는 백테스트로 계속 검증하게 하는 폴더입니다.

**원격 접속의 다리는 Claude 데스크톱 앱입니다.** 앱 설정의 *Connect new sessions to Remote Control*이 켜져 있어서,
앱이 켜져 있으면 휴대폰의 Claude 앱(Code)이나 claude.ai/code에서 이 PC의 세션에 접속할 수 있습니다.
`start_runner.bat`은 원격 접속 자체에는 필요하지 않습니다. 앱이 켜져 있는지 확인하고(꺼져 있으면 실행),
백테스트 검증 루프를 시작하는 도우미입니다.

```
휴대폰 / claude.ai/code
        │  Remote Control
        ▼
이 PC ─ Claude 데스크톱 앱  ← 원격 다리 (켜 둘 것)
      ─ 백테스트 루프         ← start_runner.bat이 시작 (커밋된 코드를 별도 worktree에서 테스트 + 백테스트)
      ─ 필요하면 클라우드로: GitHub Actions 'backtest' / Claude Code 클라우드 세션
```

## 외출 전 체크리스트

1. PC 전원 연결, 절전 *안 함* (`check_env.bat`의 *sleep* 줄이 `never`)
2. **Claude 데스크톱 앱 켜 둠** (앱을 종료하지 마세요)
3. 노트북이면 덮개 열어 둠
4. `_agent\start_runner.bat` 실행 (백테스트 루프 시작, 앱 확인). 다 뜨면 이 창은 닫아도 됩니다.

밖에서는 휴대폰 Claude 앱의 Code 탭이나 claude.ai/code에서 이 PC의 `quant-trading-system` 세션을 엽니다.
휴대폰에 이 폴더가 보이지 않으면, 데스크톱 앱에서 이 폴더로 세션을 한 번 열어 두세요.

## 시작과 종료

| 할 일 | 방법 |
|---|---|
| **시작** | `_agent\start_runner.bat` 더블클릭 |
| 시작 전에 GitHub 최신으로 받기 | `_agent\start_runner.bat -Pull` (로컬 변경이 있으면 건너뜀) |
| 백테스트 루프 없이 | `_agent\start_runner.bat -NoLoop` |
| 환경 점검만 | `_agent\check_env.bat` (설치까지 제안받으려면 `_agent\check_env.bat -Install`) |
| 백테스트 루프 종료 | `_agent\stop_runner.bat` |
| 원격 접속 끊기 | 데스크톱 앱 종료, 또는 앱에서 세션의 Remote Control 끄기 |

`start_runner.bat`이 하는 일:
1. **환경 점검** (`check_env.ps1`): git 동기화 상태, conflict 마커, `.venv`와 핵심 패키지, 데스크톱 앱,
   GitHub CLI 로그인, 절전 설정, 루프 상태. 치명적인 문제(conflict 마커, `.venv` 없음 등)가 있으면 여기서 멈춥니다.
2. **Claude 데스크톱 앱** 확인. 꺼져 있으면 실행합니다.
3. **백테스트 루프**를 최소화된 별도 창에서 시작합니다. 루프가 도는 동안 PC가 절전에 들어가지 않습니다.
4. 준비 상태를 요약해서 보여 줍니다.

### 예비: CLI Remote Control 서버 (`-CliServer`)
데스크톱 앱을 쓰지 않을 때만 쓰는 방법입니다. `start_runner.bat -CliServer`를 실행하면 이 창에서
`claude remote-control --name qts-agent` 서버를 띄웁니다. 휴대폰에서 `qts-agent`를 골라 이 폴더로 새 세션을 엽니다.
- 데스크톱 앱이 이 폴더를 서비스하고 있으면 `This folder is already served by the Claude app`(종료 코드 69)로 거절됩니다.
  쓰려면 앱 설정의 *Connect new sessions to Remote Control*을 끄고, 이 폴더 세션들의 Remote Control도 끄세요.
- CLI는 데스크톱 앱 로그인과 별개라서 한 번 로그인이 필요합니다. `_agent\check_env.bat -Install`을 실행하고
  *Sign the Claude Code CLI in ...* 질문에 `y`를 누르세요. 또는 PowerShell에서
  `. .\_agent\lib.ps1; & (Find-ClaudeCli).Path auth login`을 실행하세요.

## 로컬 백테스트 검증 루프

- **무엇을**: `agent_config.json`의 `validate_ref` (기본 `main`)에 **커밋된** 코드.
  작업 중인 파일은 건드리지 않습니다. `%USERPROFILE%\QTS\agent\src`에 별도 git worktree를 만들어 그 안에서만 돌립니다.
  그래서 저장소의 `reports/`가 바뀌지 않고, 클라우드 커밋과 충돌할 일도 없습니다.
- **언제**: 코드(`qts/`, `tests/`, `requirements.txt`)를 바꾼 커밋이 생기면 바로, 아니면 `interval_hours`(기본 12시간)마다.
  10분마다 확인합니다. paper 봇이나 문서만 바꾼 커밋으로는 다시 돌리지 않습니다.
- **걸리는 시간**: 기본 전략 6개는 딥러닝 모델 재학습 때문에 한 번에 2~3시간 걸립니다.
  **최소화된 루프 창을 닫지 마세요.** 창을 닫으면 진행 중인 검증도 함께 끝납니다(끄려면 `stop_runner.bat`).
- **무엇을 돌리나**: `pytest` 전체 → `python -m qts compare --strategies <strategies> --start <backtest_start>`.
- **판정**: 직전 실행과 비교해 Sharpe가 `regression_sharpe_drop`(0.10)보다 많이 떨어지거나 최대낙폭이
  `regression_maxdd_worse`(5%p)보다 나빠지면 `REGRESSION`, 테스트·백테스트 실패는 `FAIL`, 나머지는 `PASS`.

| 결과 | 위치 |
|---|---|
| 최신 판정 | `%USERPROFILE%\QTS\agent\LATEST.md` |
| 전체 이력 (실행 × 전략) | `%USERPROFILE%\QTS\agent\history.csv` |
| 실행별 로그·리포트 | `%USERPROFILE%\QTS\agent\runs\<시각>_<sha>\` (`SUMMARY.md`, `COMPARE.md`, `tests.log`, `compare.log`) |
| 루프 동작 기록 | `%USERPROFILE%\QTS\agent\loop.log` |

직접 한 번 돌리기:
```powershell
powershell -ExecutionPolicy Bypass -File _agent\backtest_loop.ps1 -Once -Force -Strategies v7_deep_fee,base_regime_qqq
```
`-NoTests`를 붙이면 테스트는 건너뜁니다. 첫 실행은 데이터 약 15년치를 내려받아 몇 분 더 걸립니다.

## 장시간 연구 실행 (`research.bat`)

글로벌 매크로 signal stacking, 옵션 확장, 주식 스태커의 매크로 국면 실험을 이 PC에서 오래 돌립니다.
검증 루프와는 따로 돕니다. 코드는 `%USERPROFILE%\QTS\research\src` worktree에 GitHub의 `origin/main`을
체크아웃해서 실행하므로, 작업 중인 저장소 폴더는 건드리지 않습니다.

```
_agent\research.bat                       기본 실행 (grid full, 워커 6개). 최소화된 창에서 돌고 바로 돌아옵니다
_agent\research.bat -Grid huge -Jobs 8    전체 조합 그리드 (1~2시간)
_agent\research.bat -Job options          한 가지만: gmacro | options | equity | all
_agent\research.bat -Status               진행 상황과 마지막 결과 위치
_agent\research.bat -Stop                 이 스크립트가 시작한 실행만 중지 (워커 포함)
```

- 결과: `%USERPROFILE%\QTS\research\runs\<시각>\`, 최신 요약은 `LATEST_GMACRO.md`와 `LATEST_OPTIONS.md`
- 첫 실행은 데이터를 새로 받습니다. equity 단계는 주식 패널을 처음부터 만들므로 10~20분 더 걸립니다.
- 실행 중에는 PC가 잠들지 않습니다. 창 제목은 "QTS research"입니다. 창을 닫으면 실행이 멈춥니다.
- 게시할 결과만 저장소의 `reports/gmacro/`로 옮겨 커밋합니다.

## 무거운 연산은 클라우드로

| 방법 | 언제 | 어떻게 |
|---|---|---|
| **GitHub Actions `backtest`** | 전체 전략, 긴 기간 (최대 3시간, GitHub 서버) | `powershell -ExecutionPolicy Bypass -File _agent\cloud_backtest.ps1 -Strategies a,b -Start 2010-01-04 -Watch` (GitHub CLI 필요). 결과는 GitHub의 `reports/`에 커밋되므로 끝나면 `git pull --ff-only` |
| **Claude Code 클라우드 세션** | PC가 꺼져 있어도 되는 코드 작업·분석 | claude.ai/code에서 이 GitHub 저장소로 새 세션, 또는 데스크톱 앱에서 클라우드 세션 시작. 브랜치/PR로 결과가 돌아옴 |
| 매일 paper 실행 | 자동 | `.github/workflows/paper-trade.yml` (이미 동작 중) |

## 설정 (`agent_config.json`)

| 키 | 기본값 | 뜻 |
|---|---|---|
| `remote_control_name` | `qts-agent` | `-CliServer`일 때 휴대폰에 보이는 서버 이름 |
| `state_dir` | `%USERPROFILE%\QTS\agent` | 루프 결과·worktree 위치 (저장소 밖) |
| `validate_ref` | `main` | 검증할 브랜치/ref (`origin/main`으로 바꾸면 GitHub에 올라간 코드만 검증) |
| `fetch_before_validate` | `true` | 매번 `git fetch` |
| `interval_hours` | `12` | 새 커밋이 없어도 다시 돌리는 간격 (새 데이터 반영) |
| `run_tests` | `true` | 백테스트 전에 `pytest` |
| `backtest_start` | `2016-01-04` | 백테스트 시작일 |
| `strategies` | 6개 | 로컬에서 매번 검증할 전략 (`python -m qts strategies`로 목록 확인) |
| `regression_sharpe_drop` / `regression_maxdd_worse` | `0.10` / `0.05` | 회귀 판정 기준 |
| `cloud_workflow` | `backtest.yml` | `cloud_backtest.ps1`이 실행하는 워크플로 |
| `research.dir` / `grid` / `jobs` | `%USERPROFILE%\QTS\research` / `full` / `6` | `research.bat`의 결과 위치, 기본 그리드, 병렬 워커 수 |

## 안전 규칙

- 루프는 **커밋된 코드만** 검증하고, 저장소에는 아무것도 쓰지 않습니다(커밋·푸시 없음).
- 실계좌(`qts broker ... --execute`)는 이 런처가 절대 실행하지 않습니다. 실계좌 주문은 직접 하세요(docs/TOSS_SETUP.md).
- `stop_runner.bat`은 루프가 기록한 PID와 그 자식 프로세스만 종료합니다.
