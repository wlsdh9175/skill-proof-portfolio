# Expense Analytics SQL Portfolio (SQLite 3.46)

익명화·합성 결제/청구 데이터 **70건**(2026-07 ~ 2026-12)을 정규화된 관계형 스키마로 적재하고, 실무형 분석 쿼리 10개를 검증한 SQL 프로젝트입니다.

> **개인정보 보호 고지**: 실제 결제 내역·이름·카드번호·주소는 일절 포함하지 않았으며, 모든 계정·가맹점·금액은 **합성(synthetic) 데이터**입니다.

## 스키마 구조 (`schema.sql`)
- `accounts` (3건): 결제 수단 (`CHECK`, `CARD`, `TRANSFER`)
- `merchants` (16건): 가맹점 및 카테고리 (`식비`, `카페`, `교통`, `구독`, `쇼핑`, `통신/공과금`, `기타`)
- `transactions` (70건): 일자·금액·유형(`SPEND`/`REFUND`) 외래키·CHECK 제약조건 + 인덱스 3개

## 포함된 분석 쿼리 (`queries.sql`)
1. `Q1`: 전체 건수·기간·총지출·환불·순지출 요약
2. `Q2`: 월별 순지출 추이 및 전월 대비 증감률 (`CTE` + `LAG`)
3. `Q3`: 카테고리별 합계·건수·비중 (`SUM() OVER ()`)
4. `Q4`: 월별 누적 순지출 (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`)
5. `Q5`: 가맹점별 순지출 Top 10 (`DENSE_RANK`)
6. `Q6`: 중복 결제 후보 탐지 (동일 가맹점·동일 금액·2일 이내 Self-Join)
7. `Q7`: 이상치(고액) 결제 탐지 (카테고리 평균 대비 2배 초과)
8. `Q8`: 결제 수단별 비중 및 환불 건수/금액
9. `Q9`: 요일별 소비 패턴 분석 (`strftime('%w', ...)`)
10. `Q10`: 3개월 이상 반복 결제(정기구독 후보) 탐지 (`HAVING COUNT(DISTINCT ...) >= 3`)

## 실행 방법
```bash
# Python 표준 sqlite3로 DB 생성 + 10개 쿼리 실행 + RESULTS.md & 차트 생성
python3 run_analysis.py

# sqlite3 CLI가 있는 환경에서 직접 실행
sqlite3 expense_sample.db < schema.sql
sqlite3 expense_sample.db < seed.sql
sqlite3 -header -column expense_sample.db < queries.sql
```

## 핵심 실행 결과 (`RESULTS.md`)
- 전체: **70건**, 총지출 `1,661,000원`, 환불 `-113,000원`, 순지출 **`1,548,000원`**
- 중복 결제 후보(`Q6`): **2건** 탐지 (`온라인 쇼핑몰J 29,000원 1일 간격`, `로스터리 카페D 5,800원 당일`)
- 고액 이상치(`Q7`): **4건** 탐지 (`전자기기 스토어N 249,000원`, 카테고리 평균 대비 `3.51배` 등)
- 반복 결제/구독 후보(`Q10`): **5건** 탐지 (`모바일 통신사L`, `OTT`, `음악`, `클라우드`, `지하철/버스`)

![월별·카테고리별 순지출](outputs/monthly_category_spend.png)
