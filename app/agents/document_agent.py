import re
from typing import Dict, Optional
from app.services import web_search  # your existing web search service

# LangChain imports for semantic search
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain_openai import OpenAI

SECTION_HEADERS = [
    r"leave policy",
    r"attendance policy",
    r"code of conduct",
    r"benefits",
    r"termination",
    r"privacy",
    r"security",
]

# Persistent ChromaDB directory
CHROMA_DIR = "vector_store"
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def extract_text_from_pdf_bytes(data: bytes) -> str:
    try:
        from io import BytesIO
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(data))
        text_chunks = []
        for page in reader.pages:
            text_chunks.append(page.extract_text() or "")
        return "\n".join(text_chunks)
    except Exception:
        return ""


def find_section(text: str, header_regex: str) -> Optional[str]:
    pattern = re.compile(
        rf"({header_regex}[:\-]?\s*)(.+?)(?=\n\s*[A-Z][A-Za-z ]+[:\-]|\Z)",
        flags=re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(2).strip() if match else None


def keyword_snippet(text: str, query: str, window: int = 200) -> Optional[str]:
    tl = text.lower()
    ql = query.lower().strip()
    idx = tl.find(ql)
    if idx == -1:
        tokens = [t for t in re.split(r"\W+", ql) if t]
        key = " ".join(tokens[:3])
        idx = tl.find(key)
        if idx == -1:
            return None
    start = max(0, idx - window)
    end = min(len(text), idx + window)
    return text[start:end].strip()


def answer_question(doc_text: str, question: str) -> Dict:
    q = question.lower().strip()
    text_norm = doc_text if doc_text else ""

    # Regex section match
    for header in SECTION_HEADERS:
        if re.search(header, q):
            section = find_section(text_norm, header)
            if section:
                return {"source": "document", "answer": section}

    # Special case: leave policy
    if "leave policy" in q:
        section = find_section(text_norm, r"leave policy")
        if section:
            return {"source": "document", "answer": section}
        return {"source": "document", "answer": "Leave policy not specified in document."}

    # Keyword snippet
    snippet = keyword_snippet(text_norm, q)
    if snippet:
        return {"source": "document", "answer": f"...{snippet}..."}

    return {"source": "document", "answer": "NOT IN DOCUMENT"}


def semantic_search_answer(text: str, question: str) -> Dict:
    try:
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        docs = splitter.create_documents([text])

        vectordb = Chroma.from_documents(docs, embeddings, persist_directory=CHROMA_DIR)
        vectordb.persist()

        retriever = vectordb.as_retriever(search_kwargs={"k": 3})
        llm = OpenAI(model="gpt-3.5-turbo", temperature=0)
        qa = RetrievalQA.from_chain_type(llm, retriever=retriever)

        answer = qa.run(question)
        return {"source": "semantic", "answer": answer}
    except Exception as e:
        return {"source": "semantic", "answer": f"Semantic search failed: {str(e)}"}


def document_qa_pipeline(file_bytes: bytes, filename: str, question: str) -> Dict:
    # Extract text
    if filename.lower().endswith(".pdf"):
        text = extract_text_from_pdf_bytes(file_bytes)
    else:
        try:
            text = file_bytes.decode("utf-8", errors="ignore")
        except Exception:
            text = ""

    # Rule-based answer
    result = answer_question(text, question)

    if result.get("answer") == "NOT IN DOCUMENT":
        # Try semantic search
        semantic_result = semantic_search_answer(text, question)
        if semantic_result.get("answer") and "failed" not in semantic_result["answer"].lower():
            return semantic_result

        # Web fallback
        web_answer = web_search.search_google(question)
        return {"document": result, "web": web_answer}

    return result