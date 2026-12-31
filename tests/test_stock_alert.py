import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from stock_alert import build_email_body, choose_tickers, parse_tickers


class ChoosingTickers(unittest.TestCase):
    def test_commas_spaces_case_and_repeats(self):
        self.assertEqual(parse_tickers(" aapl, MSFT  brk-b,AAPL "), ["AAPL", "MSFT", "BRK-B"])

    def test_yahoo_style_symbols_are_allowed(self):
        self.assertEqual(parse_tickers("^GSPC EURUSD=X 7203.T"), ["^GSPC", "EURUSD=X", "7203.T"])

    def test_bad_symbols_are_refused(self):
        for bad in ["AAPL;MSFT", "$AAPL", "-x"]:
            with self.assertRaises(ValueError):
                parse_tickers(bad)

    def test_command_line_beats_variable_beats_default(self):
        self.assertEqual(choose_tickers(["AAPL"], {"TICKERS": "MSFT"}), ["AAPL"])
        self.assertEqual(choose_tickers([], {"TICKERS": "MSFT, QQQ"}), ["MSFT", "QQQ"])
        self.assertEqual(choose_tickers([], {"TICKERS": ""}), ["SPY"])
        self.assertEqual(choose_tickers([], {}), ["SPY"])


class Report(unittest.TestCase):
    def test_big_moves_go_on_top_and_errors_are_shown(self):
        body = build_email_body([
            {"ticker": "AAA", "prev_close": 100.0, "current_close": 96.0, "pct_change": -4.0},
            {"ticker": "BBB", "prev_close": 50.0, "current_close": 50.5, "pct_change": 1.0},
            {"ticker": "CCC", "error": "Not enough data"},
        ])
        top, summary = body.split("Full daily summary:")
        self.assertIn("AAA: -4.00%", top)
        self.assertNotIn("BBB", top)
        self.assertIn("BBB: +1.00%", summary)
        self.assertIn("CCC: ⚠️ Not enough data", summary)


if __name__ == "__main__":
    unittest.main()
