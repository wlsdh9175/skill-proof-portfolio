# Skill Proof Portfolio

이력서에 적은 `Python · SQL · R · C` 역량을 **실행 가능한 코드·테스트·시각화 결과**로 증명하기 위한 포트폴리오 저장소입니다.

> **안내**
> - 모든 데이터는 **합성(synthetic) 또는 익명화** 데이터이며 실제 개인정보·실거래 수익은 포함하지 않습니다.
> - 현재 이 저장소는 검토용 **비공개(private)** 상태로 세팅되어 있습니다.

## 구성
| 폴더 | 언어/도구 | 핵심 내용 | 검증 상태 |
| --- | --- | --- | --- |
| [`btt-paper-backtest/`](btt-paper-backtest/) | Python 3.12, `unittest`, `matplotlib` | BTT `+5% / -5%` 규칙 기반 페이퍼 트레이딩 백테스트 + 차트 | ✅ 실행·테스트 통과 (8/8) |
| [`expense-analytics-sql/`](expense-analytics-sql/) | SQLite 3.46, Python | 합성 결제 70건 스키마 + 분석 쿼리 10종 + `RESULTS.md` + 차트 | ✅ 10개 쿼리 실행 완료 |
| [`r-c-verification/`](r-c-verification/) | C, R | 경량 수익률 통계(`signal_stats.c`) · CSV 요약(`expense_summary.R`) | ⏳ 로컬 실행 대기 (`gcc`/`Rscript` 미설치) |

## 문서
- [`PORTFOLIO_ADDENDUM.md`](PORTFOLIO_ADDENDUM.md): 지원서 첨부용 1~2장 요약 및 이력서 복붙 문구
- [`PROFILE_README_DRAFT.md`](PROFILE_README_DRAFT.md): GitHub 프로필 README 초안 (`wlsdh9175/wlsdh9175`)
