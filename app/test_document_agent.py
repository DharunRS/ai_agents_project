import pytest
from app.agents.document_agent import answer_question

sample_text = """
Company Policy

Leave Policy:
Employees are entitled to 20 days annual leave.
Carryover up to 5 days is allowed.

Code of Conduct:
Treat colleagues with respect.
"""

def test_leave_policy_found():
    question = "What is the leave policy?"
    result = answer_question(sample_text, question)
    assert result["source"] == "document"
    assert "20 days" in result["answer"]

def test_code_of_conduct_found():
    question = "What is the code of conduct?"
    result = answer_question(sample_text, question)
    assert result["source"] == "document"
    assert "respect" in result["answer"]

def test_unknown_question():
    question = "Who is the CEO of Google?"
    result = answer_question(sample_text, question)
    assert result["source"] == "document"
    assert result["answer"] == "NOT IN DOCUMENT"
