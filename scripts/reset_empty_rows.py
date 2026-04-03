"""
Maintenance script: re-open designs that were reserved but never claimed.

Resets all rows in experiment_design_batches where participant_id is NULL
back to available=True. Use this to recover slots that were marked as
reserved by the GET endpoint but whose participant never submitted the POST.
A CSV backup is saved before any changes are made.
"""
from decouple import config
from supabase import create_client, Client
from datetime import datetime
import csv

url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)


def reset_table_no_participant_id(table_name: str) -> None:
    """Mark as available all rows whose participant_id is NULL.

    Args:
        table_name: Supabase table to update.
    """
    try:
        curr_time = datetime.now().isoformat()
        supabase.table(table_name).update({
            "created_at": curr_time,
            "available": True,
            "participant_id": None,
            "study_id": None,
            "session_id": None,
            "changed_availability": curr_time,
        }).is_("participant_id", "null").execute()
        print("Designs reset successfully.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


def download_table_data(table_name: str) -> None:
    """Fetch all rows from table_name and save them to a timestamped CSV backup.

    Args:
        table_name: Supabase table to back up.
    """
    try:
        data = supabase.table(table_name).select("*").execute().data
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"{table_name}_backup_{timestamp}.csv"

        with open(filename, "w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        print(f"Data successfully downloaded and saved as {filename}")
    except Exception as e:
        print(f"An error occurred while downloading the table data: {e}")


if __name__ == "__main__":
    confirm = input("Reset designs with no participant ID? (yes/no): ")
    if confirm.lower() == "yes":
        table_name = "experiment_design_batches"
        download_table_data(table_name)
        reset_table_no_participant_id(table_name)
    else:
        print("Operation canceled.")
