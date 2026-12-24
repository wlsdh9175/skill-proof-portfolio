# BTT 백테스트

비트토렌트(BTT) +5% / -5% 규칙을 코드로 옮겨서 합성 데이터로 돌려 본 백테스트.

기본 실행은 `seed=42`로 만든 합성 1시간봉 360개를 쓴다. 실제 시세 CSV를 넣으면 같은 로직으로 돌아간다. 실제 계좌 수익이나 투자 조언은 아니다.

## 규칙
- 익절(`TAKE_PROFIT`): 진입가 대비 수익률 +5.0% 이상이면 전량 매도
- 관망(`HOLD`): -5.0% 초과 +5.0% 미만이면 유지
- 손절(`STOP_LOSS`): -5.0% 이하면 전량 매도
- 수수료: 편도 0.05%
- 쿨다운: 청산 후 2 bar 쉬었다가 재진입

## 파일
- `strategy.py`: `StrategyConfig`, `evaluate_signal`
- `data.py`: 합성 시계열 생성, CSV 로더
- `backtest.py`: 체결, 자산곡선, MDD, 승률, Profit Factor 계산
- `report.py`: CLI. `summary.json`, `trades.csv`, `equity_curve.png` 출력
- `tests/test_strategy.py`: 경계값(+5%, -4%, -5%), 쿨다운, 설정 검증, CSV 로드 테스트

## 실행
```bash
python3 -m unittest discover -s tests -v

# 합성 데이터로 실행
python3 report.py --out-dir outputs

# 실제 시세 CSV로 실행 (timestamp, close 컬럼)
python3 report.py --csv path/to/btt_hourly.csv --tp 0.05 --sl -0.05 --fee 0.0005
```

## 결과 (합성 데이터, seed=42, 360시간)
- 테스트 8개 통과
- 거래 18회 (익절 14, 손절 4, 종료 시 포지션 보유)
- 전략 수익률 +70.75% (같은 구간 단순 보유 +62.98%)
- 최대 낙폭 -19.21% (단순 보유 -17.89%)
- 승률 77.8%, Profit Factor 2.59, 평균 보유 16.7시간

![자산곡선](outputs/equity_curve.png)

## 한계
- 합성 시계열은 상승·하락·횡보 구간을 섞어서 규칙 동작만 확인하려고 만든 데이터다.
- 슬리피지, 호가 스프레드, 부분 체결은 넣지 않았다.
- 손절이 -5%로 손실을 끊어도 연속 손절이 나오면 낙폭은 그보다 커진다.
