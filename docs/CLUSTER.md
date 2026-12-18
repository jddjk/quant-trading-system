# 연산을 어디서 돌리나: 로컬 PC, 학교 클러스터, GitHub Actions

연구 실험 중 "연산만 하면 되는" 부분(그리드 탐색, oracle, ablation, 옵션 시뮬레이션)은 저장소 코드를 그대로
실행하기만 하면 됩니다. 코드 수정·분석·리포트 작성은 Claude 세션에서 하고, 계산은 아래 중 한 곳에서 돌립니다.

| 어디서 | 언제 | 명령 |
|---|---|---|
| **이 PC (기본)** | 대부분. full 그리드 약 11분, huge 그리드(486개 작업) 1~2시간 | `_agent\research.bat -Grid huge -Jobs 8` |
| **학교 클러스터 (Slurm)** | 그리드를 더 키우거나 여러 개를 동시에 돌릴 때 | 아래 순서 |
| GitHub Actions | 전략 백테스트 (연구 그리드에는 6시간 제한이 빠듯함) | `_agent\cloud_backtest.ps1` |

## 학교 클러스터에서 돌리기

실험 그리드는 작업 단위로 나뉩니다. Slurm job array의 각 task가 그리드의 K/N 몫을 맡고(`--shard K/N`),
마지막에 합칩니다(`--merge`). 계산 노드에 인터넷이 없어도 됩니다. 데이터는 로그인 노드에서 한 번 받아 둡니다.

```bash
# 1) 로그인 노드에서 한 번 (인터넷 필요)
# (비공개 저장소면 GitHub 토큰이나 SSH 키가 필요합니다)
git clone https://github.com/jddjk/quant-trading-system.git && cd quant-trading-system
bash scripts/cluster/setup_cluster.sh          # venv, 연구용 패키지, 데이터 캐시($HOME/QTS/research), 테스트

# 2) 그리드를 16개 task로 나눠 제출 (task당 CPU 8개)
sbatch --array=1-16 scripts/cluster/gmacro_array.slurm          # 출력: Submitted batch job 123456

# 3) 끝나면 합치고 리포트 작성 (oracle, 옵션 포함)
sbatch --dependency=afterok:123456 --export=ALL,ARRAY_ID=123456 scripts/cluster/gmacro_merge.slurm

# 4) 결과를 PC로 가져오기 (PC의 PowerShell에서)
scp -r <id>@<클러스터 주소>:QTS/research/runs/cluster-huge-123456 $env:USERPROFILE\QTS\research\runs\
```

- 그리드 크기: `GRID=full sbatch --array=1-8 ...` (기본값 `huge`)
- 파티션·시간·메모리는 클러스터마다 다릅니다. `sinfo`로 파티션을 확인하고, 스크립트 머리의 `#SBATCH` 줄을 고칩니다
  (예: `#SBATCH --partition=cpu`). 학교 규정상 계정·과제 번호가 필요하면 `#SBATCH --account=...`를 추가합니다.
- PBS/Torque 클러스터는 `#SBATCH` 대신 `#PBS` 지시문을 쓰고, `SLURM_ARRAY_TASK_ID` 대신 `PBS_ARRAY_INDEX`를 씁니다.
  명령 자체(`--shard K/N`, `--merge`)는 같습니다.
- 데이터는 `setup_cluster.sh` 실행 시점으로 고정됩니다. 새 데이터로 다시 돌리려면 로그인 노드에서
  `QTS_HOME=$HOME/QTS/research .venv/bin/python -m qts.gmacro.experiment --prefetch`를 다시 실행합니다.
- 클러스터에는 계산 결과만 남습니다. 저장소에 커밋하거나 push하지 않습니다. 게시할 결과만 PC에서 `reports/`로 옮깁니다.

## 로컬 PC에서 같은 방식 쓰기

한 대에서도 shard를 나눠 돌린 뒤 합칠 수 있습니다(예: 오늘 밤 절반, 내일 절반).

```powershell
.venv\Scripts\python.exe -m qts.gmacro.experiment --grid huge --shard 1/2 --jobs 8 --out $env:USERPROFILE\QTS\research\runs\h
.venv\Scripts\python.exe -m qts.gmacro.experiment --grid huge --shard 2/2 --jobs 8 --out $env:USERPROFILE\QTS\research\runs\h
.venv\Scripts\python.exe -m qts.gmacro.experiment --merge $env:USERPROFILE\QTS\research\runs\h --out $env:USERPROFILE\QTS\research\runs\h
```
