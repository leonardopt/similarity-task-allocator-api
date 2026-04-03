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

    # Define how many times you want to call the endpoint
    num_requests = 10  # Adjust as needed

    for i in range(num_requests):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        
        # Ensure 'design_file_name' is in the response
        assert 'design_file_name' in data, "The response does not contain 'design_file_name'"
        
        # Append both call number and design file name to the list
        design_files.append({'call_number': i + 1, 'design_file_name': data['design_file_name']})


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
