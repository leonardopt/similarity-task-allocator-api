from fastapi.testclient import TestClient
from apps.api.src.main import app
import pytest
import csv
from datetime import datetime
import pytz

client = TestClient(app)

tz = pytz.timezone('Europe/Berlin')
curr_time = datetime.now(tz)
formatted_time = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')

@pytest.mark.asyncio
async def test_select_random_design():
    
    design_files = []
    call_number = 0  # Initialize call number

    while True:
        call_number += 1  # Increment call number for each request
        response = client.get("/")
        assert response.status_code == 200, f"Request failed: {response.json()}"
        data = response.json()

        # Check if there are no more designs available
        if 'message' in data and data['message'].startswith("No designs available"):
            print("No more designs available.")
            break  # Exit loop if no designs are available

        assert 'design_file_name' in data, "The response does not contain 'design_file_name'"

        # Add the selected design file to the list
        design_files.append({'call_number': call_number, 'design_file_name': data['design_file_name']})


    # Convert list of results to CSV
    with open(f'design_files_log_{formatted_time}.csv', 'w', newline='') as file:
        fieldnames = ['call_number', 'design_file_name']
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        for row in design_files:
            writer.writerow(row)
    
    # Output the number of unique design files for reference
    unique_design_files = set(row['design_file_name'] for row in design_files)
    print(f"Unique design files selected: {len(unique_design_files)}")
