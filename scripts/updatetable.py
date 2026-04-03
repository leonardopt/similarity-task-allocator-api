from decouple import config
from supabase import create_client, Client
from datetime import datetime
from fastapi import HTTPException
import csv

# Initialize Supabase client
url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)

def update_table_from_csv(file_path):
    """
    Update the experiment_designs table with data from a specified CSV file.
    """
    try:
        # Open the CSV file and read data
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            data = [row for row in reader]
        
        # Check if data is not empty
        if not data:
            print("No data found in the CSV file.")
            return

        # Update or insert data into the table
        response = supabase.table('experiment_designs').upsert(data).execute()
        
        print(f"Data successfully updated. Rows affected: {len(data)}")

    except Exception as e:
        print(f"An error occurred while updating the table from the CSV file: {e}")

# Run the functions if needed
if __name__ == "__main__":
    file_path = input("Enter file path: ")
    update_table_from_csv(file_path)
