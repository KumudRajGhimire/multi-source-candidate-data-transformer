# Candidate Data Transformer & App

This repository contains a full-stack application and a data transformation pipeline.

## Project Structure

- **`pipeline/`**: A command-line Python application that acts as a Multi-Source Candidate Data Transformer. It deterministically processes and normalizes candidate data from CSV, JSON (simulating LinkedIn), and plain text resumes into a unified structured JSON profile.
- **`backend/`**: A FastAPI-based Python backend that provides an API for candidate data pipeline operations. It uses SQLAlchemy and a local SQLite database.
- **`frontend/`**: A React + Vite frontend application styled with Tailwind CSS to visualize and manage candidate lists and details.

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** & **npm**

## Setup & Running

### 1. Data Pipeline
The pipeline is a standalone deterministic engine that ingests, normalizes, merges, and validates candidate data.

```bash
# Navigate to the pipeline directory
cd pipeline

# Install required library (phonenumbers is the only external dependency)
pip install phonenumbers

# Run the pipeline against the provided sample inputs
python main.py --csv sample_inputs/recruiter.csv \
               --linkedin sample_inputs/linkedin_profile.json \
               --resume sample_inputs/resume.txt \
               --config config.json
```

### 2. Backend API
The backend exposes API endpoints for candidate operations. It automatically generates a local SQLite database (`candidates.db`) upon startup.

```bash
# From the project root directory
pip install -r requirements.txt

# Run the FastAPI server
uvicorn backend.main:app --reload
```
- The API will be running at [http://127.0.0.1:8000](http://127.0.0.1:8000). 
- View the interactive Swagger API documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 3. Frontend Application
The frontend is a Vite-powered React single-page application.

```bash
# Navigate to the frontend directory
cd frontend

# Install Node dependencies
npm install

# Start the development server
npm run dev
```
- The frontend will be running at [http://localhost:5173](http://localhost:5173) (default Vite port).

## Architecture Insights

- **Pipeline Engine**: Implements a robust deterministic approach. It uses individual `extractors/` for varying formats, `normalizers/` for fields like phone/date/email/skills, followed by a conflict resolution `merger`, a `deriver` for derived metrics (like years of experience), and a final `projector`/`validator` against a provided JSON config schema.
- **Backend**: Built with FastAPI. Uses `SQLAlchemy` ORM, `pydantic` for schema validation, and `python-multipart` to support potential file uploads for resume/CSV data ingestion.
- **Frontend**: A minimal, performant frontend built with React, `axios` for fetching APIs, `lucide-react` for icons, and `Tailwind CSS` for aesthetic, responsive design.
