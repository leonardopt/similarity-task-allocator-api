from fastapi.testclient import TestClient
from apps.api.src.main import app
import pytest
import csv
from datetime import datetime
import pytz
import random

## Swtich to 0 if you want to test missing participant id 
participant_id_provided = 0

client = TestClient(app)

tz = pytz.timezone('Europe/Berlin')
curr_time = datetime.now(tz)
formatted_time = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')

@pytest.mark.asyncio
async def test_submit_participant_data():
    participant_responses = []

    # Define how many times you want to call the endpoints
    num_requests = 40  # Adjust as needed

    # First, fetch available design names by calling the GET endpoint multiple times
    for i in range(num_requests):

        response = client.get("/")
        assert response.status_code == 200
        data = response.json()

        print(f'all selected design files: {data['design_file_name']}')

        # Check if any design files were returned
        if not data['design_file_name']:
            raise ValueError("No design files available for testing.")
        
        current_design_file_name = data['design_file_name']  # Select a random design file name
        print(f'Design file: {current_design_file_name}')
        if participant_id_provided:
            example_participant_id = f"test-participant-{i}-{formatted_time}"  # You can make this unique for each request
        else:
            example_participant_id = ''
        response = client.post("/", json={"participant_id": example_participant_id, "design_file_name": current_design_file_name})
        assert response.status_code == 200
        data = response.json()

        # Ensure the response is as expected
        assert "message" in data, "The response does not contain 'message'"

        # Append both call number, response message, and used data to the list
        participant_responses.append({
            'call_number': i + 1, 
            'participant_id': example_participant_id,
            'design_file_name': current_design_file_name,
            'response_message': data['message']
        })

        # time.sleep(1)

    # Convert list of results to CSV
    with open(f'participant_responses_log_{formatted_time}.csv', 'w', newline='') as file:
        fieldnames = ['call_number', 'participant_id', 'design_file_name', 'response_message']
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        for row in participant_responses:
            writer.writerow(row)

    # Output for reference
    print(f"Completed {num_requests} POST requests with random design files.")
