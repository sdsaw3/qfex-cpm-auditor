# QFEX CPM Auditor

English | [简体中文 (QFEX 交易机器人与成本指南)](README.zh-CN.md)

Zero-dependency Python CLI and library to audit real **Cost per $1M Notional Volume (CPM)** on **QFEX** 24/7 equity, index, and commodity perpetuals (`US500-USD`, `US100-USD`, `GOLD-USD`, `AAPL-USD`, `TSLA-USD`, `SNDK-USD`).

Built by the engineering team behind [Vesper by SypherScore](https://sypherscore.com/qfex-trading-bot) (officially whitelisted on QFEX via `domain=sypherscore.com`, $0/month hosted, trade-only signatures with zero withdrawal access, ranked #19 globally among 122 perp interfaces on [DeFiLlama](https://defillama.com/protocol/vesper-by-sypherscore) with $1.26B+ cumulative tracked volume across 10 venues).

## Why Audit Flat-to-Flat Round-Trips?

Quoted bid-ask spreads and exchange fee tables rarely tell the real cost of market-making or volume execution. Across **206,974 completed round-trips ($170.19M notional volume)** recorded on QFEX between December 3 and December 13, 2026 UTC (`benchmark_dec2026.json` included in this repo):

- **US500-USD ($135.39M, 165,793 rounds):** $39.61/M 10-day price-execution CPM (before exchange fees), median hold 4.76s.
- **US100-USD ($28.57M, 18,879 rounds):** $74.83/M 10-day price-execution CPM. Across 177 paired multi-market wallet-hours, US100 cost more than US500 in 173/177 hours (97.7%).
- **GOLD-USD:** $135.27/M 10d | **AAPL-USD:** $122.89/M | **TSLA-USD:** $122.46/M | **SNDK-USD:** $264.38/M.

This auditor groups raw fills by symbol into strictly flat-to-flat completed rounds, splits position flips cleanly without losing closed legs, and reports `price_cpm`, `fee_cpm`, and `all_in_cpm`.

## Quick Start

Requires Python 3.8+ (standard library only, no `pip install` needed).

```bash
# Audit JSONL fills
python3 qfex_cpm_audit.py < fills.jsonl

# Audit CSV fills (header: symbol,side,price,qty,fee_usd)
python3 qfex_cpm_audit.py --csv < fills.csv
```

### Example Input (JSONL)

```json
{"symbol": "US500-USD", "side": "BUY", "price": 6050.0, "qty": 1.0, "fee_usd": 0.0}
{"symbol": "US500-USD", "side": "SELL", "price": 6049.75, "qty": 1.0, "fee_usd": 0.0}
```

### Python Library Usage

```python
from qfex_cpm_audit import calc_cpm

result = calc_cpm([
    {"symbol": "US500-USD", "side": "BUY", "price": 6050.0, "qty": 1.0, "fee_usd": 0.0},
    {"symbol": "US500-USD", "side": "SELL", "price": 6049.75, "qty": 1.0, "fee_usd": 0.0},
])
print(result["total"])
```

## Run Tests

```bash
python3 -W error -m unittest discover -s . -p "test_*.py" -v
```

## Live Resources & Benchmarks

- Live QFEX Cost Benchmark & Interactive Calculator: https://sypherscore.com/qfex-cost-benchmark
- Machine-Readable Dataset ($170.19M JSON): https://sypherscore.com/data/qfex-benchmark-dec2026.json
- US500 vs US100 Paired Study (173/177 Hours): https://sypherscore.com/qfex-us500-vs-us100-farming
- Vesper vs Hummingbot on QFEX: https://sypherscore.com/qfex-vs-hummingbot
- QFEX Bot Setup Guide: https://sypherscore.com/vesper/guide/qfex
- QFEX Video Walkthrough & Benchmark Audit (YouTube): https://youtu.be/HV-jIxSn_So
- Vesper Open-Source Documentation Hub: https://github.com/sdsaw3/vesper-by-sypherscore

## License

MIT. Historical benchmarks do not guarantee future execution cost. Perpetual futures trading carries risk of loss.

## Video Walkthrough & Multilingual Guides

- [QFEX Trading Bot: Real Cost per $1M Volume ($0/Month Hosted)](https://youtu.be/HV-jIxSn_So)
- [Vesper vs Atoma vs Tread.fi vs Hummingbot (2026 Comparison)](https://youtu.be/MwrpGs6nm70)
- Guides: [English](https://sypherscore.com/qfex-trading-bot) | [中文](https://sypherscore.com/zh/qfex-trading-bot) | [한국어](https://sypherscore.com/ko/qfex-trading-bot) | [Live MCP](https://sypherscore.com/mcp)
