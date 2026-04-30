import anthropic
import sqlalchemy

from src.config import settings

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
SQL_GEN_PROMPT = open("prompts/sql_generation.md").read()
SQL_SYNTH_PROMPT = open("prompts/sql_synthesis.md").read()


async def answer_with_sql(question: str) -> str:
    sql = _generate_sql(question)
    rows = _execute_sql(sql)
    return _synthesize_answer(question, sql, rows)


def _generate_sql(question: str) -> str:
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=SQL_GEN_PROMPT,
        messages=[{"role": "user", "content": question}],
    )
    return message.content[0].text.strip().removeprefix("```sql").removesuffix("```").strip()


def _execute_sql(sql: str) -> list[dict]:
    engine = sqlalchemy.create_engine(settings.database_url)
    with engine.connect() as conn:
        result = conn.execute(sqlalchemy.text(sql))
        return [dict(row._mapping) for row in result]


def _synthesize_answer(question: str, sql: str, rows: list[dict]) -> str:
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=SQL_SYNTH_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Question: {question}\nSQL: {sql}\nResults: {rows}",
            }
        ],
    )
    return message.content[0].text
