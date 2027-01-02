"""Tests for agent.py. Run: python3 -m unittest -v"""

import unittest

from agent import route, run_agent, tool_calculator, tool_unit_converter


class CalculatorTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(tool_calculator("24 * 1.8 + 32")["result"], 75.2)

    def test_rejects_names_and_calls(self):
        for bad in ("__import__('os')", "open('x')", "x + 1"):
            with self.assertRaises(ValueError):
                tool_calculator(bad)

    def test_rejects_huge_exponent(self):
        with self.assertRaises(ValueError):
            tool_calculator("10 ** 100")


class ConverterTests(unittest.TestCase):
    def test_watts_to_kilowatts(self):
        self.assertEqual(tool_unit_converter(1500, "W", "kW")["result"], 1.5)

    def test_gb_to_gib(self):
        self.assertAlmostEqual(
            tool_unit_converter(32, "GB", "GiB")["result"], 29.8023, places=4
        )

    def test_celsius_to_fahrenheit(self):
        self.assertEqual(tool_unit_converter(100, "C", "F")["result"], 212.0)

    def test_rejects_cross_dimension(self):
        with self.assertRaises(ValueError):
            tool_unit_converter(1, "W", "GB")


class AgentTests(unittest.TestCase):
    def test_router_picks_allowlisted_tools(self):
        self.assertEqual(route("calculate 1 + 2").tool, "calculator")
        self.assertEqual(route("convert 1500 W to kW").tool, "unit_converter")
        self.assertEqual(route("word count for: hello world").tool, "text_stats")

    def test_unknown_request_is_refused_not_guessed(self):
        with self.assertRaises(ValueError):
            run_agent("please book me a flight")

    def test_end_to_end_with_trace(self):
        result = run_agent("convert 1500 W to kW")
        self.assertEqual(result.answer, "1500 W = 1.5 kW")
        self.assertEqual(len(result.steps), 1)
        self.assertEqual(result.steps[0].tool, "unit_converter")

    def test_step_limit_must_be_positive(self):
        with self.assertRaises(ValueError):
            run_agent("calculate 1 + 2", max_steps=0)


if __name__ == "__main__":
    unittest.main()
