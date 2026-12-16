
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Thread

import requests
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from classifier import classify
from llm_extractor import OLLAMA_MODEL, OLLAMA_URL, extract_symptom_phrases
from rules import DEPRESSION, ANXIETY, MANIA, CLASSIFICATION_CRITERIA
from symptom_map import symptom_map


# OLLAMA LIFECYCLE

model_state = {"status": "loading", "error": None}


def preload_model():
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "keep_alive": -1},
            timeout=180
        )
        response.raise_for_status()
        model_state["status"] = "ready"

    except requests.RequestException as error:
        model_state.update(status="error", error=str(error))


@asynccontextmanager
async def lifespan(app: FastAPI):
    loader = Thread(target=preload_model, daemon=True)
    loader.start()

    try:
        yield
    finally:
        loader.join()

        if model_state["status"] == "ready":
            try:
                response = requests.post(
                    OLLAMA_URL,
                    json={"model": OLLAMA_MODEL, "keep_alive": 0},
                    timeout=15
                )
                response.raise_for_status()
            except requests.RequestException as error:
                print(f"Ollama unload failed: {error}")


app = FastAPI(lifespan=lifespan)


# INPUT STRUCTURES

class TextInput(BaseModel):
    text: str


class SymptomInput(BaseModel):
    symptoms: list[str]


# ASSEMBLE VISUALIZATION DATA

def build_result(method, text, symptom_ids, extractions):
    result = classify({"symptoms": symptom_ids})
    matched = set(result["symptoms"])

    return {
        "input": {
            "method": method,
            "text": text
        },
        "extractions": extractions,
        "symptoms": result["symptoms"],
        "groups": {
            "depression": sorted(matched & DEPRESSION),
            "anxiety": sorted(matched & ANXIETY),
            "mania": sorted(matched & MANIA)
        },
        "criteria": CLASSIFICATION_CRITERIA,
        "disorders": result["disorders"]
    }


# OLLAMA STATUS

@app.get("/model/status")
def model_status():
    return model_state


# AVAILABLE SYMPTOMS

@app.get("/symptoms")
def list_symptoms():
    return [
        {
            "id": item["class"].removeprefix("ex:"),
            "display": item["display"],
            "variants": item["variants"]
        }
        for item in symptom_map
    ]


# FREE-TEXT EXTRACTION AND CLASSIFICATION

@app.post("/analyze/text")
def analyze_text(payload: TextInput):
    if model_state["status"] != "ready":
        raise HTTPException(
            status_code=503,
            detail="Ollama is not ready."
        )

    try:
        extractions = extract_symptom_phrases(payload.text)
        symptom_ids = [item["symptom_id"] for item in extractions]

    except (requests.RequestException, ValueError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama extraction failed: {error}"
        ) from error

    try:
        return build_result(
            "free_text",
            payload.text,
            symptom_ids,
            extractions
        )

    except ValueError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Invalid symptom ID from Ollama: {error}"
        ) from error


# DIRECT SYMPTOM CLASSIFICATION

@app.post("/analyze/symptoms")
def analyze_symptoms(payload: SymptomInput):
    try:
        return build_result(
            "dropdown",
            None,
            payload.symptoms,
            []
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# SERVE OBSERVABLE FRONTEND

app.mount(
    "/",
    StaticFiles(
        directory=str(Path(__file__).resolve().parent / "dist"),
        html=True
    ),
    name="observable"
)
