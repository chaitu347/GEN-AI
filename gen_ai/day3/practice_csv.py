import csv

rows = [
    {"name": "Ravi", "total": 90000},
    {"name": "Priya", "total": 60000},
]

with open("practice.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "total"])
    writer.writeheader()
    writer.writerows(rows)