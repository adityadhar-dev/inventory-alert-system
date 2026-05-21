"""
Inventory Alert System
----------------------
Reads stock data from a CSV file, detects low-stock and overstock conditions,
generates reorder suggestions, and produces summary reports.

Inspired by real-world AI-driven inventory optimisation work in pharmaceutical
manufacturing operations.

Usage:
    python inventory.py --check          # Check stock levels and show alerts
    python inventory.py --report         # Full inventory report
    python inventory.py --add            # Add/update a product
    python inventory.py --simulate       # Run a demand simulation
    python inventory.py --demo           # Load sample data and run a demo
"""

import csv
import json
import os
import sys
import argparse
import random
from datetime import date, datetime, timedelta


# ── Config ─────────────────────────────────────────────────────────────────────

INVENTORY_FILE = "inventory.csv"
LOG_FILE = "inventory_log.json"

INVENTORY_HEADER = [
    "SKU", "Product Name", "Category", "Current Stock", "Min Stock",
    "Max Stock", "Unit", "Unit Cost (INR)", "Supplier", "Last Updated"
]

SAMPLE_DATA = [
    ["MED001", "Paracetamol 500mg", "Tablets", "450", "500", "5000", "strips", "120", "PharmaCorp India", str(date.today())],
    ["MED002", "Amoxicillin 250mg", "Capsules", "820", "300", "3000", "strips", "280", "MedSource Ltd", str(date.today())],
    ["MED003", "Ibuprofen 400mg", "Tablets", "150", "400", "4000", "strips", "95", "PharmaCorp India", str(date.today())],
    ["RAW001", "Lactose Powder", "Raw Material", "85", "100", "1000", "kg", "450", "ChemBase Pvt Ltd", str(date.today())],
    ["RAW002", "Gelatin Capsules", "Raw Material", "12000", "5000", "50000", "units", "2", "CapsuleTech", str(date.today())],
    ["RAW003", "Ethanol 99%", "Solvent", "38", "50", "500", "liters", "180", "SolvChem India", str(date.today())],
    ["PKG001", "Blister Packs", "Packaging", "2500", "3000", "30000", "units", "5", "PackPro Ltd", str(date.today())],
    ["PKG002", "Carton Boxes 10x", "Packaging", "180", "200", "2000", "units", "25", "PackPro Ltd", str(date.today())],
    ["EQP001", "Distilled Water", "Utility", "420", "100", "1000", "liters", "15", "AquaPure", str(date.today())],
    ["EQP002", "Nitrile Gloves M", "Safety", "50", "200", "2000", "boxes", "350", "SafetyFirst", str(date.today())],
]


# ── File helpers ───────────────────────────────────────────────────────────────

