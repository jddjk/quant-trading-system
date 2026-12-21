# 버전 이력과 중간 결과 (2026-12-18 기준)

이 문서는 지금까지의 전략 버전, 백테스트 결과, paper trading 중간 결과, 저장소 상태를 한곳에 정리합니다.
자세한 내용은 각 행에 링크한 리포트를 보세요. 모든 백테스트는 walk-forward이며, 같은 데이터·체결 모델·비용을 씁니다.

## 1. 저장소 상태

| 항목 | 값 |
|---|---|
| 기준 커밋 | `e62102d` paper: 2026-12-17 daily update (GitHub `main`과 동일) |
| 커밋 수 | 48 (2026-11-08 ~ 2026-12-17) · 사용자 22 / Claude 20 / qts-paper-bot 6 |
| 브랜치·태그 | `main` 하나, 태그·릴리스 없음 |
| CI | `tests` (push/PR), `paper-trade` (매 거래일), `broker-paper-sync`, `backtest` (수동), `release` (릴리스 시 실행파일) |

### 사건 기록: 2026-11-16 merge 사고와 12-17 복구
- 11-16 merge 커밋 `3d0e7b5` ("Add v7, v8 models")가 **해결되지 않은 conflict 마커**를 8개 파일
  (`models/v7_adaptive_fee_lev150/*`, `paper/v7_adaptive_fee_lev150/*`, `paper/LEADERBOARD.md`)에 커밋했습니다.
- 그 결과 클라우드 일일 paper 실행이 약 한 달 동안 매일 실패했고 아무것도 저장하지 못했습니다.
- 12-17 `e91d9f0`에서 복구했습니다.
  - 깨진 파일을 클라우드 버전으로 되돌렸습니다.
  - PC에서 `qts paper run`을 하면 이제 `~/QTS`에 기록합니다.
  - `letf_screen/`, `news/`를 추적 대상에서 빼고 `.gitignore`를 보강했습니다.
  - conflict 마커와 깨진 state JSON을 잡는 테스트(`tests/test_repo_integrity.py`)를 추가했습니다.
- 같은 날 `e62102d`에서 일일 실행이 정상으로 돌아왔고, v8 계좌 3개가 새로 생겼습니다.
- 재발 방지: [CLAUDE.md](../CLAUDE.md)의 규칙, `_agent/check_env.ps1`의 conflict 마커 점검.

## 2. 전략 버전 이력

