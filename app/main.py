from dotenv import load_dotenv
load_dotenv()

import logging
from fastapi import FastAPI, Depends, UploadFile, File, Form, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

# --- Database ---
from app.services.database import Base, engine, get_db

# --- Models ---
from app.models.meeting_model import Meeting

# --- Agents ---
from app.agents.weather_agent import weather_agent
from app.agents.meeting_agent import schedule_meeting_if_weather_good
from app.agents.db_agent import parse_intent, execute_intent
from app.agents.document_agent import document_qa_pipeline
from app.agents.orchestrator import agentic_flow

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),  # Save logs to file
        logging.StreamHandler()               # Print logs to console
    ]
)
logger = logging.getLogger("ai_agents")

# --- FastAPI App ---
app = FastAPI(title="AI Agents Project 🚀")

# Ensure DB tables exist
Base.metadata.create_all(bind=engine)

# --- Schemas ---
class NLQuery(BaseModel):
    query: str


# ---------------------------
# Global Exception Handlers
# ---------------------------

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(status_code=400, content={"error": str(exc)})

@app.exception_handler(SQLAlchemyError)
async def db_error_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"error": "Database error occurred"})

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


# ---------------------------
# Middleware for Request Logging
# ---------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response


# ----------------------------
# Agent 1: Weather Intelligence
# ----------------------------
@app.get("/weather")
def get_weather(query: str = Query(..., description="e.g. 'Weather in Chennai tomorrow'")):
    try:
        if not query.strip():
            raise ValueError("Query cannot be empty")
        logger.info(f"Weather query: {query}")
        return {"weather": weather_agent(query)}
    except Exception as e:
        logger.error(f"Weather agent failed: {e}", exc_info=True)
        return {"error": str(e)}


# ----------------------------
# Agent 2: Document QA + Web Intelligence
# ----------------------------
@app.post("/documents/ask")
async def doc_ask(file: UploadFile = File(...), question: str = Form(...)):
    try:
        if not question.strip():
            raise ValueError("Question cannot be empty")
        data = await file.read()
        logger.info(f"Document QA query: {question}, file: {file.filename}")
        return document_qa_pipeline(data, file.filename, question)
    except Exception as e:
        logger.error(f"Document QA failed: {e}", exc_info=True)
        return {"error": str(e)}


# ----------------------------
# Agent 3: Meeting Scheduling + Weather Reasoning
# ----------------------------
@app.post("/meetings/schedule-if-good")
def schedule_if_good(
    city: str = Query("Chennai", description="City for weather check"),
    db: Session = Depends(get_db)
):
    try:
        logger.info(f"Meeting scheduling request for city: {city}")
        return schedule_meeting_if_weather_good(db, city)
    except Exception as e:
        logger.error(f"Meeting scheduling failed: {e}", exc_info=True)
        return {"error": str(e)}


# ----------------------------
# Agent 4: Natural Language → Database Query
# ----------------------------
@app.post("/nlq")
def nl_to_query(req: NLQuery, db: Session = Depends(get_db)):
    try:
        if not req.query.strip():
            raise ValueError("Query cannot be empty")
        logger.info(f"NLQ query: {req.query}")
        intent = parse_intent(req.query)
        return execute_intent(db, intent)
    except Exception as e:
        logger.error(f"NLQ agent failed: {e}", exc_info=True)
        return {"error": str(e)}


# ----------------------------
# Agent 5: Agentic Flow Orchestrator (LangChain)
# ----------------------------
@app.post("/agentic-flow")
def run_agentic_flow(req: NLQuery, db: Session = Depends(get_db)):
    try:
        if not req.query.strip():
            raise ValueError("Query cannot be empty")
        logger.info(f"Agentic flow query: {req.query}")
        result = agentic_flow(db, req.query)
        logger.info(f"Agentic flow result: {result}")
        return {"response": result}
    except Exception as e:
        logger.error(f"Agentic flow failed: {e}", exc_info=True)
        return {"error": str(e)}


# ----------------------------
# Homepage route
# ----------------------------
@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {
        "message": "Welcome to AI Agents Project 🚀",
        "docs": "Visit /docs for interactive API testing"
    }


@app.get("/ping")
def ping():
    logger.info("Ping endpoint accessed")
    return {"status": "ok"}