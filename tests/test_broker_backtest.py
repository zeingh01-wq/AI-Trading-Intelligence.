import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.position_sizing import ContractSpec
from trading_intelligence.broker_backtest import run_broker_spec_backtest


def fixture(prices, action="WAIT"):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    candles, decisions = [], []
    for i, (o, h, l, c) in enumerate(prices):
        stamp = start + timedelta(minutes=5 * i)
        candles.append(Candle(stamp.isoformat(), o, h, l, c, 1))
        decisions.append({
            "decision_time": (stamp + timedelta(minutes=5)).isoformat(),
            "action": action if i == 0 else "WAIT",
        })
    return candles, decisions


class BrokerSpecBacktestTests(unittest.TestCase):
    def setUp(self):
        self.spec = ContractSpec(100, .01, .01, .01, .01, 10.0)

    def test_requires_explicit_contract_spec(self):
        candles, decisions = fixture([(2000, 2001, 1999, 2000)] * 3, "BUY")
        with self.assertRaises(TypeError):
            run_broker_spec_backtest(candles, decisions, contract_spec=None)

    def test_buy_uses_lots_and_tick_value_and_liquidates(self):
        candles, decisions = fixture([
            (2000, 2001, 1999, 2000),
            (2001, 2003, 2000, 2002),
            (2002, 2003, 2001, 2002),
        ], "BUY")
        result = run_broker_spec_backtest(
            candles, decisions, contract_spec=self.spec,
            initial_equity=10000, risk_fraction=.01,
            stop_loss_pct=.10, take_profit_pct=.50,
            spread_bps=0, slippage_bps=0,
            commission_per_lot_per_side=0,
        )
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0].reason, "end_of_data")
        self.assertGreater(result.trades[0].quantity, 0)
        self.assertGreater(result.trades[0].pnl, 0)
        self.assertEqual(result.final_cash, result.equity_curve[-1]["equity"])

    def test_higher_tick_value_reduces_lot_size(self):
        candles, decisions = fixture([
            (2000, 2001, 1999, 2000),
            (2001, 2002, 2000, 2001),
            (2001, 2002, 2000, 2001),
        ], "BUY")
        larger = ContractSpec(100, .01, .02, .01, .01, 10.0)
        a = run_broker_spec_backtest(
            candles, decisions, contract_spec=self.spec, spread_bps=0,
            slippage_bps=0, stop_loss_pct=.05, take_profit_pct=.50,
        )
        b = run_broker_spec_backtest(
            candles, decisions, contract_spec=larger, spread_bps=0,
            slippage_bps=0, stop_loss_pct=.05, take_profit_pct=.50,
        )
        self.assertLessEqual(b.trades[0].quantity, a.trades[0].quantity)

    def test_costs_reduce_same_stream_realized_equity(self):
        candles, decisions = fixture([
            (2000, 2001, 1999, 2000),
            (2001, 2003, 2000, 2002),
            (2002, 2003, 2001, 2002),
        ], "BUY")
        free = run_broker_spec_backtest(
            candles, decisions, contract_spec=self.spec,
            spread_bps=0, slippage_bps=0,
        )
        costly = run_broker_spec_backtest(
            candles, decisions, contract_spec=self.spec,
            spread_bps=5, slippage_bps=2,
            commission_per_lot_per_side=5,
        )
        self.assertLess(costly.final_equity, free.final_equity)

    def test_rejects_bad_decision_timestamp(self):
        candles, decisions = fixture([(2000, 2001, 1999, 2000)] * 3)
        decisions[1]["decision_time"] = "2025-01-01T00:06:00+00:00"
        with self.assertRaises(ValueError):
            run_broker_spec_backtest(candles, decisions, contract_spec=self.spec)


if __name__ == "__main__":
    unittest.main()
