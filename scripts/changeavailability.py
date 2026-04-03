"""
Maintenance script: manually re-open a single design slot.

Use this when a specific design was incorrectly marked as unavailable
and needs to be made available again without touching other rows.
"""
from decouple import config
from supabase import create_client, Client
from datetime import datetime
from typing import Optional

supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    """Return the shared Supabase client, creating it on first call.

    Lazily initialises the client so the module can be imported safely
    in environments where SUPABASE_URL/KEY are not yet set.

    Returns:
        Authenticated Supabase Client instance.

    Raises:
        RuntimeError: If SUPABASE_URL or SUPABASE_KEY are missing.
    """
    global supabase_client
    if supabase_client is None:
        url = config("SUPABASE_URL", default=None)
        key = config("SUPABASE_KEY", default=None)
        if not url or not key:
            raise RuntimeError("Missing SUPABASE_URL or SUPABASE_KEY")
        supabase_client = create_client(url, key)
    return supabase_client


def make_design_available(design_id: str) -> None:
    """Set available=True for a single row identified by its primary key.

    Args:
        design_id: Primary key (id) of the row to update.
    """
    try:
        supabase = get_supabase_client()
        curr_time = datetime.now().isoformat()
        updated_row = (
            supabase.table("experiment_design_batches")
            .update({"available": True, "changed_availability": curr_time})
            .eq("id", design_id)
            .execute()
            .data
        )
        if not updated_row:
            print(f"No row updated for design ID {design_id}")
            return
        print(f"Design {design_id} is now available again")
    except Exception as e:
        print(f"An error occurred while updating design ID {design_id}: {e}")


if __name__ == "__main__":
    design_id = input("Enter the design ID to make available: ")
    if design_id:
        make_design_available(design_id)
    else:
        print("Operation aborted.")