def load_inventory():
    if not os.path.exists(INVENTORY_FILE):
        return []
    with open(INVENTORY_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_inventory(items):
    with open(INVENTORY_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=INVENTORY_HEADER)
        writer.writeheader()
        writer.writerows(items)


def log_event(event_type, sku, message):
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            try:
                logs = json.load(f)
            except json.JSONDecodeError:
                logs = []
    logs.append({
        "timestamp": datetime.now().isoformat(),
        "event": event_type,
        "sku": sku,
        "message": message
    })
    with open(LOG_FILE, "w") as f:
        json.dump(logs[-1000:], f, indent=2)


# ── Core logic ─────────────────────────────────────────────────────────────────

def classify_stock(item):
    current = int(item["Current Stock"])
    minimum = int(item["Min Stock"])
    maximum = int(item["Max Stock"])
    pct = (current / maximum) * 100 if maximum > 0 else 0

    if current < minimum:
        return "CRITICAL", pct
    elif current < minimum * 1.2:
        return "LOW", pct
    elif current > maximum * 0.9:
        return "OVERSTOCK", pct
    else:
        return "OK", pct


def reorder_quantity(item):
    """Calculate suggested reorder quantity to reach 60% of max stock."""
    current = int(item["Current Stock"])
    maximum = int(item["Max Stock"])
    target = int(maximum * 0.6)
    return max(0, target - current)


# ── Commands ───────────────────────────────────────────────────────────────────

def check_stock():
    items = load_inventory()
    if not items:
        print("No inventory data. Run: python inventory.py --demo")
        return

    critical, low, overstock, ok = [], [], [], []

    for item in items:
        status, pct = classify_stock(item)
        entry = (item, status, pct)
        if status == "CRITICAL":
            critical.append(entry)
        elif status == "LOW":
            low.append(entry)
        elif status == "OVERSTOCK":
            overstock.append(entry)
        else:
            ok.append(entry)

    print(f"\n{'='*65}")
    print(f"  INVENTORY ALERT CHECK  —  {date.today()}")
    print(f"{'='*65}")
    print(f"  Total SKUs: {len(items)}  |  OK: {len(ok)}  |  Low: {len(low)}  |  Critical: {len(critical)}  |  Overstock: {len(overstock)}")
    print(f"{'='*65}\n")

    if critical:
        print("🔴 CRITICAL — Below minimum stock (ORDER IMMEDIATELY):")
        for item, _, pct in critical:
            qty = reorder_quantity(item)
            cost = qty * float(item["Unit Cost (INR)"])
            print(f"   {item['SKU']:<8} {item['Product Name']:<28} Stock: {item['Current Stock']} {item['Unit']:<8} → Reorder: {qty} units  (₹{cost:,.0f})")
            log_event("CRITICAL", item["SKU"], f"Stock at {item['Current Stock']} — below minimum {item['Min Stock']}")
        print()

    if low:
        print("🟡 LOW — Approaching minimum stock (order soon):")
        for item, _, pct in low:
            qty = reorder_quantity(item)
            print(f"   {item['SKU']:<8} {item['Product Name']:<28} Stock: {item['Current Stock']} {item['Unit']:<8} → Reorder: {qty} units")
        print()

    if overstock:
        print("🔵 OVERSTOCK — Excess stock (review procurement plan):")
        for item, _, pct in overstock:
            print(f"   {item['SKU']:<8} {item['Product Name']:<28} Stock: {item['Current Stock']} {item['Unit']:<8} (Max: {item['Max Stock']})")
        print()

    if not critical and not low:
        print("✅ All critical items are within safe stock levels.\n")


def full_report():
    items = load_inventory()
    if not items:
        print("No inventory data. Run: python inventory.py --demo")
        return

    total_value = sum(
        int(i["Current Stock"]) * float(i["Unit Cost (INR)"]) for i in items
    )

    print(f"\n{'='*90}")
    print(f"  FULL INVENTORY REPORT  —  {date.today()}")
    print(f"{'='*90}")
    print(f"\n  Total inventory value: ₹{total_value:,.2f}\n")
    print(f"  {'SKU':<8} {'Product':<28} {'Category':<16} {'Stock':<8} {'Min':<6} {'Max':<6} {'Status':<10} {'Fill%'}")
    print(f"  {'-'*86}")

    for item in items:
        status, pct = classify_stock(item)
        status_icon = {"CRITICAL": "🔴", "LOW": "🟡", "OVERSTOCK": "🔵", "OK": "✅"}.get(status, "")
        bar_len = int(pct / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        print(
            f"  {item['SKU']:<8} {item['Product Name'][:27]:<28} {item['Category'][:15]:<16} "
            f"{item['Current Stock']:<8} {item['Min Stock']:<6} {item['Max Stock']:<6} "
            f"{status_icon} {status:<8}  [{bar}] {pct:.0f}%"
        )

    print(f"\n  Total items: {len(items)}  |  Total inventory value: ₹{total_value:,.2f}")


def add_item():
    print("\n--- Add / Update Product ---")
    items = load_inventory()
    sku = input("SKU (e.g. MED004): ").strip().upper()

    existing = next((i for i in items if i["SKU"] == sku), None)
    if existing:
        print(f"Found existing item: {existing['Product Name']} (current stock: {existing['Current Stock']})")
        new_stock = input("New stock quantity (leave blank to keep): ").strip()
        if new_stock:
            existing["Current Stock"] = new_stock
            existing["Last Updated"] = str(date.today())
        save_inventory(items)
        print(f"✓ Updated {sku}")
        return

    name = input("Product name: ").strip()
    category = input("Category: ").strip()
    current = input("Current stock: ").strip()
    minimum = input("Minimum stock (reorder point): ").strip()
    maximum = input("Maximum stock: ").strip()
    unit = input("Unit (e.g. kg, strips, units): ").strip()
    cost = input("Unit cost in INR: ").strip()
    supplier = input("Supplier name: ").strip()

    items.append({
        "SKU": sku, "Product Name": name, "Category": category,
        "Current Stock": current, "Min Stock": minimum, "Max Stock": maximum,
        "Unit": unit, "Unit Cost (INR)": cost, "Supplier": supplier,
        "Last Updated": str(date.today())
    })
    save_inventory(items)
    print(f"\n✓ {name} ({sku}) added to inventory.")


def simulate_demand():
    """Simulate daily consumption for 7 days and show projected stockouts."""
    items = load_inventory()
    if not items:
        print("No inventory data. Run: python inventory.py --demo")
        return

    print("\n--- 7-Day Demand Simulation ---")
    print("(Simulating random daily consumption at 1-5% of max stock per day)\n")
    print(f"  {'SKU':<8} {'Product':<28} {'Today':<8} {'Day 7':<8} {'Stockout?'}")
    print(f"  {'-'*70}")

    warnings = []
    for item in items:
        current = int(item["Current Stock"])
        minimum = int(item["Min Stock"])
        daily_rate = max(1, int(int(item["Max Stock"]) * random.uniform(0.01, 0.05)))
        projected = max(0, current - (daily_rate * 7))
        stockout = "⚠ YES" if projected < minimum else "No"
        if projected < minimum:
            days_until = max(0, int((current - minimum) / daily_rate))
            warnings.append((item["Product Name"], item["SKU"], days_until, item["Supplier"]))
        print(f"  {item['SKU']:<8} {item['Product Name'][:27]:<28} {current:<8} {projected:<8} {stockout}")

    if warnings:
        print("\n  Projected stockout warnings:")
        for name, sku, days, supplier in warnings:
            print(f"   → {name} ({sku}): ~{days} days. Contact supplier: {supplier}")


def load_demo():
    with open(INVENTORY_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(INVENTORY_HEADER)
        writer.writerows(SAMPLE_DATA)
    # Manually set some to critical for demo effect
    items = load_inventory()
    items[0]["Current Stock"] = "350"  # below min 500 — CRITICAL
    items[2]["Current Stock"] = "150"  # below min 400 — CRITICAL
    items[3]["Current Stock"] = "85"   # below min 100 — CRITICAL
    items[5]["Current Stock"] = "38"   # below min 50 — CRITICAL
    save_inventory(items)
    print("✓ Demo data loaded.\n")
    check_stock()


# ── Entry point ────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Inventory Alert System")
    parser.add_argument("--check", action="store_true", help="Check stock levels and show alerts")
    parser.add_argument("--report", action="store_true", help="Full inventory report")
    parser.add_argument("--add", action="store_true", help="Add or update a product")
    parser.add_argument("--simulate", action="store_true", help="Run 7-day demand simulation")
    parser.add_argument("--demo", action="store_true", help="Load sample data and run demo")
    args = parser.parse_args()

    if args.check:
        check_stock()
    elif args.report:
        full_report()
    elif args.add:
        add_item()
    elif args.simulate:
        simulate_demand()
    elif args.demo:
        load_demo()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
