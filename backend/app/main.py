from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import List

from .core.config import settings
from .services.firestore import get_firestore_client
from .services.nlp import analyze_sentiment


class AnalyzeRequest(BaseModel):
	userId: str
	text: str


class AnalyzeResponse(BaseModel):
	id: str
	userId: str
	text: str
	sentimentScore: float
	sentimentMagnitude: float
	createdAt: str


class Entry(BaseModel):
	id: str
	userId: str
	text: str
	sentimentScore: float
	sentimentMagnitude: float
	createdAt: str


app = FastAPI(title="Mood Journal API", version="1.0.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.allowed_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
	return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
async def post_analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
	if not payload.text.strip():
		raise HTTPException(status_code=400, detail="Text is required")

	try:
		analysis = await analyze_sentiment(payload.text)
		score = float(analysis.get("documentSentiment", {}).get("score", 0.0))
		magnitude = float(analysis.get("documentSentiment", {}).get("magnitude", 0.0))
	except Exception as exc:
		raise HTTPException(status_code=502, detail=f"NLP error: {exc}")

	db = get_firestore_client()
	created_at = datetime.now(timezone.utc)
	entry_data = {
		"userId": payload.userId,
		"text": payload.text,
		"sentimentScore": score,
		"sentimentMagnitude": magnitude,
		"createdAt": created_at,
	}
	doc_ref = db.collection("entries").document()
	doc_ref.set(entry_data)
	doc_id = doc_ref.id

	return AnalyzeResponse(
		id=doc_id,
		userId=payload.userId,
		text=payload.text,
		sentimentScore=score,
		sentimentMagnitude=magnitude,
		createdAt=created_at.isoformat(),
	)


@app.get("/entries/{user_id}", response_model=List[Entry])
async def get_entries(user_id: str) -> List[Entry]:
	db = get_firestore_client()
	query = db.collection("entries").where("userId", "==", user_id)
	docs = query.stream()
	results: List[Entry] = []
	for doc in docs:
		data = doc.to_dict() or {}
		created_at = data.get("createdAt")
		iso_created = created_at.isoformat() if hasattr(created_at, "isoformat") else str(created_at)
		results.append(
			Entry(
				id=doc.id,
				userId=data.get("userId", ""),
				text=data.get("text", ""),
				sentimentScore=float(data.get("sentimentScore", 0.0)),
				sentimentMagnitude=float(data.get("sentimentMagnitude", 0.0)),
				createdAt=iso_created,
			)
		)
	# Sort by createdAt ascending without requiring Firestore composite index
	results.sort(key=lambda e: e.createdAt)
	return results
