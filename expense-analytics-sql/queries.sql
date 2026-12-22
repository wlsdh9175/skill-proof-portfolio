-- Practical SQL analytics queries for synthetic 70-row expense dataset (SQLite 3.46+)

-- Q1: 전체 거래 건수·기간·총지출·환불·순지출 요약
SELECT
    COUNT(*) AS total_rows,
    MIN(tx_date) AS start_date,
    MAX(tx_date) AS end_date,
    SUM(CASE WHEN tx_type = 'SPEND' THEN amount_krw ELSE 0 END) AS gross_spend_krw,
    SUM(CASE WHEN tx_type = 'REFUND' THEN amount_krw ELSE 0 END) AS refund_krw,
    SUM(amount_krw) AS net_spend_krw
FROM transactions;

-- Q2: 월별 순지출 추이 및 전월 대비 증감률 (CTE + LAG)
WITH monthly AS (
    SELECT
        strftime('%Y-%m', tx_date) AS ym,
        COUNT(*) AS tx_count,
        SUM(amount_krw) AS net_spend_krw
    FROM transactions
    GROUP BY ym
)
SELECT
    ym,
    tx_count,
    net_spend_krw,
    LAG(net_spend_krw) OVER (ORDER BY ym) AS prev_month_krw,
    ROUND(
        (net_spend_krw - LAG(net_spend_krw) OVER (ORDER BY ym)) * 100.0
        / NULLIF(LAG(net_spend_krw) OVER (ORDER BY ym), 0),
        1
    ) AS mom_pct
FROM monthly
ORDER BY ym;

-- Q3: 카테고리별 지출 합계·건수·비중 (Window SUM OVER)
WITH cat_sum AS (
    SELECT
        m.category,
        COUNT(*) AS tx_count,
        SUM(t.amount_krw) AS net_spend_krw
    FROM transactions t
    JOIN merchants m ON m.merchant_id = t.merchant_id
    GROUP BY m.category
)
SELECT
    category,
    tx_count,
    net_spend_krw,
    ROUND(net_spend_krw * 100.0 / SUM(net_spend_krw) OVER (), 1) AS share_pct
FROM cat_sum
ORDER BY net_spend_krw DESC;

