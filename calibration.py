#!/usr/bin/env python3
"""Compute the HX711 calibration factor from a CSV of known weights and raw readings.
Usage: python3 calibration.py load_cell_calibration.csv
Raw readings must be the tared HX711 values (get_value) for each known weight."""
import csv
import sys

def main(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                rows.append((r["position"], float(r["known_kg"]), float(r["raw_reading"])))
            except ValueError:
                continue   # skip empty or example rows
    if not rows:
        print("No numeric rows found. Fill raw_reading with real HX711 values.")
        return
    factors = [(p, raw / kg) for p, kg, raw in rows if kg > 0]
    mean = sum(f for _, f in factors) / len(factors)
    print(f"Calibration factor (raw per kg): {mean:.2f}")
    print("Set LOADCELL_CAL_FACTOR to this value in config.h")
    for p, f in factors:
        print(f"  {p:12s} factor {f:10.2f}  error vs mean {100*(f-mean)/mean:+.2f} %")
    worst = max(abs(100*(f-mean)/mean) for _, f in factors)
    print("Corner error is high: check load cell mounting." if worst > 1.0 else "Corner error OK (under 1 percent).")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "load_cell_calibration.csv")
