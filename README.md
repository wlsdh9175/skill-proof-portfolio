# skill-proof-portfolio

Python, SQL, R, C로 직접 짜서 돌려 본 코드를 모아 둔 저장소.

| 폴더 | 언어 | 내용 |
| --- | --- | --- |
| `btt-paper-backtest/` | Python | BTT +5% / -5% 규칙을 합성 시계열로 돌려 본 백테스트 |
| `expense-analytics-sql/` | SQL (SQLite), Python | 합성 결제 70건 스키마와 분석 쿼리 10개 |
| `r-c-verification/` | C, R | 거래 수익률 통계(`signal_stats.c`), 결제 CSV 요약(`expense_summary.R`) |

데이터는 전부 합성이다. 실제 개인 결제 내역이나 실거래 수익은 없다.

## 실행
각 폴더 README에 명령이 있다. 이 저장소에 푸시하면 `.github/workflows/ci.yml`에서 Python 테스트, SQL 분석, C 컴파일, R 스크립트를 돌린다.
