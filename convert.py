import csv
import json
import re


def slugify(text):
    text = text.lower().strip()
    text = text.replace("'", "").replace("'", "")
    import unicodedata
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text


def main():
    rows = []
    with open("data.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cleaned = {k.strip(): v.strip() for k, v in row.items()}
            rows.append(cleaned)

    print(f"Read {len(rows)} rows from data.csv")

    teams = {}
    for row in rows:
        team_name = row["Team"]
        team_id = slugify(team_name)
        if team_id not in teams:
            teams[team_id] = {
                "id": team_id,
                "name": team_name,
            }

    print(f"Found {len(teams)} unique teams")

    products = {}
    for row in rows:
        product_name = row["Product/Service"]
        product_id = slugify(product_name)
        team_id = slugify(row["Team"])

        if product_id not in products:
            products[product_id] = {
                "id": product_id,
                "name": product_name,
                "teams": [team_id],
            }
        else:
            if team_id not in products[product_id]["teams"]:
                products[product_id]["teams"].append(team_id)

    print(f"Found {len(products)} unique products")

    for product in products.values():
        if len(product["teams"]) > 1:
            print(f"  ⚠ '{product['name']}' spans multiple teams: {product['teams']}")

    people = []
    for row in rows:
        person = {
            "id": slugify(row["Name"]),
            "name": row["Name"],
            "email": row["Email"],
            "team": slugify(row["Team"]),
            "product": slugify(row["Product/Service"]),
        }
        people.append(person)

    print(f"Built {len(people)} people entries")

    with open("data/teams.json", "w", encoding="utf-8") as f:
        json.dump(list(teams.values()), f, indent=2, ensure_ascii=False)

    with open("data/products.json", "w", encoding="utf-8") as f:
        json.dump(list(products.values()), f, indent=2, ensure_ascii=False)

    with open("data/people.json", "w", encoding="utf-8") as f:
        json.dump(people, f, indent=2, ensure_ascii=False)

    print("\n✓ Wrote data/teams.json")
    print("✓ Wrote data/products.json")
    print("✓ Wrote data/people.json")
    print("\nDone! Ready for the catalog importer.")


if __name__ == "__main__":
    main()