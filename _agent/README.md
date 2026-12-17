# 원격 에이전트 런처 (`_agent/`)

이 PC를 **항상 켜져 있는 작업 기계**로 만들어, 휴대폰이나 밖에서 Claude Code로 작업을 지시하고
로컬에서는 백테스트로 계속 검증하게 하는 폴더입니다.

```
휴대폰 / claude.ai/code
        │  Remote Control
        ▼
이 PC ─ Claude 데스크톱 앱 (기존 세션 이어서 작업)
      ─ claude remote-control 서버 'qts-agent' (휴대폰에서 이 저장소로 새 세션 시작)
      ─ 백테스트 루프 (커밋된 코드를 별도 worktree에서 테스트 + 백테스트, 결과 비교)
      ─ 필요하면 클라우드로: GitHub Actions 'backtest' / Claude Code 클라우드 세션
```

## 시작과 종료

| 할 일 | 방법 |
|---|---|
| **전부 시작** | `_agent\start_runner.bat` 더블클릭 (창은 열어 둔 채로) |
| 시작 전에 GitHub 최신으로 받기 | `_agent\start_runner.bat -Pull` (로컬 변경이 있으면 건너뜀) |
| 백테스트 루프 없이 | `_agent\start_runner.bat -NoLoop` |
| 데스크톱 앱만 (CLI 서버 없이) | `_agent\start_runner.bat -NoRemote` |
| 환경 점검만 | `_agent\check_env.bat` (설치까지 제안받으려면 `_agent\check_env.bat -Install`) |
| 백테스트 루프 종료 | `_agent\stop_runner.bat` |
| Remote Control 서버 종료 | 런처 창 닫기 또는 Ctrl+C |

`start_runner.bat`이 하는 일:
1. **환경 점검** (`check_env.ps1`): git 동기화 상태, conflict 마커, `.venv`와 핵심 패키지, 데스크톱 앱,
   Claude Code CLI와 `remote-control` 지원 여부, GitHub CLI 로그인, 절전 설정, 루프 상태.
   치명적인 문제(conflict 마커, `.venv` 없음 등)가 있으면 여기서 멈춥니다.
2. **Claude 데스크톱 앱 실행** (이미 떠 있으면 그대로). 앱 설정의 *Connect new sessions to Remote Control*이
   켜져 있으므로 앱에서 만든 세션은 휴대폰에서 이어서 볼 수 있습니다.
3. **백테스트 루프**를 최소화된 별도 창에서 시작.
4. **`claude remote-control --name qts-agent`** 서버를 이 창에서 실행. 휴대폰의 Claude 앱이나 claude.ai/code에서
   `qts-agent`를 고르면 이 저장소에서 새 세션을 열 수 있습니다. 끊기면 30초 뒤 자동으로 다시 붙습니다.
   CLI는 PATH의 `claude` → `%USERPROFILE%\.local\bin\claude.exe` → 데스크톱 앱에 들어 있는 CLI 순서로 찾습니다.
   CLI가 로그인되어 있지 않으면 지금 로그인할지 묻습니다. 거절하면 서버는 건너뛰고, 데스크톱 앱 세션만 원격으로 쓸 수 있습니다.
   **데스크톱 앱이 이미 이 폴더를 Remote Control로 서비스하고 있으면**(앱에서 이 폴더 세션의 Remote Control이 켜져 있으면)
   CLI 서버는 `This folder is already served by the Claude app` 오류(종료 코드 69)로 거절됩니다.
   이 경우 런처는 재시도하지 않고 멈춥니다. 원격 접속은 앱을 통해 이미 되고 있으므로 더 할 일은 없습니다.
   CLI 서버를 대신 쓰려면 앱에서 이 폴더 세션들의 Remote Control을 끈 뒤 다시 실행하세요.