| 버전 | 날짜 | 핵심 아이디어 | 대표 전략 | 리포트 |
|---|---|---|---|---|
| v1 | 11-08 | LightGBM 10분위 예측 + 레짐 밴드 convex optimizer (MVP) | `v1_decile_lgbm` | [COMPARE](../reports/COMPARE.md) |
| v2 | 11-08 | v4 계획: IPCA 잔차 타깃, Gerber+RMT 공분산, Wasserstein-DRO, Conformal PID | `v2_residual_robust` | [PLAN_V4_REVIEW](PLAN_V4_REVIEW.md) |
| 기준선 | 11-08 | 12-1 모멘텀, QQQ+레짐 (ML·레짐 엔진이 쓸모 있는지 확인용) | `base_momentum_12_1`, `base_regime_qqq` | [COMPARE](../reports/COMPARE.md) |
| v3 | 11-08 | 손실 진단 결과 반영: ML 종목 선택, 완전 투자, 느린 200일 추세 보험 | `v3_alpha_trend`, `_lev130` | [DIAGNOSTICS](../reports/DIAGNOSTICS.md) |
| v4 리스크 단계 | 11-08 | ML 종목 + 2x/3x 테마 ETF (130/220/300%) | `v4_risk1_130` ~ `v4_risk3_300` | [RISK_TIERS](../reports/RISK_TIERS.md) |
| v5 | 11-08 | 딥러닝 (RevIN + temporal transformer + FiLM + cross-stock attention), LightGBM 앙상블, meta-Kelly | `v5_deep_100`, `v5_deep_ens_*`, `v5_meta_kelly_shift` | [V5_AND_DEEP](../reports/V5_AND_DEEP.md) |
| v6 | 11-10 | 시장 상태(강세/횡보/약세) 노출 조절 + 섹터 자금흐름 틸트 | `v6_adaptive_100`, `_lev150` | [V6_ADAPTIVE](../reports/V6_ADAPTIVE.md) |
| v7 | 11-10 | **토스 수수료 0.25%를 최적화에 반영** (회전율 26x → 12x) | `v7_deep_fee`, `v7_adaptive_fee`, `_lev150` | [V6_ADAPTIVE §2](../reports/V6_ADAPTIVE.md) |
| 매크로 LETF | 11-14 | 레버리지 지수 ETF만: TQQQ 추세 + 변동성 사이징 + 매크로 오버레이 | `macro_trend_tqqq`, `_aggr` | [MACRO_LETF](../reports/MACRO_LETF.md), [AGGRESSIVE_LETF](../reports/AGGRESSIVE_LETF.md) |
| v8 | 11-14 | 종목 모델 50% + 레버리지 지수 추세 50% 혼합, 수수료 반영 220% | `v8_mix_stocks_tqqq`, `v8_mix_lev150_tqqq`, `v8_deep_ens_220_fee` | [STRATEGY_MENU](../reports/STRATEGY_MENU.md) |
| 연구: signal stacking | 12-18 | 38개 신호를 실현 IC로 온라인 가중(국면 조건부 포함), 60일 보유 tilt. **채택 안 함**: 사후확증 편향을 빼면 EW 대비 우위가 유의하지 않음 | (미등록) `StackingStrategy` | [STACKING](../reports/stacking/STACKING.md) |
| 연구: 저평가(value) 전략 | 12-19 | 생존편향 없는 학술 데이터(1963–2026)와 실제 가치 ETF(2004–)로 가치·수익성·모멘텀·추세·스프레드 타이밍·레버리지 36개 전략. 1963–99년으로 고르고 2000–26년으로 평가. **채택 안 함**: 2004년 이후 투자 가능한 가치 전략은 SPY에 뒤짐. 수익률을 높인 것은 레버리지 | (미등록) `qts/research/value.py` | [VALUE](../reports/value/VALUE.md) |
| 연구: 개별 종목 가치 함정 | 12-19 | SEC 시점 기준 재무제표와 공시 이력으로 싼 종목 안에서 경고 신호 8개를 셈. 2012–18년에 정하고 2019–26년에 확인. **채택 안 함**(수익률 개선 없음). 경고 신호 2개 이상인 싼 종목은 파산 위험이 5~18배라 종목을 고를 때 체크리스트로 쓸 수 있음 | (미등록) `qts/research/value_stocks.py` | [VALUE_STOCKS](../reports/value/VALUE_STOCKS.md) |
| 대시보드·데스크톱 앱 | 12-20 | 티커 검색(TradingView 차트, 모든 모델 순위, 미국 상장 약 1,600종목 저평가·경고 신호 순위와 근거, 공시), 100위 밖 전체 순위, 티커 hover 시 회사명·TradingView 링크, 연구 결과·모델 설명·설정 탭, `qts app` 바로가기와 Windows 자동 시작 | - | README |
| 대시보드 속도·히트맵·백그라운드 실행 | 12-21 | 돋보기는 페이지를 새로 불러오지 않고 팝업으로 열림, 상단 검색창(/ 키)과 닫을 수 있는 종목 탭, 전략 계좌 기억(기본값: 수수료 후 최고 v7_adaptive_fee), 업데이트 후 모듈 자동 재로딩, 열린 탭만 계산(탭은 URL에 유지), 시장(TradingView)·모델 테마·섹터 히트맵, 100종목 밖 종목의 모델 what-if 순위·P(top/bottom)·weight(검색 시 백그라운드 계산, 다음 종가까지 캐시), `qts service`: 창 없이 낮은 우선순위로 도는 paper 전용 자동 실행 | - | README |
| ETF·ETN·레버리지 구성 종목 | 12-21 | 종목 탭/팝업에 펀드 look-through: 래퍼(ETF/ETN)·일간 레버리지·추종 대상, 레버리지·스왑형 상품은 기초 ETF의 구성 종목으로 대체(SOXL→SOXX, TQQQ→QQQ, GDXU→GDX, NVDL→NVDA, VXX→VIX 선물), SPDR 펀드는 State Street 일간 전체 보유 종목(SPY 503개), 그 외 Yahoo 상위 10개; 종목별 비중·$1당 노출·1일/1개월 수익, 클릭 한 번에 차트(인라인 TradingView, 돋보기 팝업, 상단 탭), 3개월 상대 성과 | - | README |
| 모든 모델 순위·목표가 | 12-21 | 종목 검색 시 모든 모델(18개)의 순위·P(top/bottom)·20일 목표가·good/bad case 가격을 한 표로; 100종목 리스트 밖 종목(ETF 포함)은 모든 모델로 what-if 계산(대기열 하나, 낮은 우선순위 워커 하나, 모델별로 완료되는 대로 표시, 다음 종가까지 캐시; 이력 1년 미만이면 즉시 사유 표시, SOXL 같은 펀드 티커는 따로 계산); candidate 파일만 있는 계좌도 최신 종가로 목표가 계산; 종목 탭에 마우스를 올리면 나타나는 x로 닫기 | - | README |
| 연구: 글로벌 매크로 스태킹 + 옵션 | 12-18 | 매크로 신호 95개(금리차·엔 캐리·유동성·원자재·버핏 지수·선행지표)로 ETF 32종 자산 배분을 온라인 스태킹, VRP/매크로 조건부 put 매도. **채택 안 함**: 60/40을 못 이김. VRP>2 put 매도와 선행지표 그룹은 전진 검증 후보 | (미등록) `qts/gmacro` | [GMACRO](../reports/gmacro/GMACRO.md) |

