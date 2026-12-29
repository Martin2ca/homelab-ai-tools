# Data Center Rack Power Calculator

Rack IT load → current, breaker headroom (80% continuous rule), heat to remove (BTU/hr and tons), facility draw at a given PUE, and daily energy.

## Formulas
- Amps = Watts / (Volts × power factor)
- BTU/hr = Watts × 3.412
- Tons of cooling = BTU/hr / 12,000

## Run
```bash
python3 rack_power.py --watts 5000 --volts 208 --breaker 30
```

## Example output
```
current          : 25.3 A  (84% of 30 A breaker)
80% continuous   : OVER — continuous load should stay <= 24 A
heat to remove   : 17,060 BTU/hr  (1.42 tons of cooling)
facility draw    : ~7,000 W at PUE 1.4
```

## Limits
Single-phase estimate for learning/planning. Real installs follow electrical code, manufacturer specs, and the authority having jurisdiction — not a script.

## License
MIT

*Drafted with AI assistance; reviewed and approved by me.*
