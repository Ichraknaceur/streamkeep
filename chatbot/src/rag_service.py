import anthropic
import chromadb

from src.config import settings

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
RAG_PROMPT = open("prompts/rag.md").read()


def _get_chroma_collection():
    chroma = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)
    return chroma.get_or_create_collection(settings.CHROMA_COLLECTION)


async def answer_with_rag(question: str) -> str:
    collection = _get_chroma_collection()

    results = collection.query(
        query_texts=[question],
        n_results=5,
        include=["documents", "metadatas"],
    )

    context = "\n\n".join(results["documents"][0])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=RAG_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}",
            }
        ],
    )
    return message.content[0].text