v5부터는 도구도 함께 늘었습니다.
- 11-09~10: Toss 실계좌 연동(안전장치 포함), 대시보드, 오토파일럿.
- 11-10: 뉴스 감성, 장외 거래.
- 11-14: 장중 리스크 모니터, ORB 연구.
- 11-15: 레버리지 ETF 스크리너, 시간별 시장 인텔, TQQQ 적립식 연구.

## 3. 백테스트 중간 결과 (2016-01-04 ~ 2026-11-06, 토스 수수료 0.25% 반영)

출처: [STRATEGY_MENU](../reports/STRATEGY_MENU.md), `reports/all_strategies_after_fees.csv`.

| 전략 | 연수익 | Sharpe | 최대낙폭 | 최악의 해 |
|---|---|---|---|---|
| TQQQ 보유 (참고) | 34.5% | 0.76 | -82% | -79% |
| `v8_deep_ens_220_fee` | 33.5% | 1.00 | -49% | -46% |
| `v8_mix_lev150_tqqq` | 29.3% | 0.97 | -41% | -32% |
| `v8_mix_stocks_tqqq` | 28.4% | 1.01 | -38% | -29% |
| `macro_trend_tqqq` | 28.4% | 0.80 | -52% | -45% |
| `v5_deep_ens_130` | 27.3% | 1.03 | -45% | -40% |
| `v7_adaptive_fee_lev150` | 26.8% | 1.04 | -30% | -19% |
| **`v7_adaptive_fee`** | 24.6% | **1.10** | **-29%** | **-12%** |
| `v7_deep_fee` | 23.6% | 1.05 | -29% | -19% |
| `v5_deep_100` (수수료 무시 설계) | 21.4% | 0.94 | -31% | -21% |
| QQQ 보유 | 18.8% | 0.81 | -35% | -33% |
| SPY 보유 | 14.6% | 0.76 | -34% | -18% |
| `v5_meta_kelly_shift` | 4.6% | 0.29 | -29% | -20% |

요점:
- **수수료를 의사결정에 넣는 것(v7, v8)이 가장 효과가 컸습니다.** 회전율이 절반 이하로 줄었고 연 2~4%p가 개선됐습니다.
  수수료가 없을 때 1위였던 `v5_deep_100`(Sharpe 1.27)은 수수료를 넣자 0.94로 떨어졌습니다.
- **종목 모델과 레버리지 지수 추세를 섞으면(v8_mix)** 두 전략이 서로 다른 시기에 잃기 때문에, 수익은 대부분
  유지하면서 최대낙폭이 -38~-41%로 줄었습니다(단독 운용 시 -49~-52%).
- 위험 대비 수익이 가장 좋은 것은 `v7_adaptive_fee`입니다(Sharpe 1.10, 2022년 -12%).
  가장 높은 수익은 `v8_deep_ens_220_fee`이지만 2022년에 -46%였습니다.
