# na_members/pipelines.py
import csv
from pathlib import Path

class MultiCSVExportPipeline:
    """
    Writes rows to separate CSV files based on item['list_type'].
    Columns: Constituency, Name, Party, Address (Permanent/Local), Phone
    """
    def __init__(self):
        self.files = {}
        self.writers = {}
        self.headers = [
            "Constituency",
            "Name",
            "Party",
            "Address (Permanent/Local)",
            "Phone",
        ]

    def open_spider(self, spider):
        Path(".").mkdir(parents=True, exist_ok=True)

    def close_spider(self, spider):
        for f in self.files.values():
            try:
                f.close()
            except Exception:
                pass

    def process_item(self, item, spider):
        list_type = item.get("list_type", "all_members")
        filename = f"{list_type}.csv"

        if filename not in self.files:
            fh = open(filename, "w", encoding="utf-8-sig", newline="")
            self.files[filename] = fh
            writer = csv.DictWriter(fh, fieldnames=self.headers)
            self.writers[filename] = writer
            writer.writeheader()

        row = {
            "Constituency": item.get("Constituency", ""),
            "Name": item.get("Name", ""),
            "Party": item.get("Party", ""),
            "Address (Permanent/Local)": item.get("Address (Permanent/Local)", ""),
            "Phone": item.get("Phone", ""),
        }
        self.writers[filename].writerow(row)
        return item
