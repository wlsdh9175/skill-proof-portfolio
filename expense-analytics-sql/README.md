# 결제 내역 SQL 분석 (SQLite)

합성 결제 데이터 70건(2026-07 ~ 2026-12)으로 SQLite 스키마와 쿼리 10개를 돌려 본 정리.

계정, 가맹점, 금액 모두 합성이다. 실제 결제 내역, 이름, 카드번호, 주소는 없다.

## 테이블 (`schema.sql`)
- `accounts`: 결제 수단 3건 (`CHECK`, `CARD`, `TRANSFER`)
- `merchants`: 가맹점 16건, 카테고리 7개 (`식비`, `카페`, `교통`, `구독`, `쇼핑`, `통신/공과금`, `기타`)
- `transactions`: 70건. 외래키, 유형별 금액 부호 `CHECK`, 인덱스 3개

## 쿼리 (`queries.sql`)
1. `Q1`: 전체 건수·기간·총지출·환불·순지출
2. `Q2`: 월별 순지출과 전월 대비 증감률 (`CTE`, `LAG`)
3. `Q3`: 카테고리별 합계·건수·비중 (`SUM() OVER ()`)
4. `Q4`: 월별 누적 순지출 (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`)
5. `Q5`: 가맹점별 순지출 Top 10 (`DENSE_RANK`)
6. `Q6`: 중복 결제 후보 (같은 가맹점, 같은 금액, 2일 이내, Self-Join)
7. `Q7`: 고액 이상치 (카테고리 평균의 2배 초과)
8. `Q8`: 결제 수단별 비중과 환불 건수·금액
9. `Q9`: 요일별 소비 (`strftime('%w', ...)`)
10. `Q10`: 3개월 이상 반복된 같은 금액 결제 (정기구독 후보, `HAVING COUNT(DISTINCT ...) >= 3`)

## 실행
```bash
# DB 생성, 쿼리 10개 실행, RESULTS.md와 차트 생성
python3 run_analysis.py

# sqlite3 CLI로 직접 실행
sqlite3 expense_sample.db < schema.sql
sqlite3 expense_sample.db < seed.sql
sqlite3 -header -column expense_sample.db < queries.sql
```

## 결과 (`RESULTS.md`)
- 전체 70건, 총지출 1,661,000원, 환불 -113,000원, 순지출 1,548,000원
- 중복 결제 후보(`Q6`) 2건 (온라인 쇼핑몰J 29,000원 1일 간격, 로스터리 카페D 5,800원 당일)
- 고액 이상치(`Q7`) 4건 (전자기기 스토어N 249,000원, 카테고리 평균 대비 3.51배 등)
- 반복 결제(`Q10`) 5건 (모바일 통신사L, OTT, 음악, 클라우드, 지하철/버스)

![월별·카테고리별 순지출](outputs/monthly_category_spend.png)