- 효과가 없어서 채택하지 않은 것: 섹터 자금흐름 틸트, 5분 ORB(토스 수수료로는 손익분기 불가),
  월말·월초 효과, 레버리지 ETF 12종 로테이션, 장중 손절·변동성 사이징.

주의: 종목 리스트를 2026년에 골랐기 때문에 사후확증 편향이 있습니다. v3로 확인해 보니 hindsight-free universe에서
연 4%p 정도 낮게 나왔습니다. 백테스트는 아이디어의 순위를 정하는 데만 쓰고, 최종 판단은 paper 계좌로 합니다.

### Signal stacking 연구 (2026-12-18) 요약
[STACKING](../reports/stacking/STACKING.md)에 자세히 정리했습니다.
- **매매 간격:** oracle 지도로 보면, 현실적인 IC(0.02~0.06)에서는 60일 보유가 최적입니다. 5일 리밸런싱은 수수료에 다 먹힙니다.
- **실제 엔진 결과 (수수료 0.25%):** 국면 조건부 IC tilt(60일)의 2021–26년 Sharpe는 1.02, 연 29.1%로 EW(1.04, 22.0%)와 비슷합니다.
- **사후확증 편향:** 2015년 이후 상장 종목을 빼면 EW 대비 IR이 +0.14만 남습니다. 유의하지 않습니다.
- **다음 병목은 데이터입니다.** 시점 기준(point-in-time) 유니버스가 필요합니다.

### 저평가(value) 전략 연구 (2026-12-19) 요약
[VALUE](../reports/value/VALUE.md)에 자세히 정리했습니다.
- 1963–99년에 고른 1위(가치+수익성 50 + 모멘텀 50, 1.5배)는 2000–26년에도 연 13.7%로 시장(8.4%)을 이겼습니다. 대신 MDD -68%였습니다.
  다만 초과수익은 대부분 2000–03년에 나왔습니다. 2004년 이후 레버리지 없는 가치 포트폴리오는 시장 ±1%p였습니다(t < 1).
- 실제 가치 ETF(VTV, IVE, RPV, VBR, IWN)는 2004년 이후 모두 SPY보다 연 1~3%p 뒤졌습니다. 추세 필터는 낙폭은 줄였지만 수익률을 깎았습니다.
- 저장소의 100종목은 사후확증 편향 때문에 쓰지 않았습니다.

### 개별 종목 저평가·가치 함정 연구 (2026-12-19) 요약
[VALUE_STOCKS](../reports/value/VALUE_STOCKS.md)에 자세히 정리했습니다. SEC XBRL 시점 기준 재무제표(13,810개 기업)와 공시 이력, Yahoo 가격(상장 5,314종목)을 썼습니다.
- **함정 판별은 됩니다:** 싼 종목 중 경고 신호(F-score, Altman Z'', 이자보상, 발생액, Beneish M, 희석, 공시 문제) 2개 이상이면
  24개월 파산 확률이 0.2~0.4%에서 2.0~3.7%로 높았습니다. 상장폐지 기업을 포함한 생존편향 없는 결과이고, 2019–24년 검증 기간에도 유지됐습니다.
- **수익률은 못 올립니다:** 2012–26년 시가총액 3억 달러 이상 종목에서 싼 30%는 연 11.9%(SPY 14.2%)였고, 깨끗한 싼 종목은 11.4%였습니다.
  필터는 수익률 도구가 아니라 사고를 피하는 안전장치로 쓰는 것이 맞습니다.

### 글로벌 매크로 스태킹·옵션 연구 (2026-12-18) 요약
[GMACRO](../reports/gmacro/GMACRO.md)에 자세히 정리했습니다.
- **자산 배분 스태킹:** 60일 메타 스태커의 2017–26년 Sharpe는 0.49~0.57입니다. 리스크 패리티(0.46)보다 낫지만 60/40(0.64)보다 낮습니다.
  2,800개 시도 중 2008–16년 성과로 고른 조합은 2017–26년에 평균보다 나빴습니다.
- **선행지표 그룹만** 2017–26년에도 IC(+0.10)를 유지했습니다. 금리·신용·변동성·유동성 신호는 2008년식 위기 이후 잡음이 됐습니다.
  2026-12-19부터 같은 작업이 선행지표 스태커(대조군: 전체 신호 스태커, 리스크 패리티)의 목표 비중을 매일 기록합니다. 기록은 [paper/forward/macro_stack/](../paper/forward/macro_stack/REPORT.md)에 쌓입니다.
