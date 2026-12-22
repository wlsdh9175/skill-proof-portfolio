-- Synthetic, anonymized personal expense analytics schema (SQLite)
-- NOTE: Zero real personal data. All accounts, merchants, and amounts are synthetic.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS merchants;
DROP TABLE IF EXISTS accounts;

CREATE TABLE accounts (
    account_id   INTEGER PRIMARY KEY,
    account_name TEXT NOT NULL UNIQUE,
    account_type TEXT NOT NULL CHECK (account_type IN ('CARD', 'CHECK', 'TRANSFER'))
);

CREATE TABLE merchants (
    merchant_id   INTEGER PRIMARY KEY,
    merchant_name TEXT NOT NULL UNIQUE,
    category      TEXT NOT NULL CHECK (category IN ('식비', '카페', '교통', '구독', '쇼핑', '통신/공과금', '기타'))
);

CREATE TABLE transactions (
    tx_id        INTEGER PRIMARY KEY,
    tx_date      TEXT NOT NULL,              -- ISO YYYY-MM-DD
    merchant_id  INTEGER NOT NULL,
    account_id   INTEGER NOT NULL,
    amount_krw   INTEGER NOT NULL,           -- positive = spend, negative = refund
    tx_type      TEXT NOT NULL CHECK (tx_type IN ('SPEND', 'REFUND')),
    memo         TEXT DEFAULT '',
    FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id),
    FOREIGN KEY (account_id)  REFERENCES accounts(account_id),
    CHECK ((tx_type = 'SPEND' AND amount_krw > 0) OR (tx_type = 'REFUND' AND amount_krw < 0))
);

CREATE INDEX idx_tx_date ON transactions(tx_date);
CREATE INDEX idx_tx_merchant ON transactions(merchant_id);
CREATE INDEX idx_tx_account ON transactions(account_id);
