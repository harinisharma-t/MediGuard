
import sqlite3
from pathlib import Path

from backend.core.interaction_checker import check_interaction
from backend.services.ai_explainer import generate_ai_explanation
from backend.services.brand_generic_mapper import get_generic_ingredients

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware


DATABASE_FILE = (
    Path(__file__).resolve().parents[2]
    / "database"
    / "mediguard.db"
)


app = FastAPI(
    title="MediGuard API",
    description=(
        "An educational medication interaction "
        "and allergy checking API."
    ),
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://mediguard-harini-2026-83slhbpdq-harini-t.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class InteractionExplanationRequest(BaseModel):
    drug_a: str = Field(..., min_length=1, max_length=100)
    drug_b: str = Field(..., min_length=1, max_length=100)


@app.get("/")
def home():
    return {
        "message": "Welcome to MediGuard API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "MediGuard",
    }





@app.get("/drugs/search")
def search_drugs(
    query: str = Query(..., min_length=1, max_length=100)
):
    query = query.strip()

    if not query:
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be empty.",
        )

    search_term = f"%{query}%"

    with sqlite3.connect(DATABASE_FILE) as connection:
        connection.row_factory = sqlite3.Row

        drugs = connection.execute(
            """
            SELECT
                id,
                generic_name,
                brand_name,
                active_ingredient,
                rxcui,
                product_name,
                product_type
            FROM drugs
            WHERE LOWER(generic_name) LIKE LOWER(?)
               OR LOWER(brand_name) LIKE LOWER(?)
               OR LOWER(active_ingredient) LIKE LOWER(?)
               OR LOWER(product_name) LIKE LOWER(?)
            ORDER BY generic_name, brand_name, product_name
            LIMIT 50;
            """,
            (
                search_term,
                search_term,
                search_term,
                search_term,
            ),
        ).fetchall()

        results = []

    for drug in drugs:
        drug_data = dict(drug)

        brand_name = drug_data["brand_name"]
        generic_name = drug_data["generic_name"]

        if (
            brand_name
            and generic_name
            and brand_name.strip().casefold()
            != generic_name.strip().casefold()
        ):
            drug_data["generic_ingredients"] = (
                get_generic_ingredients(brand_name)
            )
        else:
            drug_data["generic_ingredients"] = []

        results.append(drug_data)

    return {
        "query": query,
        "count": len(results),
        "results": results,
    }


@app.get("/interactions/check")
def check_drug_interaction(
    drug_a: str = Query(..., min_length=1, max_length=100),
    drug_b: str = Query(..., min_length=1, max_length=100),
):
    drug_a = drug_a.strip()
    drug_b = drug_b.strip()

    if not drug_a or not drug_b:
        raise HTTPException(
            status_code=422,
            detail="Both medicine names are required.",
        )

    result = check_interaction(drug_a, drug_b)

    return {
        "drug_a": drug_a,
        "drug_b": drug_b,
        "result": result,
        "disclaimer": (
            "This result is based on the available local database. "
            "No recorded interaction does not prove that a "
            "medicine combination is safe."
        ),
    }


@app.post("/interactions/explain")
def explain_drug_interaction(
    request: InteractionExplanationRequest,
):
    drug_a = request.drug_a.strip()
    drug_b = request.drug_b.strip()

    if not drug_a or not drug_b:
        raise HTTPException(
            status_code=422,
            detail="Both medicine names are required.",
        )

    interaction_result = check_interaction(drug_a, drug_b)

    explanation_input = {
        "drug_a": drug_a,
        "drug_b": drug_b,
        **interaction_result,
    }

    explanation = generate_ai_explanation(explanation_input)

    return {
        "drug_a": drug_a,
        "drug_b": drug_b,
        "interaction": interaction_result,
        "explanation": explanation["explanation"],
        "provider": explanation["provider"],
        "used_fallback": explanation["used_fallback"],
        "disclaimer": (
            "This is an educational explanation, not medical advice. "
            "Consult a qualified healthcare professional before "
            "making medication decisions."
        ),
    }