- **대시보드 (`python -m qts gui`):** "All accounts" 탭을 **Compare accounts** 탭으로 바꿨습니다. 공통 시작일 기준 누적 수익 차트, 수수료 차감, SPY 대비 성과와 낙폭을 보여 줍니다. 이 PC 계좌와 GitHub 봇 계좌를 고를 수 있습니다.
  두 전진 기록을 보여 주는 **Forward research** 탭을 추가했습니다. Streamlit 1.50+ API로 맞췄습니다(`use_container_width` → `width="stretch"`).
- **VRP > 2일 때만 ATM put 매도:** Sharpe 0.35→0.63(2008–16), 0.54→0.65(2017–26), MDD -37%→-23%. 두 기간 모두 개선된 유일한 규칙입니다.
  2026-12-18부터 GitHub Actions(`forward-records`)가 이 신호를 매일 기록합니다. 기록만 하고 주문은 내지 않습니다. 기록은 [paper/forward/putwrite_vrp/](../paper/forward/putwrite_vrp/REPORT.md)에 쌓입니다.
- 연산은 이 PC(`_agent\research.bat`) 또는 학교 클러스터([CLUSTER](CLUSTER.md))에서 돌립니다.

## 4. Paper trading 중간 결과 (2026-12-16 종가까지, 12-17 업데이트, [LEADERBOARD](../paper/LEADERBOARD.md))

같은 기간 SPY는 -5.3%였습니다(11-09 시작 계좌는 -7.5%). 시작한 지 약 28거래일이라 통계적인 의미는 아직 없습니다.

| 전략 | 시작 | 수익 | 수수료 후 | Sharpe | 최대낙폭 |
|---|---|---|---|---|---|
| `v3_alpha_trend_lev130` | 11-06 | +3.54% | +1.64% | 1.27 | -8.8% |
| `v7_deep_fee` | 11-09 | +2.65% | +1.53% | 0.99 | -6.4% |
| `v3_alpha_trend` | 11-06 | +2.10% | +0.57% | 0.98 | -6.7% |
| `v7_adaptive_fee` | 11-09 | -0.97% | -2.28% | -0.40 | -6.4% |
| `v5_deep_100` | 11-06 | -2.20% | -3.72% | -0.44 | -8.7% |
| `v4_risk3_300` (최하위) | 11-06 | -14.65% | -15.77% | -5.66 | -16.9% |

- 하락장에서 SPY를 이긴 것은 v3(ML+추세 보험)와 `v7_deep_fee`입니다. 레버리지가 큰 v4/v5 220~300%가 가장 많이 잃었습니다.
- v8 3종, `macro_trend_tqqq`, `macro_trend_tqqq_aggr`는 2026-12-16에 시작해서 아직 결과가 없습니다.
- 클라우드 실행이 실패한 11-16~12-16의 밀린 거래일은 12-17 복구 때 소급 처리되었습니다. 원장에 빠진 날짜가 없습니다(11-06~12-16 연속).

## 5. 앞으로의 운영

- **원격 에이전트**: Claude 데스크톱 앱(Remote Control)을 켜 두면 휴대폰·claude.ai/code에서 이 PC로 원격 작업할 수 있습니다.
  `_agent\start_runner.bat`은 앱을 확인하고, 커밋된 코드를 12시간마다(또는 코드가 바뀐 커밋마다) 테스트 + 백테스트로
  검증하는 루프를 시작합니다. 사용법: [_agent/README.md](../_agent/README.md).
- **검증 결과**: `%USERPROFILE%\QTS\agent\LATEST.md` (PASS / REGRESSION / FAIL), 이력은 `history.csv`.
- **첫 로컬 검증 (2026-12-18, `e62102d`)**: PASS. 테스트 116개 통과. `base_regime_qqq` 재현값이 연 10.0% / Sharpe 0.59 /
  최대낙폭 -31.0%로, 발표된 10.1% / 0.60 / -31.0%와 노이즈 범위 안에서 일치합니다.
- **판단 시점**: paper 계좌 6~12개월 뒤(2027-05~11). 같은 기간 QQQ와 서로를 비교해서 결정합니다.
