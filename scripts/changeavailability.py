from decouple import config
from supabase import create_client, Client
from datetime import datetime
from typing import Optional

supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    global supabase_client
    if supabase_client is None:
        url = config("SUPABASE_URL", default=None)
        key = config("SUPABASE_KEY", default=None)
        if not url or not key:
            raise RuntimeError("Missing SUPABASE_URL or SUPABASE_KEY")
        supabase_client = create_client(url, key)
    return supabase_client

def make_design_available(design_id: str):
    """
    Make a specific design available by ID.
    """
    try:
        supabase = get_supabase_client()
        curr_time = datetime.now().isoformat()
        updated_row = supabase.table('experiment_design_batches').update({
            'available': True,
            'changed_availability': curr_time
        }).eq('id', design_id).execute().data
        if not updated_row:
            print(f"No row updated for design ID {design_id}")
            return
        print(f"Design {design_id} is now available again")
    except Exception as e:
        print(f"An error occurred while updating design file with id {design_id}: {e}")


if __name__ == "__main__":
    design_id = input("Enter a design ID to make available: ")
    if design_id:
        make_design_available(design_id)
    else:
        print('User aborted operation')
