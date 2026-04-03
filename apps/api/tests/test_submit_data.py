"""
Integration test: GET / then POST / participant submission flow.

Simulates a full participant session: reserves a design via GET, then
submits participant metadata via POST. Runs num_requests times and logs
all responses to a timestamped CSV.

Configuration:
    participant_id_provided — set to 1 to submit a real participant ID,
    or 0 to test the missing-ID code path (POST returns without updating).

NOTE: This test hits the live Supabase table. Run against a test/staging
database, or reset the table afterwards using scripts/resettable.py.
"""
import csv
from datetime import datetime

import pytz
import pytest
from fastapi.testclient import TestClient

from apps.api.src.main import app

# Set to 0 to test the missing participant_id code path
participant_id_provided = 1

client = TestClient(app)

tz = pytz.timezone("Europe/Berlin")
formatted_time = datetime.now(tz).strftime("%Y-%m-%d_%H-%M-%S")


@pytest.mark.asyncio
async def test_submit_participant_data():
    """Reserve a design and submit participant data num_requests times."""
    participant_responses = []
    num_requests = 40

    for i in range(num_requests):
        # Reserve a design
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()

        if not data.get("design_file_name"):
            raise ValueError("No design files available for testing.")

        current_design_file_name = data["design_file_name"]
        example_participant_id = (
            f"test-participant-{i}-{formatted_time}" if participant_id_provided else ""
        )

        # Submit participant metadata
        response = client.post(
            "/",
            json={
                "participant_id": example_participant_id,
                "study_id": "TEST",
                "session_id": "TEST",
                "design_file_name": current_design_file_name,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "message" in data, "Response missing 'message'"

        participant_responses.append({
            "call_number": i + 1,
            "participant_id": example_participant_id,
            "design_file_name": current_design_file_name,
            "response_message": data["message"],
        })

    with open(f"participant_responses_log_{formatted_time}.csv", "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["call_number", "participant_id", "design_file_name", "response_message"],
        )
        writer.writeheader()
        writer.writerows(participant_responses)

    print(f"Completed {num_requests} POST requests.")
