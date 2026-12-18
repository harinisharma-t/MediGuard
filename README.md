# MediGuard

**AI-Assisted Drug Interaction and Medication Safety Checker**

## Problem Statement

MediGuard is an AI-assisted medication safety and decision-support application designed to help patients and caregivers understand potential medication risks.

The system allows users to search for medicines, check potential drug-drug interactions, and receive understandable explanations of identified risks. It uses medicine information from RxNorm and OpenFDA, along with a local SQLite database.

MediGuard is an educational prototype. It is not intended to diagnose medical conditions, prescribe medications, or replace professional medical advice.

## Project Goals

- Identify potential drug-drug interactions.
- Check medicines against recorded allergies.
- Classify potential medication risks.
- Generate understandable explanations of identified risks.
- Help patients prepare questions for healthcare professionals.
- Provide a simple interface for medication safety checks.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | SQLite |
| Medicine database | RxNorm |
| Drug information | OpenFDA |
| AI explanations | NVIDIA API with rule-based fallback |
| Medicine matching | RapidFuzz |
| Testing | Pytest |
| Code quality | ESLint |

## Key Features

- **Medicine Search:** Search medicines using generic names, brand names, and RxNorm product information.
- **Brand-to-Generic Mapping:** Identify generic ingredients associated with brand-name medicines.
- **Drug Interaction Checking:** Check selected medicines against the available local interaction database.
- **Medicine Name Matching:** Normalize medicine names and provide fuzzy matching for variations and misspellings.
- **AI-Assisted Explanations:** Generate understandable medication interaction explanations using an LLM when available, with a rule-based fallback.
- **Allergy Matching:** Backend module for matching recorded allergens against medicine names and active ingredients.
- **Risk Scoring:** Backend module for basic medication risk classification.

**Implementation note:** Allergy matching and risk scoring modules are present in the backend, but they are not currently exposed as separate API endpoints in the application.

## Application Screenshots

### Homepage
![MediGuard Homepage](docs/screenshots/homepage.png)

### Medicine Search
![Medicine Search](docs/screenshots/medicine-search.png)

### Interaction Checker
![Drug Interaction Checker](docs/screenshots/interaction-checker.png)

## Project Structure

```text
## Project Structure

```text
MediGuard/
├── backend/
│   ├── api/
│   ├── core/
│   ├── services/
│   ├── tests/
│   └── utils/
├── database/
│   └── mediguard.db
├── data/
├── docs/
│   ├── architecture.md
│   └── research-notes.md
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── logs/
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/harinisharma-t/MediGuard.git
cd MediGuard
```

### 2. Set up the Python environment

```powershell
python -m venv venv
```

Activate the environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Start the backend

From the project root, run:

```powershell
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000
```

Backend address:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 4. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend address:

`http://localhost:5173`

Keep both backend and frontend terminals running while using the application.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | API health check |
| GET | `/drugs/search` | Search medicines |
| GET | `/interactions/check` | Check potential drug interactions |
| POST | `/interactions/explain` | Generate an interaction explanation |

Interactive endpoint testing is available through the FastAPI Swagger documentation at `/docs`.

## Running Tests

Run backend tests from the project root:

```powershell
python -m pytest backend/tests -q
```

Run frontend linting:

```powershell
cd frontend
npm run lint
```

Build the frontend for production:

```powershell
npm run build
```

## Testing Status

The project has successfully completed the following verification checks:

- 146 backend tests passed.
- Frontend ESLint checks passed.
- Vite production build completed successfully.
- Backend health endpoint verified.
- Medicine search tested using Eylea.
- Drug interaction checking tested through the API.
- Rule-based explanation fallback verified.
- Frontend medicine search and backend connectivity verified.

## Current Limitations

- The local drug interaction database has limited coverage.
- A missing interaction result does not establish that a medicine combination is safe.
- Allergy matching and risk scoring are not yet exposed through dedicated API endpoints.
- AI explanations may use the rule-based fallback when the external LLM service is unavailable.
- The application is an educational prototype and has not been clinically validated.
- The project currently runs locally and does not have a public deployment.

## Safety Disclaimer

MediGuard is an educational medication decision-support prototype, not a medical diagnosis or treatment tool.

Its results are based on available data and may be incomplete. Always consult a qualified healthcare professional before making medication decisions. Never start, stop, or change medication based solely on this application's results.

## Future Scope

- Integrate allergy checking into the API and frontend.
- Connect risk scoring to the medication checking workflow.
- Expand and validate the interaction database.
- Add patient prescription and allergy management.
- Improve deployment and automated CI/CD workflows.
