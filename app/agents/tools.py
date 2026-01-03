from langchain.agents import Tool
from app.agents.weather_agent import weather_agent
from app.agents.document_agent import document_qa_pipeline
from app.agents.db_agent import parse_intent, execute_intent
from app.services.web_search import search_google
from sqlalchemy.orm import Session

def get_tools(db: Session):
    return [
        Tool(
            name="Weather Tool",
            func=lambda q: weather_agent(q),
            description="Use for weather-related queries"
        ),
        Tool(
            name="Document QA Tool",
            func=lambda q: document_qa_pipeline(q["file"], q["filename"], q["question"]),
            description="Use for document-based questions"
        ),
        Tool(
            name="Google Search Tool",
            func=lambda q: search_google(q),
            description="Use for general knowledge queries not in DB or document"
        ),
        Tool(
            name="DB Tool",
            func=lambda q: execute_intent(db, parse_intent(q)),
            description="Use for meeting scheduling and DB queries"
        ),
    ]
