# Kin Bakeshop Sales Analytics

**2024–2025 year-over-year sales and menu performance**  
Python · pandas · Matplotlib · Square POS · Business Analytics

An end-to-end analytics project built from my experience working at Kin Bakeshop. The pipeline cleans annual item-level Square sales exports, compares product and category performance, and generates charts for exploring menu and revenue trends.

[Analysis report](cafe_yoy_report.md) · [Charts](charts/) · [Pipeline](src/) · [Run a demo](#run-with-fictional-data)

## Key findings

| Metric | 2024 → 2025 |
| --- | ---: |
| Net sales | +29.5% |
| Units sold | +16.3% |
| Net sales per unit | +11.3% |
| GF mochi muffin category revenue | +56.3% |
| Mochi donut category revenue | +5.0% |
| Brioche donut category revenue | −65% |

Matcha Strawberry and Matcha Einspanner were the largest dollar-growth contributors among permanent menu items.

Net sales grew faster than units sold. This suggests changes in the realized revenue per unit, potentially including price, discount, or product-mix effects. The available summary data cannot distinguish those drivers independently.

## The analytical challenge

Rotating products are not offered equally often. Comparing two individual flavors' annual sales can confuse demand with availability. The analysis therefore uses different comparison levels:

| Menu type | Approach |
| --- | --- |
| Permanent drinks and Cinnamon Sugar mochi donut | Compare individual products over time |
| Rotating mochi donuts, GF muffins, and brioche donuts | Aggregate to category before comparing years |
| Individual rotating flavors | Rank combined revenue descriptively; do not infer demand |
| Other / seasonal items | Retain in overall totals; exclude from core menu comparisons |

These comparisons help identify categories worth investigating for menu planning, prep, and inventory. They do not establish the causal effect of a menu change.

## Analysis pipeline

| Stage | Implementation | Output |
| --- | --- | --- |
| 1. Clean and aggregate | [01_load_clean.py](src/01_load_clean.py) | One record per product-year |
| 2. Annual KPIs | [02_yearly_summary.py](src/02_yearly_summary.py) | Net sales, units, net sales per unit |
| 3. Menu classification | [03_classify_menu.py](src/03_classify_menu.py) | Permanent vs. rotating vs. other |
| 4. YoY and concentration | [04_yoy_analysis.py](src/04_yoy_analysis.py) | Item/category growth, flavor rankings, revenue shares |
| 5. Visualizations | [05_charts.py](src/05_charts.py) | Five PNG charts |

Key preprocessing decisions include dropping ad-hoc `Custom Amount` charges, normalizing category labels, coercing expected numeric fields, aggregating duplicate item-year records, and retaining the category with the largest net sales as the representative category. A zero prior-year baseline produces an undefined percentage change rather than a misleading growth rate.

[run_analysis.py](run_analysis.py) orchestrates these five stages. The scripts in `src/` are the canonical workflow; matching root-level scripts are older versions retained for history.

## Visual analysis

The existing [chart gallery](charts/) contains:

- [Annual net sales comparison](charts/01_total_sales_yoy.png)
- [Permanent menu item growth](charts/02_permanent_items_yoy.png)
- [Rotating category comparisons](charts/03_rotating_categories_yoy.png)
- [Top rotating flavors by combined revenue](charts/04_flavor_popularity.png)
- [Revenue concentration](charts/05_revenue_concentration.png)

## Run with fictional data

The original Square exports are not included. To let anyone evaluate the pipeline without access to company records, [demo.py](demo.py) generates small, entirely fictional Excel exports and runs the same five scripts.

From the repository root, with Python 3 installed:

```bash
python -m pip install -r requirements.txt
python demo.py
```

The demo writes only to a new `demo_results/` directory, with separate `data/`, `outputs/`, and `charts/` subfolders. It refuses to overwrite existing directories. To run it again, choose another directory:

```bash
python demo.py --demo-dir demo_results_2
```

The smoke test checks duplicate aggregation, non-menu exclusion, category classification, annual totals, undefined year-over-year percentage changes for new products, revenue-share reconciliation, and all expected files. **Demo results are fictional and should not be interpreted as Kin's actual sales.**

## Run with authorized Square exports

The expected files are described in [data/README.md](data/README.md):

```text
data/2024_Sales__Itemized_.xlsx
data/2025_Sales__Itemized_.xlsx
```

These item-level summaries include item names, categories, quantities, sales, refunds, and discounts. Run the analysis from the repository root with your authorized data:

```bash
python -m pip install -r requirements.txt
python run_analysis.py
```

For separate inputs and outputs:

```bash
python run_analysis.py --input-dir data --output-dir local_outputs --charts-dir local_charts
```

Generated output includes seven CSV files: cleaned sales, annual summary, classified sales, permanent item YoY, rotating category YoY, flavor popularity, and revenue concentration.

## Limitations

- Net sales per unit is not customer average order value.
- Item-level annual summaries cannot measure retention, unique customers, or daily/weekly seasonality.
- Rotating flavor performance depends on offering frequency as well as demand.
- Two annual snapshots cannot support reliable causal inference or a statistical claim of demand growth.
- The numeric cleaning step fills unparseable numeric entries with zero; additional source-data validation is advisable before making business decisions.

Future work: add exposure-adjusted flavor metrics, date-level analysis, and forecasting when suitable data become available.

## Data handling

The original POS export files are excluded from version control. The existing repository includes derived sales tables, reports, and charts, which should be treated as business information. Obtain authorization before publicly sharing company sales figures or adding further exports. The synthetic demo requires no company data.

## Author

Kylie Nguyen · Statistics and Data Science, UC Santa Barbara
