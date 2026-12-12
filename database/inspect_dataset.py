
import csv
from collections import Counter

file_path = "egypt_real_estate_listings.csv"

total = 0
valid_price = 0
valid_size = 0
valid_location = 0
valid_type = 0

complete_records = 0
price_examples = Counter()
size_examples = Counter()

with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        total += 1

        price = (row.get("price") or "").strip()
        size = (row.get("size") or "").strip()
        location = (row.get("location") or "").strip()
        property_type = (row.get("type") or "").strip()

        if price:
            valid_price += 1
            price_examples[price] += 1

        if size:
            valid_size += 1
            size_examples[size] += 1

        if location:
            valid_location += 1

        if property_type:
            valid_type += 1

        if price and size and location and property_type:
            complete_records += 1

print("========== DATA QUALITY ==========")
print("Total:", total)
print("Valid price:", valid_price)
print("Valid size:", valid_size)
print("Valid location:", valid_location)
print("Valid type:", valid_type)
print("Complete records:", complete_records)

print("\n========== PRICE EXAMPLES ==========")
for value, count in price_examples.most_common(10):
    print(value, ":", count)

print("\n========== SIZE EXAMPLES ==========")
for value, count in size_examples.most_common(10):
    print(value, ":", count)
