# similarity-task-allocator-api

Backend API for running a naturalistic image-similarity study where each participant must receive a valid, non-conflicting design assignment.

## What The App Does

The API manages the assignment lifecycle for experiment designs stored in Supabase.

1. Assignment step (`GET /`)
- Finds designs marked as available in `experiment_design_batches`.
- Prioritizes the earliest batch (`lowest batch_number`) and randomly picks one design from that batch.
- Immediately reserves that design (`available = false`) so concurrent participants are less likely to receive the same assignment.

2. Submission step (`POST /`)
- Accepts participant identifiers (`participant_id`, `study_id`, `session_id`) plus the assigned `design_file_name`.
- Updates the matching database row with participant metadata and a timestamped availability/status change.

3. Access control
- Uses CORS allowlisting via `FRONTEND_ALLOWED_ORIGINS` so only approved frontend origins can call the API from browsers.

This repository is organized with a clear app-first structure to separate runtime API code, tests, and operational scripts.

## Folder Structure

```text
.
|-- apps/
|   `-- api/
|       |-- src/
|       |   |-- __init__.py
|       |   `-- main.py
|       `-- tests/
|           |-- __init__.py
|           |-- test_database_interaction.py
|           |-- test_main.py
|           |-- test_main_select.py
|           `-- test_submit_data.py
|-- scripts/
|   |-- changeavailability.py
|   |-- reset_empty_rows.py
|   |-- resettable.py
|   `-- updatetable.py
|-- downloaded_tables/
|-- main.py
|-- requirements.txt
`-- vercel.json
```

## Notes

- `apps/api/src/main.py` is the primary FastAPI entrypoint.
- `main.py` at the repository root is a compatibility shim that re-exports `app`.
- `scripts/` contains administrative data-maintenance utilities.
- Deployment uses `vercel.json` and points to `apps/api/src/main.py`.

## Development Config

- `pytest.ini` configures test discovery under `apps/api/tests`.
- `.editorconfig` defines consistent whitespace/newline formatting across editors.
- Root `requirements.txt` remains the source of truth for dependencies.
- `apps/api/requirements.txt` references the root requirements for app-scoped workflows.
