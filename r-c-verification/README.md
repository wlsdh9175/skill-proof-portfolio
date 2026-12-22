# C / R 경량 검증 스크립트 (로컬 실행 대기)

현재 자동 실행 환경에는 `gcc`/`cc`와 `Rscript`가 설치되어 있지 않아, **컴파일·실행 검증은 아직 완료되지 않았습니다.** 억지로 결과를 지어내지 않고 소스 코드와 실행 명령만 준비해 두었습니다.

## 1. C — `c-signal-stats/signal_stats.c`
- 수익률 배열의 평균·표본표준편차·최소/최대·승률을 계산하는 경량 통계 프로그램
```bash
cd c-signal-stats
cc -O2 -Wall -Wextra signal_stats.c -lm -o signal_stats
./signal_stats
```

## 2. R — `r-expense-summary/expense_summary.R`
- `expense-analytics-sql/outputs/transactions_synthetic.csv`(합성 70건)을 읽어 월별·카테고리별 합계와 비중을 요약하는 base R 스크립트(별도 패키지 불필요)
```bash
cd r-expense-summary
Rscript expense_summary.R
```

## 대체 확인 안내
- 로컬 Mac/Linux 또는 RStudio/GitHub Actions에서 위 명령을 실행하면 결과를 바로 확인할 수 있습니다. 원하시면 GitHub Actions workflow(`.github/workflows/ci.yml`)를 추가해 푸시할 때 `gcc`/`Rscript`/Python 테스트가 자동 검증되게 세팅할 수 있습니다.
