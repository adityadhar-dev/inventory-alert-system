# Inventory Alert System

A Python CLI tool that reads stock data from CSV, detects low-stock and overstock conditions, generates reorder suggestions, and simulates demand forecasting.

Built from real-world experience deploying AI-driven inventory optimisation in a pharmaceutical manufacturing environment.

## Features

- Real-time stock level alerts: Critical / Low / Overstock / OK classification
- Automatic reorder quantity calculation based on configurable min/max thresholds
- 7-day demand simulation with projected stockout warnings
- Full inventory report with visual fill-level bars and total inventory value (INR)
- Persistent alert logging to JSON for audit trail
- Add / update products interactively

## Quick Start

```bash
git clone https://github.com/adityadhar-dev/inventory-alert-system.git
cd inventory-alert-system

# Run demo with sample pharmaceutical inventory data
python inventory.py --demo

# Check current stock alerts
python inventory.py --check

# Full inventory report
python inventory.py --report

# Simulate 7 days of demand
python inventory.py --simulate

# Add or update a product
python inventory.py --add
```

## Example Output

```
=================================================================
  INVENTORY ALERT CHECK  —  2025-06-01
=================================================================
  Total SKUs: 10  |  OK: 5  |  Low: 1  |  Critical: 4  |  Overstock: 0
=================================================================

🔴 CRITICAL — Below minimum stock (ORDER IMMEDIATELY):
   MED001   Paracetamol 500mg            Stock: 350 strips   → Reorder: 2650 units  (₹3,18,000)
   MED003   Ibuprofen 400mg              Stock: 150 strips   → Reorder: 2250 units  (₹2,13,750)
   RAW001   Lactose Powder               Stock: 85 kg        → Reorder: 515 units   (₹2,31,750)
   RAW003   Ethanol 99%                  Stock: 38 liters    → Reorder: 262 units   (₹47,160)

✅ All other items are within safe levels.
```

## How It Works

Stock is classified into 4 states:

| Status | Condition |
|---|---|
| 🔴 CRITICAL | Current stock < minimum threshold |
| 🟡 LOW | Current stock < 120% of minimum |
| 🔵 OVERSTOCK | Current stock > 90% of maximum |
| ✅ OK | Within healthy range |

Reorder quantity is calculated to bring stock to 60% of the defined maximum — balancing replenishment with storage cost.

## Tech Stack

- Python 3.x
- Standard library only: `csv`, `json`, `os`, `sys`, `argparse`, `random`, `datetime`

## Real-World Background

This project is based on inventory optimisation work done at a pharmaceutical manufacturing unit, where stockouts of raw materials directly halt production lines. The tool is designed to be simple, transparent, and auditable — no black-box ML, just clear threshold logic that non-technical operations managers can understand and trust.

---

Built by Aditya Dhar | [LinkedIn](https://www.linkedin.com/in/aditya-dhar-777921242)

