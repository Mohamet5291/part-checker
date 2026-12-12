"""Part Dimension Checker

Reads measured part dimensions from a CSV file, checks each one against its
tolerance, prints a summary, saves a report CSV, and draws a pass/fail chart.

Usage:
    python checker.py                 # uses parts.csv
    python checker.py my_parts.csv    # uses your own file

Expected CSV columns: part_name, nominal_mm, tolerance_mm, measured_mm
"""

import csv
import sys


def load_parts(path):
    """Read the CSV. Return (valid_rows, problems).

    Bad rows (blank or non-numeric values) are skipped and listed in
    `problems` so one typo doesn't crash the whole run.
    """
    parts, problems = [], []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):  # line 1 is the header
            name = (row.get("part_name") or "").strip() or f"(row {line_no})"
            try:
                nominal = float(row["nominal_mm"])
                tol = float(row["tolerance_mm"])
                measured = float(row["measured_mm"])
            except (TypeError, ValueError, KeyError):
                problems.append(f"Line {line_no}: '{name}' has a missing or invalid number, skipped")
                continue
            parts.append({"part_name": name, "nominal_mm": nominal,
                          "tolerance_mm": tol, "measured_mm": measured})
    return parts, problems


def check_part(part):
    """Add deviation and PASS/FAIL to a part."""
    deviation = round(part["measured_mm"] - part["nominal_mm"], 4)
    part["deviation_mm"] = deviation
    part["status"] = "PASS" if abs(deviation) <= part["tolerance_mm"] else "FAIL"
    return part


def print_summary(parts, problems):
    print(f"{'Part':<28}{'Nominal':>9}{'Measured':>10}{'Dev':>8}{'Tol':>7}  Status")
    print("-" * 71)
    for p in parts:
        print(f"{p['part_name']:<28}{p['nominal_mm']:>9.2f}{p['measured_mm']:>10.2f}"
              f"{p['deviation_mm']:>+8.2f}{p['tolerance_mm']:>7.2f}  {p['status']}")
    passed = sum(p["status"] == "PASS" for p in parts)
    failed = len(parts) - passed
    rate = 100 * passed / len(parts) if parts else 0
    print("-" * 71)
    print(f"Checked {len(parts)} parts: {passed} passed, {failed} failed ({rate:.0f}% pass rate)")
    for msg in problems:
        print("WARNING:", msg)


def save_report(parts, path="report.csv"):
    fields = ["part_name", "nominal_mm", "tolerance_mm", "measured_mm", "deviation_mm", "status"]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(parts)
    print(f"Saved report to {path}")


def save_chart(parts, path="chart.png"):
    """Bar chart of deviation as a % of tolerance. Beyond +/-100% = FAIL."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed, skipping chart (pip install matplotlib)")
        return
    names = [p["part_name"] for p in parts]
    used = [100 * p["deviation_mm"] / p["tolerance_mm"] for p in parts]
    colors = ["#2e7d32" if p["status"] == "PASS" else "#c62828" for p in parts]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(names, used, color=colors)
    ax.axvline(100, color="black", linestyle="--", linewidth=1)
    ax.axvline(-100, color="black", linestyle="--", linewidth=1)
    ax.set_xlabel("Deviation as % of allowed tolerance (beyond dashed lines = FAIL)")
    ax.set_title("Part Dimension Check")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print(f"Saved chart to {path}")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "parts.csv"
    try:
        parts, problems = load_parts(path)
    except FileNotFoundError:
        print(f"Could not find '{path}'. Check the file name and try again.")
        sys.exit(1)
    parts = [check_part(p) for p in parts]
    print_summary(parts, problems)
    if parts:
        save_report(parts)
        save_chart(parts)


if __name__ == "__main__":
    main()