"""
Integration test: fixed-count GET / sampling.

Calls GET / a fixed number of times and asserts each response contains a
valid design_file_name. Logs results to a timestamped CSV for inspection.

NOTE: This test hits the live Supabase table. Run against a test/staging
database, or reset the table afterwards using scripts/resettable.py.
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
    """Call GET / num_requests times and verify each response is valid."""
    design_files = []
    num_requests = 10

    for i in range(num_requests):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "design_file_name" in data, "Response missing 'design_file_name'"
        design_files.append({"call_number": i + 1, "design_file_name": data["design_file_name"]})

    with open(f"design_files_log_{formatted_time}.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["call_number", "design_file_name"])
        writer.writeheader()
        writer.writerows(design_files)

    unique = set(row["design_file_name"] for row in design_files)
    print(f"Unique design files selected: {len(unique)}")
