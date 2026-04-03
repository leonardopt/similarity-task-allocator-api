"""
Integration test: exhaust all available designs via repeated GET requests.

Calls GET / in a loop until the endpoint returns "No designs available",
asserting each response is valid. Logs all selected design filenames to a
timestamped CSV for manual inspection of assignment balance.

NOTE: This test hits the live Supabase table and will consume real design
slots. Run against a test/staging database, or reset the table afterwards
using scripts/resettable.py.
"""
import csv
from datetime import datetime

import pytz
import pytest
from fastapi.testclient import TestClient

from apps.api.src.main import app

client = TestClient(app)

tz = pytz.timezone("Europe/Berlin")
formatted_time = datetime.now(tz).strftime("%Y-%m-%d_%H-%M-%S")


@pytest.mark.asyncio
async def test_select_random_design():
    """Exhaust all designs via GET / and log selected filenames to CSV."""
    design_files = []
    call_number = 0

    while True:
        call_number += 1
        response = client.get("/")
        assert response.status_code == 200, f"Request failed: {response.json()}"
        data = response.json()

        if "message" in data and data["message"].startswith("No designs available"):
            break

        assert "design_file_name" in data, "Response missing 'design_file_name'"
        design_files.append({"call_number": call_number, "design_file_name": data["design_file_name"]})

    with open(f"design_files_log_{formatted_time}.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["call_number", "design_file_name"])
        writer.writeheader()
        writer.writerows(design_files)

    unique = set(row["design_file_name"] for row in design_files)
    print(f"Unique design files selected: {len(unique)}")
