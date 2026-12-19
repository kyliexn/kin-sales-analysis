"""Run the real pipeline on small, entirely fictional Square-style exports.

No Kin transaction or sales data is used. Demo files stay separate from the
original analysis outputs.
"""
from __future__ import annotations

import argparse
import math
import os
from pathlib import Path
import subprocess
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent


def row(item: str, category: str, units: int, price: float) -> dict:
    sales = units * price
    return {
        "Item Name": item,
        "Category": category,
        "Items Sold": units,
        "Gross Sales": sales,
        "Items Refunded": 0,
        "Refunds": 0,
        "Discounts & Comps": 0,
        "Net Sales": sales,
        "Units Sold": units,
        "Units Refunded": 0,
    }


def make_exports(input_dir: Path) -> None:
    # Invented quantities and prices; product labels exercise existing rules.
    items = [
        ("Matcha Strawberry", "Drinks", 100, 130, 6),
        ("Einspanner: Matcha", "Drinks", 80, 90, 6),
        ("MD: Cinnamon Sugar", "Mochi Donuts", 60, 70, 4),
        ("MD: Demo Flavor A", "Mochi Donuts", 55, 65, 4),
        ("GFM: Demo Flavor B", "GF Mochi Muffins", 40, 60, 5),
        ("BD: Demo Flavor C", "Brioche Donuts", 30, 20, 5),
        ("Demo Seasonal", "Seasonal", 20, 30, 5),
    ]
    for year in (2024, 2025):
        records = [
            row(name, category, n24 if year == 2024 else n25, price)
            for name, category, n24, n25, price in items
        ]
        # Exercise duplicate item-year aggregation and category normalization.
        records.append(row("Matcha Strawberry", " drinks ", 5, 6))
        # Exercise exclusion of non-menu charges.
        records.append(row("Custom Amount", "Other", 1, 999))
        # Exercise an item with no prior-year sales.
        if year == 2025:
            records.append(row("Strawberry Milk", "Drinks", 12, 5))
        pd.DataFrame(records).to_excel(
            input_dir / f"{year}_Sales__Itemized_.xlsx", index=False
        )


def verify(outputs: Path, charts: Path) -> None:
    cleaned = pd.read_csv(outputs / "cleaned_sales.csv")
    classified = pd.read_csv(outputs / "classified_sales.csv")
    summary = pd.read_csv(outputs / "yearly_summary.csv").set_index("Year")
    perm = pd.read_csv(outputs / "permanent_items_yoy.csv").set_index("display_name")
    concentration = pd.read_csv(outputs / "revenue_concentration.csv")
    assert not cleaned.duplicated(["Item Name", "Year"]).any()
    assert "Custom Amount" not in set(cleaned["Item Name"])
    assert set(summary.index) == {2024, 2025}
    assert set(classified["menu_type"]).issuperset(
        {"Permanent Drink", "Permanent Donut", "Rotating: Mochi Donut Flavor",
         "Rotating: GF Muffin Flavor", "Rotating: Brioche Donut Flavor"}
    )
    assert cleaned.loc[
        (cleaned["Item Name"] == "Matcha Strawberry") & (cleaned["Year"] == 2024),
        "Units Sold",
    ].item() == 105
    assert summary.loc[2024, "total_net_sales"] == 2020
    assert summary.loc[2025, "total_net_sales"] == 2500
    assert math.isclose(concentration["revenue_share"].sum(), 1.0)
    assert pd.isna(perm.loc["Strawberry Milk", "pct_change"])
    expected = {
        "cleaned_sales.csv", "classified_sales.csv", "yearly_summary.csv",
        "permanent_items_yoy.csv", "rotating_categories_yoy.csv",
        "flavor_popularity.csv", "revenue_concentration.csv",
    }
    assert expected.issubset(p.name for p in outputs.glob("*.csv"))
    assert len(list(charts.glob("*.png"))) == 5


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo-dir", type=Path, default=Path("demo_results"))
    args = parser.parse_args()
    demo = args.demo_dir.resolve()
    # Never overwrite any existing data or analysis directories.
    if demo.exists():
        parser.error(f"{demo} already exists; choose a new --demo-dir.")
    inputs = demo / "data"
    outputs = demo / "outputs"
    charts = demo / "charts"
    inputs.mkdir(parents=True)
    make_exports(inputs)
    env = dict(os.environ, MPLBACKEND="Agg")
    subprocess.run(
        [sys.executable, str(ROOT / "run_analysis.py"),
         "--input-dir", str(inputs), "--output-dir", str(outputs),
         "--charts-dir", str(charts)],
        cwd=ROOT, env=env, check=True,
    )
    verify(outputs, charts)
    print(f"Demo checks passed. Fictional outputs: {outputs}")
    print(f"Fictional charts: {charts}")


if __name__ == "__main__":
    main()