### CLI 로그인 (처음 한 번)
데스크톱 앱에 로그인했어도 그 로그인이 CLI로 이어지지는 않습니다. 다음 중 하나로 한 번만 로그인하면 됩니다.
- `_agent\check_env.bat -Install` 실행 → *Sign the Claude Code CLI in ...* 질문에 `y`
- 또는 PowerShell에서: `. .\_agent\lib.ps1; & (Find-ClaudeCli).Path auth login`

브라우저에서 claude.ai 계정(구독)으로 승인하면 됩니다. 상태는 `check_env.bat`의 *Claude CLI sign-in* 줄에서 확인할 수 있습니다.

런처와 루프는 실행되는 동안 Windows 절전을 막습니다(노트북 덮개를 닫으면 그래도 잠듭니다).
전원 설정의 *절전: 안 함(전원 연결 시)*이 가장 확실합니다.

## 로컬 백테스트 검증 루프

- **무엇을**: `agent_config.json`의 `validate_ref` (기본 `main`)에 **커밋된** 코드.
  작업 중인 파일은 건드리지 않습니다. `%USERPROFILE%\QTS\agent\src`에 별도 git worktree를 만들어 그 안에서만 돌립니다.
  그래서 저장소의 `reports/`가 바뀌지 않고, 클라우드 커밋과 충돌할 일도 없습니다.
- **언제**: 새 커밋이 생기면 바로, 아니면 `interval_hours`(기본 12시간)마다. 10분마다 확인합니다.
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

## 무거운 연산은 클라우드로

| 방법 | 언제 | 어떻게 |
|---|---|---|
| **GitHub Actions `backtest`** | 전체 전략, 긴 기간 (최대 3시간, GitHub 서버) | `powershell -ExecutionPolicy Bypass -File _agent\cloud_backtest.ps1 -Strategies a,b -Start 2010-01-04 -Watch` (GitHub CLI 필요). 결과는 GitHub의 `reports/`에 커밋되므로 끝나면 `git pull --ff-only` |
| **Claude Code 클라우드 세션** | PC가 꺼져 있어도 되는 코드 작업·분석 | claude.ai/code에서 이 GitHub 저장소로 새 세션, 또는 데스크톱 앱에서 클라우드 세션 시작. 브랜치/PR로 결과가 돌아옴 |
| 매일 paper 실행 | 자동 | `.github/workflows/paper-trade.yml` (이미 동작 중) |

## 설정 (`agent_config.json`)

| 키 | 기본값 | 뜻 |
|---|---|---|
| `remote_control_name` | `qts-agent` | 휴대폰에 보이는 Remote Control 이름 |
| `state_dir` | `%USERPROFILE%\QTS\agent` | 루프 결과·worktree 위치 (저장소 밖) |
| `validate_ref` | `main` | 검증할 브랜치/ref (`origin/main`으로 바꾸면 GitHub에 올라간 코드만 검증) |
| `fetch_before_validate` | `true` | 매번 `git fetch` |
| `interval_hours` | `12` | 새 커밋이 없어도 다시 돌리는 간격 (새 데이터 반영) |
| `run_tests` | `true` | 백테스트 전에 `pytest` |
| `backtest_start` | `2016-01-04` | 백테스트 시작일 |
| `strategies` | 6개 | 로컬에서 매번 검증할 전략 (`python -m qts strategies`로 목록 확인) |
| `regression_sharpe_drop` / `regression_maxdd_worse` | `0.10` / `0.05` | 회귀 판정 기준 |
| `cloud_workflow` | `backtest.yml` | `cloud_backtest.ps1`이 실행하는 워크플로 |

## 안전 규칙

- 루프는 **커밋된 코드만** 검증하고, 저장소에는 아무것도 쓰지 않습니다(커밋·푸시 없음).
- 실계좌(`qts broker ... --execute`)는 이 런처가 절대 실행하지 않습니다. 실계좌 주문은 직접 하세요(docs/TOSS_SETUP.md).
- `stop_runner.bat`은 루프가 기록한 PID와 그 자식 프로세스만 종료합니다.
