# C / R 스크립트

C와 R로 간단한 통계를 돌려 보는 폴더.

이 작업 환경에는 `gcc`와 `Rscript`가 없어서 로컬 실행은 못 했다. 푸시하면 `.github/workflows/ci.yml`에서 컴파일·실행한다.

## C: `c-signal-stats/signal_stats.c`
거래 수익률 예시 10건의 평균, 표본표준편차, 최솟값·최댓값, 승률을 출력한다.
```bash
cd c-signal-stats
cc -O2 -Wall -Wextra signal_stats.c -lm -o signal_stats
./signal_stats
```

## R: `r-expense-summary/expense_summary.R`
`expense-analytics-sql/outputs/transactions_synthetic.csv`(합성 70건)를 읽어 월별·카테고리별 합계와 비중을 출력한다. base R만 쓴다.
```bash
cd r-expense-summary
Rscript expense_summary.R
```
