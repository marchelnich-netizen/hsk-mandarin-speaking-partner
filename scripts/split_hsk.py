import json
import csv
import os

with open("complete.json", "r", encoding="utf-8") as f:
    data = json.load(f)

os.makedirs("data", exist_ok=True)

hsk_rows = {
    "1": [],
    "2": [],
    "3": [],
    "4": [],
    "5": [],
    "6": []
}

for item in data:

    hanzi = item.get("simplified", "")

    forms = item.get("forms", [])

    if not forms:
        continue

    pinyin = (
        forms[0]
        .get("transcriptions", {})
        .get("pinyin", "")
    )

    meanings = forms[0].get("meanings", [])

    meaning = "; ".join(meanings)

    levels = item.get("level", [])

    for level in levels:

        if level.startswith("new-"):

            hsk_level = level.replace("new-", "")

            if hsk_level in hsk_rows:

                hsk_rows[hsk_level].append([
                    hanzi,
                    pinyin,
                    meaning
                ])

                break

for level, rows in hsk_rows.items():

    filename = f"data/hsk{level}.csv"

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "hanzi",
            "pinyin",
            "meaning"
        ])

        writer.writerows(rows)

    print(
        f"HSK {level}: {len(rows)} words exported"
    )

print("Done!")