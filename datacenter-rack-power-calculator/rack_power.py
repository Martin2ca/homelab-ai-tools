#!/usr/bin/env python3
"""Rack power, current, and cooling calculator.

Formulas (single-phase):
  Amps        = Watts / (Volts * power factor)
  BTU/hr      = Watts * 3.412
  Tons of AC  = BTU/hr / 12,000
Rule of thumb: keep continuous load <= 80% of breaker rating.
"""
import argparse

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--watts", type=float, required=True, help="total IT load in watts")
    p.add_argument("--volts", type=float, default=208, help="supply voltage (default 208)")
    p.add_argument("--pf", type=float, default=0.95, help="power factor (default 0.95)")
    p.add_argument("--breaker", type=float, default=30, help="breaker rating in amps (default 30)")
    p.add_argument("--pue", type=float, default=1.4, help="facility PUE for total draw estimate (default 1.4)")
    a = p.parse_args()
    amps = a.watts / (a.volts * a.pf)
    btu = a.watts * 3.412
    print(f"IT load: {a.watts:,.0f} W at {a.volts:.0f} V, PF {a.pf}")
    print(f"  current          : {amps:.1f} A  ({amps / a.breaker * 100:.0f}% of {a.breaker:.0f} A breaker)")
    print(f"  80% continuous   : {'OK' if amps <= 0.8 * a.breaker else 'OVER — continuous load should stay <= ' + f'{0.8 * a.breaker:.0f} A'}")
    print(f"  heat to remove   : {btu:,.0f} BTU/hr  ({btu / 12000:.2f} tons of cooling)")
    print(f"  facility draw    : ~{a.watts * a.pue:,.0f} W at PUE {a.pue}")
    print(f"  energy           : {a.watts * 24 / 1000:.1f} kWh/day IT, ~{a.watts * a.pue * 24 / 1000:.1f} kWh/day facility")

if __name__ == "__main__":
    main()
