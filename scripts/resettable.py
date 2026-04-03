"""
Maintenance script: reset the experiment_design_batches table.

Three operations, selected interactively at runtime:

    yes        — reset ALL rows (marks every design as available again,
                 clears participant/study/session IDs).
    only_test  — reset only rows whose participant_id, study_id, or
                 session_id contains the string 'TEST' (safe for
                 cleaning up test runs without touching real data).
    no         — abort without changes.

A CSV backup of the current table state is saved before any reset.
"""
from decouple import config
from supabase import create_client, Client
from datetime import datetime
import csv

url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)


def reset_table(table_name: str) -> None:
    """Mark every row in table_name as available and clear all participant data.

    Args:
        table_name: Supabase table to reset.
    """
    try:
        curr_time = datetime.now().isoformat()
        supabase.table(table_name).update({
            "created_at": curr_time,
            "available": True,
            "participant_id": None,
            "study_id": None,
            "session_id": None,
            "changed_availability": None,
        }).neq("id", 0).execute()
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


def reset_table_only_test(table_name: str) -> None:
    """Reset only rows whose participant_id, study_id, or session_id contains 'TEST'.

    Safe to run against a live table: only test entries are affected.

    Args:
        table_name: Supabase table to partially reset.
    """
    try:
        curr_time = datetime.now().isoformat()
        filter_condition = (
            "participant_id.ilike.%TEST%,"
            "study_id.ilike.%TEST%,"
            "session_id.ilike.%TEST%"
        )
        supabase.table(table_name).update({
            "created_at": curr_time,
            "available": True,
            "participant_id": None,
            "study_id": None,
            "session_id": None,
            "changed_availability": None,
        }).or_(filter_condition).execute()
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
        filename = f"experiment_designs_backup_{timestamp}.csv"

        with open(filename, "w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        print(f"Data successfully downloaded and saved as {filename}")
    except Exception as e:
        print(f"An error occurred while downloading the table data: {e}")


if __name__ == "__main__":
    confirm = input("Reset designs? (yes / only_test / no): ")
    table_name = "experiment_design_batches"

    if confirm.lower() == "yes":
        download_table_data(table_name)
        reset_table(table_name)
    elif confirm.lower() == "only_test":
        download_table_data(table_name)
        reset_table_only_test(table_name)
    else:
        print("Operation aborted.")
