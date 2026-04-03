"""
Maintenance script: bulk-upsert experiment designs from a CSV file.

Use this to populate or update the experiment_designs table from a local
CSV export. Each row in the CSV is upserted (inserted or updated) by
primary key.
"""
from decouple import config
from supabase import create_client, Client
import csv

url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)


def update_table_from_csv(file_path: str) -> None:
    """Upsert all rows from a CSV file into the experiment_designs table.

    Args:
        file_path: Path to the CSV file. Must have a header row matching
            the table column names.
    """
    try:
        with open(file_path, mode="r", encoding="utf-8") as file:
            data = list(csv.DictReader(file))

        if not data:
            print("No data found in the CSV file.")
            return

        supabase.table("experiment_designs").upsert(data).execute()
        print(f"Data successfully updated. Rows affected: {len(data)}")
    except Exception as e:
        print(f"An error occurred while updating the table: {e}")


if __name__ == "__main__":
    file_path = input("Enter CSV file path: ")
    update_table_from_csv(file_path)
