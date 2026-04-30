import anthropic
from fastapi import APIRouter
from pydantic import BaseModel

from src.config import settings
from src.rag_service import answer_with_rag
from src.sql_service import answer_with_sql

router = APIRouter(tags=["Chat"])
client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

ROUTER_PROMPT = open("prompts/router.md").read()


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    source: str  # "rag" or "sql"


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    route = _classify_query(request.question)

    if route == "sql":
        answer = await answer_with_sql(request.question)
        return ChatResponse(answer=answer, source="sql")

    answer = await answer_with_rag(request.question)
    return ChatResponse(answer=answer, source="rag")


def _classify_query(question: str) -> str:
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=10,
        system=ROUTER_PROMPT,
        messages=[{"role": "user", "content": question}],
    )
    return message.content[0].text.strip().lower()
