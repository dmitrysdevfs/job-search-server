"""
Script to import administrative-territorial units codifier from CSV to MongoDB Atlas.
Usage: python scripts/import_kodifikator.py
"""

import csv
import os
import sys
import time
from pathlib import Path

try:
    from pymongo import MongoClient
    from pymongo.errors import DuplicateKeyError
    from bson import ObjectId
except ImportError:
    print(
        "Error: pymongo is not installed. Please install it using: pip install pymongo",
    )
    sys.exit(1)

# Try to load .env file if python-dotenv is installed
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# MongoDB connection parameters (should be set as environment variables)
MONGODB_USER = os.getenv("MONGODB_USER")
MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD")
MONGODB_URL = os.getenv("MONGODB_URL")
MONGODB_DB = os.getenv("MONGODB_DB")

if not all([MONGODB_USER, MONGODB_PASSWORD, MONGODB_URL, MONGODB_DB]):
    print("Error: Please set MONGODB_USER, MONGODB_PASSWORD, MONGODB_URL, MONGODB_DB")
    sys.exit(1)

# CSV file path
SCRIPT_DIR = Path(__file__).parent.parent
CSV_FILE = SCRIPT_DIR / "temp" / "kodifikator.csv"

if not CSV_FILE.exists():
    print(f"Error: CSV file not found at {CSV_FILE}")
    sys.exit(1)


def connect_mongodb():
    """Connect to MongoDB Atlas."""
    connection_string = (
        f"mongodb+srv://{MONGODB_USER}:{MONGODB_PASSWORD}@"
        f"{MONGODB_URL}/{MONGODB_DB}?retryWrites=true&w=majority"
    )
    client = MongoClient(connection_string)
    return client[MONGODB_DB]


def get_or_create_region(db, code, name, category):
    """Get or create a region. Returns (region_id, was_created)."""
    region = db.regions.find_one({"code": code})
    if not region:
        result = db.regions.insert_one(
            {"code": code, "name": name, "category": category},
        )
        return (result.inserted_id, True)
    return (region["_id"], False)


def get_or_create_district(db, code, name, region_id):
    """Get or create a district. Returns (district_id, was_created)."""
    district = db.districts.find_one({"code": code})
    if not district:
        result = db.districts.insert_one(
            {"code": code, "name": name, "region": region_id},
        )
        return (result.inserted_id, True)
    return (district["_id"], False)


def get_or_create_community(db, code, name, region_id, district_id):
    """Get or create a community. Returns (community_id, was_created)."""
    community = db.communities.find_one({"code": code})
    if not community:
        result = db.communities.insert_one(
            {
                "code": code,
                "name": name,
                "region": region_id,
                "district": district_id,
            },
        )
        return (result.inserted_id, True)
    return (community["_id"], False)


def get_or_create_settlement(
    db,
    code,
    name,
    category,
    region_id,
    district_id,
    community_id,
):
    """Get or create a settlement. Returns (settlement_id, was_created)."""
    settlement = db.settlements.find_one({"code": code})
    if not settlement:
        result = db.settlements.insert_one(
            {
                "code": code,
                "name": name,
                "category": category,
                "region": region_id,
                "district": district_id,
                "community": community_id,
                "hasCityDistricts": False,
            },
        )
        return (result.inserted_id, True)
    return (settlement["_id"], False)


def get_or_create_city_district(
    db,
    code,
    name,
    settlement_id,
    community_id,
    district_id,
    region_id,
):
    """Get or create a city district. Returns (city_district_id, was_created)."""
    city_district = db.citydistricts.find_one({"code": code})
    if not city_district:
        result = db.citydistricts.insert_one(
            {
                "code": code,
                "name": name,
                "settlement": settlement_id,
                "community": community_id,
                "district": district_id,
                "region": region_id,
            },
        )
        return (result.inserted_id, True)
    return (city_district["_id"], False)