-- Q4: 월별 누적 순지출 추이 (Running Total)
WITH monthly AS (
    SELECT
        strftime('%Y-%m', tx_date) AS ym,
        SUM(amount_krw) AS net_spend_krw
    FROM transactions
    GROUP BY ym
)
SELECT
    ym,
    net_spend_krw,
    SUM(net_spend_krw) OVER (ORDER BY ym ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative_krw
FROM monthly
ORDER BY ym;

-- Q5: 가맹점별 순지출 Top 10 (DENSE_RANK)
WITH m_stats AS (
    SELECT
        m.merchant_name,
        m.category,
        COUNT(*) AS tx_count,
        SUM(t.amount_krw) AS net_spend_krw,
        ROUND(AVG(CASE WHEN t.tx_type = 'SPEND' THEN t.amount_krw END), 0) AS avg_spend_krw
    FROM transactions t
    JOIN merchants m ON m.merchant_id = t.merchant_id
    GROUP BY m.merchant_id, m.merchant_name, m.category
)
SELECT
    DENSE_RANK() OVER (ORDER BY net_spend_krw DESC) AS rank_no,
    merchant_name,
    category,
    tx_count,
    net_spend_krw,
    avg_spend_krw
FROM m_stats
ORDER BY rank_no, merchant_name
LIMIT 10;

-- Q6: 중복 결제 후보 탐지 (동일 가맹점·동일 금액·2일 이내)
SELECT
    t1.tx_id AS tx_id_1,
    t2.tx_id AS tx_id_2,
    m.merchant_name,
    t1.tx_date AS date_1,
    t2.tx_date AS date_2,
    CAST(julianday(t2.tx_date) - julianday(t1.tx_date) AS INTEGER) AS day_gap,
    t1.amount_krw
FROM transactions t1
JOIN transactions t2
    ON t1.merchant_id = t2.merchant_id
   AND t1.amount_krw = t2.amount_krw
   AND t1.tx_type = 'SPEND'
   AND t2.tx_type = 'SPEND'
   AND t2.tx_id > t1.tx_id
   AND julianday(t2.tx_date) - julianday(t1.tx_date) BETWEEN 0 AND 2
JOIN merchants m ON m.merchant_id = t1.merchant_id
ORDER BY t1.tx_date;

-- Q7: 이상치(고액) 결제 탐지 (동일 카테고리 평균 대비 2배 초과)
WITH cat_avg AS (
    SELECT
        m.category,
        AVG(t.amount_krw) AS avg_amount_krw
    FROM transactions t
    JOIN merchants m ON m.merchant_id = t.merchant_id
    WHERE t.tx_type = 'SPEND'
    GROUP BY m.category
)
SELECT
    t.tx_id,
    t.tx_date,
    m.category,
    m.merchant_name,
    t.amount_krw,
    ROUND(ca.avg_amount_krw, 0) AS cat_avg_krw,
    ROUND(t.amount_krw * 1.0 / ca.avg_amount_krw, 2) AS ratio_to_avg
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
JOIN cat_avg ca ON ca.category = m.category
WHERE t.tx_type = 'SPEND'
  AND t.amount_krw > ca.avg_amount_krw * 2.0
ORDER BY ratio_to_avg DESC;

-- Q8: 결제 수단별 비중 및 환불 건수/금액
SELECT
    a.account_name,
    a.account_type,
    COUNT(*) AS total_tx,
    SUM(CASE WHEN t.tx_type = 'SPEND' THEN t.amount_krw ELSE 0 END) AS gross_spend_krw,
    SUM(CASE WHEN t.tx_type = 'REFUND' THEN 1 ELSE 0 END) AS refund_count,
    SUM(CASE WHEN t.tx_type = 'REFUND' THEN t.amount_krw ELSE 0 END) AS refund_krw,
    SUM(t.amount_krw) AS net_spend_krw
FROM transactions t
JOIN accounts a ON a.account_id = t.account_id
GROUP BY a.account_id, a.account_name, a.account_type
ORDER BY net_spend_krw DESC;

-- Q9: 요일별 소비 패턴 (0=일 ~ 6=토)
SELECT
    CASE strftime('%w', tx_date)
        WHEN '0' THEN '일'
        WHEN '1' THEN '월'
        WHEN '2' THEN '화'
        WHEN '3' THEN '수'
        WHEN '4' THEN '목'
        WHEN '5' THEN '금'
        ELSE '토'
    END AS weekday_kr,
    COUNT(*) AS spend_count,
    SUM(amount_krw) AS total_spend_krw,
    ROUND(AVG(amount_krw), 0) AS avg_spend_krw
FROM transactions
WHERE tx_type = 'SPEND'
GROUP BY strftime('%w', tx_date)
ORDER BY CAST(strftime('%w', tx_date) AS INTEGER);

-- Q10: 3개월 이상 연속(또는 3개 월 이상) 동일 금액 반복 결제(정기구독 후보) 탐지
SELECT
    m.merchant_name,
    m.category,
    t.amount_krw,
    COUNT(DISTINCT strftime('%Y-%m', t.tx_date)) AS active_months,
    MIN(t.tx_date) AS first_date,
    MAX(t.tx_date) AS last_date,
    SUM(t.amount_krw) AS total_paid_krw
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
WHERE t.tx_type = 'SPEND'
GROUP BY m.merchant_id, m.merchant_name, m.category, t.amount_krw
HAVING COUNT(DISTINCT strftime('%Y-%m', t.tx_date)) >= 3
ORDER BY active_months DESC, total_paid_krw DESC;
