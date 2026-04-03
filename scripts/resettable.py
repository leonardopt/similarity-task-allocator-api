from decouple import config
from supabase import create_client, Client
from datetime import datetime
from fastapi import HTTPException
import csv

# Initialize Supabase client
url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)

def reset_table(table_name):
    """
    Reset all designs to be available and reset participant_id.
    """
    try:
        curr_time = datetime.now().isoformat()
        # Assuming 'id' is your primary key and it's an integer that's always greater than 0
        response = supabase.table(table_name).update({
            'created_at': curr_time,
            'available': True,
            'participant_id': None,  
            'study_id': None,  
            'session_id': None,  
            'changed_availability': None
        }).neq('id', 0).execute()  # neq('id', 0) serves as a WHERE clause that matches all rows
            
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

        
def reset_table_only_test(table_name):
    """
    Reset all designs to be available and reset participant_id, study_id, and session_id
    where they contain 'TEST' in their value.
    """
    try:
        curr_time = datetime.now().isoformat()
        # Construct a single filter string for the OR condition
        filter_condition = (
            "participant_id.ilike.%TEST%,"  
            "study_id.ilike.%TEST%,"        
            "session_id.ilike.%TEST%"       
        )
        
        # Perform the update with the constructed filter condition
        response = supabase.table(table_name).update({
            'created_at': curr_time,
            'available': True,
            'participant_id': None,  
            'study_id': None,       
            'session_id': None,      
            'changed_availability': None
        }).or_(filter_condition).execute()
            
    except Exception as e:
        print(f"An unexpected error occurred: {e}")



def download_table_data(table_name):
    """
    Download the current state of the experiment_designs table and save it with a timestamp.
    """
    try:
        # Fetch all data from the table
        data = supabase.table(table_name).select("*").execute().data
        print(f'\n\n\n\n {data}')
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"experiment_designs_backup_{timestamp}.csv"

        # write data to CSV
        with open(filename, 'w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        print(f"Data successfully downloaded and saved as {filename}")

    except Exception as e:
        print(f"An error occurred while downloading the table data: {e}")



if __name__ == "__main__":
    confirm = input("Do you want to reset all designs to be available? (yes/no/only_test): ")
    if confirm.lower() == 'yes':
        table_name = 'experiment_design_batches'
        download_table_data(table_name)
        reset_table(table_name)
    elif confirm.lower() == 'only_test':
        table_name = 'experiment_design_batches'
        download_table_data(table_name)
        reset_table_only_test(table_name)
    else:
        print('User aborted operation')

