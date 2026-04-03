from decouple import config
from supabase import create_client, Client
from datetime import datetime
import csv

# Initialize Supabase client
url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)

def reset_table_no_participant_id(table_name):
    """
    Reset designs where there is no participant_id to be available again.
    """
    try:
        curr_time = datetime.now().isoformat()
        # Correctly use the is_ method to filter for rows where participant_id is None
        response = supabase.table(table_name).update({
            'created_at': curr_time,
            'available': True,
            'participant_id': None,  # Explicitly set to None
            'study_id': None,
            'session_id': None,
            'changed_availability': curr_time
        }).is_('participant_id', 'null').execute()


        print("Designs reset successfully.")

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
def download_table_data(table_name):
    """
    Download the current state of the specified table and save it with a timestamp.
    """
    try:
        data = supabase.table(table_name).select("*").execute().data
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"{table_name}_backup_{timestamp}.csv"

        with open(filename, 'w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        print(f"Data successfully downloaded and saved as {filename}")

    except Exception as e:
        print(f"An error occurred while downloading the table data: {e}")

if __name__ == "__main__":
    confirm = input("Do you want to reset designs with no participant ID? (yes/no): ")
    if confirm.lower() == 'yes':
        table_name = 'experiment_design_batches'
        download_table_data(table_name)
        reset_table_no_participant_id(table_name)
    else:
        print('Operation canceled.')