def update_settlement_has_city_districts(db, settlement_id):
    """Mark settlement as having city districts."""
    if isinstance(settlement_id, str):
        settlement_id = ObjectId(settlement_id)
    db.settlements.update_one(
        {"_id": settlement_id},
        {"$set": {"hasCityDistricts": True}},
    )


def import_kodifikator():
    """Import kodifikator data from CSV to MongoDB."""
    start_time = time.time()
    db = connect_mongodb()

    print(f"Reading CSV file: {CSV_FILE}")
    print("Starting import...\n")

    region_cache = {}
    district_cache = {}
    community_cache = {}
    settlement_cache = {}

    imported_count = {
        "regions": 0,
        "districts": 0,
        "communities": 0,
        "settlements": 0,
        "city_districts": 0,
        "skipped": 0,
    }
    skip_reasons = {
        "empty_fields": 0,
        "missing_parent": 0,
        "exceptions": 0,
    }

    with open(CSV_FILE, "r", encoding="utf-8-sig") as file:
        csv_reader = csv.reader(file, delimiter=";")

        # Auto-detect header row and skip it
        first_row = next(csv_reader, None)
        if first_row and len(first_row) >= 6:
            # Check if first row is header (contains Ukrainian column names)
            first_row_text = " ".join(first_row[:6]).lower()
            if any(
                keyword in first_row_text
                for keyword in [
                    "перший рівень",
                    "категорія об'єкта",
                    "назва об'єкта",
                ]
            ):
                # This is header row, skip it
                start_row = 2
            else:
                # First row is data, rewind to process it
                file.seek(0)
                csv_reader = csv.reader(file, delimiter=";")
                # Skip BOM if present
                next(csv_reader, None)
                start_row = 1
        else:
            start_row = 1

        for row_num, row in enumerate(csv_reader, start_row):

            if len(row) < 7:
                skip_reasons["empty_fields"] += 1
                continue

            (
                first_level,
                second_level,
                third_level,
                fourth_level,
                additional_level,
                category,
                name,
            ) = row[:7]

            if not first_level or not category or not name:
                skip_reasons["empty_fields"] += 1
                continue

            name = name.strip()

            try:
                if category == "O" or category == "K":
                    region_id, was_created = get_or_create_region(
                        db, first_level, name, category
                    )
                    region_cache[first_level] = region_id
                    if was_created:
                        imported_count["regions"] += 1

                elif category == "P":
                    if not second_level:
                        continue
                    region_id = region_cache.get(first_level)
                    if not region_id:
                        region_doc = db.regions.find_one({"code": first_level})
                        if region_doc:
                            region_id = region_doc["_id"]
                            region_cache[first_level] = region_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    district_id, was_created = get_or_create_district(
                        db,
                        second_level,
                        name,
                        region_id,
                    )
                    district_cache[second_level] = district_id
                    if was_created:
                        imported_count["districts"] += 1

                elif category == "H":
                    if not second_level or not third_level:
                        continue

                    region_id = region_cache.get(first_level)
                    if not region_id:
                        region_doc = db.regions.find_one({"code": first_level})
                        if region_doc:
                            region_id = region_doc["_id"]
                            region_cache[first_level] = region_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    district_id = district_cache.get(second_level)
                    if not district_id:
                        district_doc = db.districts.find_one({"code": second_level})
                        if district_doc:
                            district_id = district_doc["_id"]
                            district_cache[second_level] = district_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    community_id, was_created = get_or_create_community(
                        db,
                        third_level,
                        name,
                        region_id,
                        district_id,
                    )
                    community_cache[third_level] = community_id
                    if was_created:
                        imported_count["communities"] += 1

                elif category in ["M", "X", "C"]:
                    if not second_level or not third_level or not fourth_level:
                        continue

                    region_id = region_cache.get(first_level)
                    district_id = district_cache.get(second_level)
                    community_id = community_cache.get(third_level)

                    if not region_id:
                        region_doc = db.regions.find_one({"code": first_level})
                        if region_doc:
                            region_id = region_doc["_id"]
                            region_cache[first_level] = region_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    if not district_id:
                        district_doc = db.districts.find_one({"code": second_level})
                        if district_doc:
                            district_id = district_doc["_id"]
                            district_cache[second_level] = district_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    if not community_id:
                        community_doc = db.communities.find_one({"code": third_level})
                        if community_doc:
                            community_id = community_doc["_id"]
                            community_cache[third_level] = community_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    settlement_id, was_created = get_or_create_settlement(
                        db,
                        fourth_level,
                        name,
                        category,
                        region_id,
                        district_id,
                        community_id,
                    )
                    settlement_cache[fourth_level] = settlement_id
                    if was_created:
                        imported_count["settlements"] += 1

                elif category == "B":
                    if (
                        not second_level
                        or not third_level
                        or not fourth_level
                        or not additional_level
                    ):
                        continue

                    region_id = region_cache.get(first_level)
                    district_id = district_cache.get(second_level)
                    community_id = community_cache.get(third_level)
                    settlement_id = settlement_cache.get(fourth_level)

                    if not region_id:
                        region_doc = db.regions.find_one({"code": first_level})
                        if region_doc:
                            region_id = region_doc["_id"]
                            region_cache[first_level] = region_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    if not district_id:
                        district_doc = db.districts.find_one({"code": second_level})
                        if district_doc:
                            district_id = district_doc["_id"]
                            district_cache[second_level] = district_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    if not community_id:
                        community_doc = db.communities.find_one({"code": third_level})
                        if community_doc:
                            community_id = community_doc["_id"]
                            community_cache[third_level] = community_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    if not settlement_id:
                        settlement_doc = db.settlements.find_one(
                            {"code": fourth_level},
                        )
                        if settlement_doc:
                            settlement_id = settlement_doc["_id"]
                            settlement_cache[fourth_level] = settlement_id
                        else:
                            imported_count["skipped"] += 1
                            skip_reasons["missing_parent"] += 1
                            continue

                    city_district_id, was_created = get_or_create_city_district(
                        db,
                        additional_level,
                        name,
                        settlement_id,
                        community_id,
                        district_id,
                        region_id,
                    )
                    if was_created:
                        imported_count["city_districts"] += 1
                    if city_district_id:
                        update_settlement_has_city_districts(db, settlement_id)

                if row_num % 1000 == 0:
                    elapsed = time.time() - start_time
                    rate = row_num / elapsed if elapsed > 0 else 0
                    remaining = (31755 - row_num) / rate if rate > 0 else 0
                    print(
                        f"Processed {row_num} rows... "
                        f"({elapsed:.1f}s, ~{remaining:.1f}s remaining)",
                    )

            except Exception as e:
                if skip_reasons["exceptions"] < 10:
                    print(f"Error processing row {row_num}: {e}")
                    print(f"Row data: {row}")
                imported_count["skipped"] += 1
                skip_reasons["exceptions"] += 1
                continue

    elapsed_time = time.time() - start_time

    print("\n" + "=" * 50)
    print("Import completed!")
    print("=" * 50)
    print(f"Regions imported: {imported_count['regions']}")
    print(f"Districts imported: {imported_count['districts']}")
    print(f"Communities imported: {imported_count['communities']}")
    print(f"Settlements imported: {imported_count['settlements']}")
    print(f"City districts imported: {imported_count['city_districts']}")
    print(f"\nRows skipped: {imported_count['skipped']}")
    print(f"  - Empty fields: {skip_reasons['empty_fields']}")
    print(f"  - Missing parent: {skip_reasons['missing_parent']}")
    print(f"  - Exceptions: {skip_reasons['exceptions']}")
    print(f"\nTotal time: {elapsed_time:.2f} seconds")
    print("=" * 50)


if __name__ == "__main__":
    import_kodifikator()
