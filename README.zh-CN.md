# QFEX CPM 成本审计工具与 24/7 美股合约自动化做市指南 (2026年12月)

[English README](README.md) | 简体中文

这是一个零依赖 Python 命令行工具与函数库,用于核算 **QFEX** 24/7 美股、指数和大宗商品永续合约 (`US500-USD`、`US100-USD`、`GOLD-USD`、`AAPL-USD`、`TSLA-USD`、`SNDK-USD`) 的真实每百万美元成交成本 (**CPM, Cost per $1M Notional Volume**)。

由 [Vesper by SypherScore](https://sypherscore.com/zh/qfex-trading-bot) 工程团队维护。Vesper 是 QFEX 官方白名单非托管交易机器人 (`domain=sypherscore.com`),无需月费 ($0/月),无需自备 VPS,通过只读交易签名授权运行,不具备提现权限。

## 为什么必须按平仓回合 (Flat-to-Flat) 核算真实成本

只看交易所盘口价差或费率表,往往会严重低估做市与刷量的真实损耗。我们对 2026 年 12 月 3 日至 12 月 21 日期间 QFEX 实盘成交记录进行了逐笔核算 (含仓库内置的 12 月公开样本 `benchmark_dec2026.json`,206,974 笔完整平仓回合,名义成交量 $170.19M):

- **US500-USD ($135.39M, 165,793 笔回合):** 10 天纯价差执行 CPM 为 $39.61/M (不含交易所手续费),中位持仓时间 4.76 秒。随着账户 30 天滚动成交量提升至 0% Maker 费率档位,US500 综合执行成本可压低至 $15-$20/M 区间。
- **US100-USD ($28.57M, 18,879 笔回合):** 10 天纯价差执行 CPM 为 $74.83/M。在 177 个同钱包同时段对比小时中,US100 有 173 个小时比 US500 更贵 (占比 97.7%)。
- **其他合约 10 天参考:** `GOLD-USD` $135.27/M, `AAPL-USD` $122.89/M, `TSLA-USD` $122.46/M, `SNDK-USD` $264.38/M。

## 在 QFEX 上降低刷量与做市成本的几个实操要点

1. **优先选择流动性最深的指数合约:** 同样资金跑 `US500-USD` 的每百万成本通常只有 `US100-USD` 的一半左右,周末和美股盘前盘后差距更大。
2. **区分手续费返佣与执行滑点:** 通过 Vesper 推荐链接 (`https://qfex.com/@Vesper`) 注册可获得 30% 手续费返现,同时参与 Vesper 每周奖励池。但返佣只能抵消手续费,无法弥补追单和逆向选择造成的滑点。
3. **关注退出单 (Exit) 的执行方式:** 被动挂单退出在单边行情中容易被扫穿。Vesper QFEX 面板提供 Smart Taker 退出模式,可在盘口偏移时控制主动吃单阈值,避免单笔极端亏损拉高整天 CPM。
4. **单账户多市场并行:** 同一笔保证金可在 Vesper QFEX 面板同时运行 1 到 2 个市场,并独立设置停止条件。

## 快速运行审计脚本

需要 Python 3.8+ (仅使用标准库,无需 `pip install`):

```bash
# 审计 JSONL 成交记录
python3 qfex_cpm_audit.py < fills.jsonl

# 审计 CSV 成交记录 (表头: symbol,side,price,qty,fee_usd)
python3 qfex_cpm_audit.py --csv < fills.csv
```

## 相关中文与英文页面

- Vesper QFEX 交易机器人中文页: https://sypherscore.com/zh/qfex-trading-bot
- QFEX 刷量与积分策略指南 (中文): https://sypherscore.com/zh/how-to-farm-qfex
- QFEX 交易机器人英文主页: https://sypherscore.com/qfex-trading-bot
- QFEX 实时执行成本基准与计算器: https://sypherscore.com/qfex-cost-benchmark
- QFEX 交互式配置教程: https://sypherscore.com/vesper/guide/qfex
- QFEX 实盘成本与机器人演示视频 (YouTube): https://youtu.be/HV-jIxSn_So
- Vesper DeFiLlama 数据页: https://defillama.com/protocol/vesper-by-sypherscore

## 免责声明

MIT 协议开源。历史实盘数据不代表未来执行成本,永续合约交易存在爆仓与本金亏损风险,请自行评估仓位与杠杆。
