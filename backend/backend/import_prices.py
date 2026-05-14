import csv
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")
django.setup()

from accounts.models import CommodityPrice

def import_csv(file_path, year):

    with open(file_path, newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        count =0

        rows = []

        for row in reader:
            commodity = row["cmdty"]
            district = row["district_name"]

            price_quintal = float(row["p_modal"])
            price_kg = price_quintal / 100

            
            CommodityPrice.objects.create(
                    commodity=commodity,
                    district=district,
                    price=price_kg,
                    year=year
                )
            count +=1
        print(f"Inserted {count} rows from {file_path}")
            

        for i in range(0, len(rows), 1000):
            CommodityPrice.objects.bulk_create(rows[i:i+1000])


folder = "."

import os

folder = "data_25"

for file in os.listdir(folder):
    if file.endswith(".csv"):
        path = os.path.join(folder, file)

        print("Importing:", file)

        import_csv(path, 2025)