
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from insightiq.backend.ai_query_engine import answer_question
from insightiq.backend.metrics import METRICS


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="InsightIQ API",
    description="AI-powered business intelligence assistant using DataPulse.",
    version="2.0.0",
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "InsightIQ API",
        "version": "2.0.0",
    }


@app.get("/metrics")
def get_metrics():
    return {"metrics": METRICS}


@app.post("/ask")
def ask_question(request: QuestionRequest):

    try:
        result = answer_question(request.question)

        if result["status"] == "unsupported":
            return result

        return result

    except ValueError as exc:
        logger.warning("AI query validation failed: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("InsightIQ query execution failed")

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to process the business question. "
                "Check the API logs for details."
            ),
        ) from exc
