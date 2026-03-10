# MicroTaskManagerV8

MicroTaskManagerV8 is a minimal hierarchical checklist application with a Python backend and a React frontend.

## Overview

The project implements a simple task management flow with up to 2 sublevels of hierarchy:

- Level 0: root task
- Level 1: subtask
- Level 2: sub-subtask

Anything deeper than level 2 is rejected by API validation.

## Tech Stack

- Backend: FastAPI + SQLite
- Frontend: React + Vite
- Tests: Pytest
- Process artifacts: ESAA event store and read models under `.roadmap/`

## Features

- Create root tasks
- Create subtasks (when depth allows)
- Edit task title/description
- Toggle completion per selected item only
- Delete tasks with cascade to descendants
- List tasks preserving parent-child hierarchy

## Project Structure

- `src/backend/`: API application
- `src/frontend/`: web UI
- `tests/`: backend automated tests
- `docs/spec/`: specification artifacts
- `docs/qa/`: QA artifacts
- `.roadmap/`: ESAA event store, contracts, projections, and memory

## Requirements

- Python 3.12+
- Node.js 20+

## Run Locally

### 1. Backend

```bash
.venv\Scripts\python -m uvicorn src.backend.main:app --host 127.0.0.1 --port 8000
```

API base URL: `http://127.0.0.1:8000`

### 2. Frontend

```bash
cd src/frontend
npm install
npx vite --host 127.0.0.1 --port 5173
```

Frontend URL: `http://127.0.0.1:5173`

## Tests

Run backend tests:

```bash
pytest tests/test_tasks_api.py
```

## ESAA Notes

This repository also stores ESAA execution artifacts:

- event log: `.roadmap/activity.jsonl`
- projections: `.roadmap/roadmap.json`, `.roadmap/issues.json`, `.roadmap/lessons.json`
- contracts/schemas: `.roadmap/*CONTRACT*.yaml`, `.roadmap/*.schema.json`

## Current Git State

- Initial commit already created locally.
- Remote configured as `origin` to GitHub.
- If the remote repository exists, publish with:

```bash
git push -u origin master
```
