# 지원서 첨부용 컴퓨팅 역량 요약 (Portfolio Addendum)

기존 이력서의 `Python · SQL · R · C 중급` 문구를 실행 가능한 코드와 검증 결과로 뒷받침하기 위한 포트폴리오 패키지입니다. 모든 데이터는 **합성(synthetic) 또는 익명화** 데이터이며, 실제 개인정보·실거래 수익은 포함하지 않았습니다.

---

## 1. Python — BTT 규칙 기반 페이퍼 트레이딩 백테스트 (`btt-paper-backtest/`)
- **증명 역량**: 모듈 분리(`strategy` / `data` / `backtest` / `report`), 경계값 단위 테스트(`unittest`), CLI 설계, `matplotlib` 시각화
- **규칙**: `BTT-KRW` 진입가 대비 `+5%` 익절 / `-5% < r < +5%` 관망 / `-5%` 손절 전량 매도, 편도 수수료 `0.05%`, 쿨다운 `2 bar`
- **검증 결과** (`seed=42`, 합성 360시간봉): 단위 테스트 `8/8 통과` · 총 `18회` 거래(익절 `14` / 손절 `4`) · 수익률 `+70.75%` (단순 보유 `+62.98%`) · MDD `-19.21%`
- **재현 명령**: `cd btt-paper-backtest && python3 -m unittest discover -s tests -v && python3 report.py --out-dir outputs`
- **이력서 복붙용 문구**
  > 비트토렌트(BTT) 대상 `+5% 익절 / -5% 손절 / 횡보 관망` 규칙을 Python 모듈(전략·데이터·백테스트·리포트)로 분리 구현하고, `unittest` 8건으로 경계값과 쿨다운을 검증했습니다. 합성 360시간 시계열 시뮬레이션으로 자산곡선·낙폭(MDD)·손익비를 자동 리포트화했고, 실제 CSV 시세를 그대로 넣어 재현할 수 있는 CLI를 구성했습니다.

---

## 2. SQL — 합성 결제 70건 분석 (`expense-analytics-sql/`)
- **증명 역량**: 관계형 스키마 설계(PK/FK/CHECK/인덱스), `CTE`, 윈도우 함수(`LAG`, `SUM OVER`, `DENSE_RANK`), Self-Join 기반 중복 결제 탐지, 이상치·정기구독 탐지
- **검증 결과** (`sqlite3 3.46.1`, 합성 70건, 2026-07 ~ 2026-12):
  - 순지출 `1,548,000원` (총지출 `1,661,000원`, 환불 `-113,000원`)
  - 중복 결제 후보 **2건**, 카테고리 평균 2배 초과 고액 이상치 **4건**, 3개월+ 반복 결제(구독 후보) **5건** 탐지
- **재현 명령**: `cd expense-analytics-sql && python3 run_analysis.py`
- **이력서 복붙용 문구**
  > 익명화·합성 결제 데이터 70건을 SQLite 관계형 스키마(PK/FK/CHECK/인덱스)로 설계·적재하고, CTE와 윈도우 함수(`LAG`, `DENSE_RANK`, 누적합) 기반 분석 쿼리 10종을 작성·검증했습니다. 월별 MoM 증감률과 함께 동일 가맹점·금액 2일 이내 중복 결제 2건, 카테고리 평균 2배 초과 이상치 4건, 정기구독 후보 5건을 자동 탐지하고 `RESULTS.md`와 월별 차트로 정리했습니다.

---

## 3. C / R 경량 스크립트 (`r-c-verification/`)
- **상태**: 현재 자동 환경에 `gcc`/`Rscript`가 미설치되어 **컴파일·실행 검증은 미완료**입니다.
- **포함 파일**: `c-signal-stats/signal_stats.c` (거래 수익률 통계), `r-expense-summary/expense_summary.R` (합성 70건 월별·카테고리 요약)
- **로컬 실행 명령**:
  - `cc -O2 -Wall -Wextra signal_stats.c -lm -o signal_stats && ./signal_stats`
  - `Rscript expense_summary.R`
