from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from decouple import config
from supabase import create_client, Client
import random
from datetime import datetime
import pytz


app = FastAPI()

def get_allowed_origins():
    """
    Read comma-separated origins from FRONTEND_ALLOWED_ORIGINS.
    Example: http://localhost:3000,https://your-frontend.example.com
    """
    origins_raw = config("FRONTEND_ALLOWED_ORIGINS", default="")
    allowed = [origin.strip() for origin in origins_raw.split(",") if origin.strip()]
    if not allowed:
        raise RuntimeError("FRONTEND_ALLOWED_ORIGINS must be set")
    return allowed


allowed_origins = get_allowed_origins()

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ParticipantData(BaseModel):
    participant_id: str
    study_id: str
    session_id: str
    design_file_name: str

url = config("SUPABASE_URL")
key = config("SUPABASE_KEY")
supabase: Client = create_client(url, key)


@app.get("/")
def select_random_design():

    available_designs = supabase.table('experiment_design_batches').select("*").order('batch_number').eq('available', True).execute().data
    # available_designs = [design for design in all_designs if design['available']]

    # If there are no available designs at all
    if not available_designs:
        return {"message": "No designs available"}

    # Group designs by batch_number
    grouped_designs = {}
    for design in available_designs:
        batch_number = design['batch_number']
        if batch_number not in grouped_designs:
            grouped_designs[batch_number] = []
        grouped_designs[batch_number].append(design)

    # Find the lowest batch number with available designs
    min_batch = min(grouped_designs.keys())

    # Select a random design from the earliest available batch
    selected_row = random.choice(grouped_designs[min_batch])
    ParticipantData.design_file_name = selected_row['design_file_name']

    # # # Update the selected design as not available
    tz = pytz.timezone('Europe/Berlin')
    curr_time = datetime.now(tz)
    formatted_time = curr_time.strftime('%Y-%m-%d %H:%M:%S')

    update_availability_response = supabase.table('experiment_design_batches').update({'available': False, 'changed_availability': 'reserved'}).eq('design_file_name', ParticipantData.design_file_name).execute()

    if not selected_row:
        return {"message": f"Failed to update design"}
    else:
        return selected_row


@app.post("/")
def submit_participant_data(data: ParticipantData):

    try:
        # Check if the design file exists and is available
        design_row = supabase.table('experiment_design_batches').select("*").eq('design_file_name', data.design_file_name).execute().data
        if not design_row:
            return {"message": "Design file does not exist or is not available."}
        
        # Update the participant ID in the selected design row if it exists
        if data.participant_id:
            tz = pytz.timezone('Europe/Berlin')
            curr_time = datetime.now(tz)
            formatted_time = curr_time.strftime('%Y-%m-%d %H:%M:%S')

            updated_row = supabase.table('experiment_design_batches').update({'participant_id': data.participant_id,
                                                                              'study_id': data.study_id,
                                                                              'session_id': data.session_id,
                                                                              'available': False,
                                                                              'changed_availability': formatted_time}).eq('design_file_name', data.design_file_name).execute()

            return {"message": "Participant data received and updated successfully", "updated_entries": updated_row}
        else:
            return {"message": "No participant ID provided. Table will not be updated"}

    except Exception as e:
        print("Error:", e)
        return {"message": f"An error occurred while updating participant data: {e}"}
