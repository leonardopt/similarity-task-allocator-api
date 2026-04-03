"""
Similarity task allocator API.

Two endpoints:

    GET  /  — selects and reserves a random available experiment design from
              the earliest batch in the Supabase table.
    POST /  — records participant metadata against a previously reserved design.

Allowed frontend origins are read from FRONTEND_ALLOWED_ORIGINS (.env),
as a comma-separated list of URLs.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from decouple import config
from supabase import create_client, Client
import random
from datetime import datetime
import pytz


app = FastAPI()


def get_allowed_origins() -> list[str]:
    """Read and validate CORS origins from the FRONTEND_ALLOWED_ORIGINS env variable.

    Returns:
        List of allowed origin URL strings.

    Raises:
        RuntimeError: If the variable is unset or empty.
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
    """Reserve and return a random available design from the earliest batch.

    Queries the experiment_design_batches table for all available designs,
    groups them by batch_number, and picks one at random from the lowest
    (earliest) batch. Marks the selected row as unavailable immediately to
    prevent double-assignment.

    Returns:
        The full row dict of the selected design, or a message dict if no
        designs remain.
    """
    available_designs = (
        supabase.table("experiment_design_batches")
        .select("*")
        .order("batch_number")
        .eq("available", True)
        .execute()
        .data
    )

    if not available_designs:
        return {"message": "No designs available"}

    # Group by batch and pick from the earliest batch to ensure balanced assignment
    grouped_designs = {}
    for design in available_designs:
        batch_number = design["batch_number"]
        if batch_number not in grouped_designs:
            grouped_designs[batch_number] = []
        grouped_designs[batch_number].append(design)

    min_batch = min(grouped_designs.keys())
    selected_row = random.choice(grouped_designs[min_batch])

    # Reserve the selected design before returning it
    tz = pytz.timezone("Europe/Berlin")
    curr_time = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    supabase.table("experiment_design_batches").update(
        {"available": False, "changed_availability": curr_time}
    ).eq("design_file_name", selected_row["design_file_name"]).execute()

    return selected_row


@app.post("/")
def submit_participant_data(data: ParticipantData):
    """Record participant metadata against a previously reserved design.

    Looks up the design by design_file_name and updates it with the
    participant, study, and session IDs. If no participant_id is provided
    the table is left unchanged.

    Args:
        data: ParticipantData payload from the request body.

    Returns:
        Message dict confirming success or describing the failure.
    """
    try:
        design_row = (
            supabase.table("experiment_design_batches")
            .select("*")
            .eq("design_file_name", data.design_file_name)
            .execute()
            .data
        )
        if not design_row:
            return {"message": "Design file does not exist or is not available."}

        if not data.participant_id:
            return {"message": "No participant ID provided. Table will not be updated"}

        tz = pytz.timezone("Europe/Berlin")
        curr_time = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

        updated_row = (
            supabase.table("experiment_design_batches")
            .update(
                {
                    "participant_id": data.participant_id,
                    "study_id": data.study_id,
                    "session_id": data.session_id,
                    "available": False,
                    "changed_availability": curr_time,
                }
            )
            .eq("design_file_name", data.design_file_name)
            .execute()
        )

        return {
            "message": "Participant data received and updated successfully",
            "updated_entries": updated_row,
        }

    except Exception as e:
        print("Error:", e)
        return {"message": "An error occurred while updating participant data."}
