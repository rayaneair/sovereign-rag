from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from generate import answer
from fastapi.middleware.cors import CORSMiddleware

# On crée l'application API
app = FastAPI(title="Assistant Nexora", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Le "contrat" d'entrée : ce qu'on attend du client
class Question(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)


# Route de santé : "es-tu en vie ?"
@app.get("/health")
def health():
    return {"status": "ok"}


# Route principale : on pose une question
@app.post("/ask")
def ask(payload: Question):
    try:
        result = answer(payload.question)
        return result
    except Exception:
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")