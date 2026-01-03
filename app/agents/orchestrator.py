import logging
import os
from langchain.agents import initialize_agent
from app.agents.tools import get_tools

# HuggingFace + Transformers
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
from langchain_huggingface import HuggingFacePipeline

# Ollama integration
from langchain_community.llms import Ollama

# OpenAI (still supported if needed)
from langchain_openai import OpenAI

# Configure logger for orchestrator
logger = logging.getLogger("agentic_flow")

def load_llm():
    """Load LLM based on provider specified in .env"""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "huggingface":
        model_name = os.getenv("HF_MODEL", "mistralai/Mistral-7B-Instruct-v0.2")
        logger.info(f"Loading HuggingFace model: {model_name}")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)
        hf_pipeline = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            max_new_tokens=512,
            temperature=0.2
        )
        return HuggingFacePipeline(pipeline=hf_pipeline)

    elif provider == "ollama":
        model_name = os.getenv("OLLAMA_MODEL", "mistral")
        logger.info(f"Loading Ollama model: {model_name}")
        return Ollama(model=model_name)

    else:  # default to OpenAI
        model_name = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        logger.info(f"Loading OpenAI model: {model_name}")
        return OpenAI(model=model_name, temperature=0)


def agentic_flow(db, query: str):
    """
    Agentic Flow Orchestrator.
    Routes natural language queries to the correct tool (Weather, Document QA, DB, Web Search).
    """

    try:
        if not query.strip():
            raise ValueError("Query cannot be empty")

        logger.info(f"Received agentic flow query: {query}")

        # Initialize LLM dynamically
        llm = load_llm()
        logger.debug("LLM initialized successfully")

        # Load tools
        tools = get_tools(db)
        logger.info(f"Loaded {len(tools)} tools: {[t.name for t in tools]}")

        # Create agent
        agent = initialize_agent(
            tools=tools,
            llm=llm,
            agent="zero-shot-react-description",
            verbose=True
        )
        logger.info("Agent initialized successfully")

        # Run query
        result = agent.run(query)
        logger.info(f"Agent result: {result}")

        return result

    except ValueError as ve:
        logger.warning(f"Validation error: {ve}")
        return {"error": str(ve)}
    except Exception as e:
        logger.error(f"Agent execution failed: {e}", exc_info=True)
        return {"error": f"Agent execution failed: {str(e)}"}