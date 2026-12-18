import importlib.util
import unittest
from pathlib import Path

module_path = (
    Path(__file__).parents[1]
    / "custom_components"
    / "btc_trading_engine"
    / "value.py"
)
spec = importlib.util.spec_from_file_location("btc_value", module_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
get_nested_value = module.get_nested_value


class NestedValueTests(unittest.TestCase):
    def test_nested_value(self):
        payload = {"filter_diagnostics": {"all_filters": {"rsi_in_buy_range": False}}}
        self.assertFalse(
            get_nested_value(
                payload,
                ("filter_diagnostics", "all_filters", "rsi_in_buy_range"),
            )
        )

    def test_missing_value(self):
        self.assertIsNone(get_nested_value({}, ("missing", "value")))


if __name__ == "__main__":
    unittest.main()
