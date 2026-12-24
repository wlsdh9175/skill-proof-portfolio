# Synthetic 70-row expense CSV summary (base R, no packages).
# Run from this folder:
#   Rscript expense_summary.R

# Resolve path from this script file so it runs from any working directory.
args <- commandArgs(trailingOnly = FALSE)
script_arg <- grep("^--file=", args, value = TRUE)
script_dir <- if (length(script_arg) == 1) dirname(sub("^--file=", "", script_arg)) else "."
csv_path <- file.path(
    script_dir, "..", "..", "expense-analytics-sql", "outputs", "transactions_synthetic.csv"
)
df <- read.csv(csv_path, fileEncoding = "UTF-8", stringsAsFactors = FALSE)

df$ym <- substr(df$tx_date, 1, 7)

cat("=== Dataset Summary ===\n")
cat(sprintf("Rows: %d | Period: %s ~ %s\n", nrow(df), min(df$tx_date), max(df$tx_date)))
cat(sprintf("Net spend (KRW): %s\n\n", format(sum(df$amount_krw), big.mark = ",")))

cat("=== Monthly Net Spend ===\n")
monthly <- aggregate(amount_krw ~ ym, data = df, FUN = sum)
print(monthly[order(monthly$ym), ], row.names = FALSE)

cat("\n=== Category Summary (Net Spend & Count) ===\n")
cat_sum <- aggregate(amount_krw ~ category, data = df, FUN = sum)
cat_cnt <- aggregate(tx_id ~ category, data = df, FUN = length)
summary_tbl <- merge(cat_sum, cat_cnt, by = "category")
names(summary_tbl) <- c("category", "net_spend_krw", "tx_count")
summary_tbl$share_pct <- round(summary_tbl$net_spend_krw * 100 / sum(summary_tbl$net_spend_krw), 1)
print(summary_tbl[order(-summary_tbl$net_spend_krw), ], row.names = FALSE)
