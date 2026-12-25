"""Natural language -> SQL agent with read-only execution and self-correction."""
import os
import re
import sqlite3
import sys

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You write SQLite queries. Use only this schema:\n{schema}\n"
               "Return ONE read-only SELECT statement and nothing else. "
               "Select only the needed columns and add LIMIT 50 to long lists."),
    ("human", "Question: {question}\n{feedback}"),
])

def connect(path):
    # mode=ro makes SQLite itself refuse any write
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)

def get_schema(con):
    rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
    return "\n".join(r[0] for r in rows)

def clean_sql(text):
    text = re.sub(r"```(?:sql)?", "", text).strip().rstrip(";").strip()
    if not re.match(r"(?i)^(select|with)\b", text):
        raise ValueError("Only SELECT queries are allowed")
    return text

def ask(question, llm, db="shop.db", retries=2):
    """Return (sql, columns, rows). Failed queries are sent back to the model to fix."""
    con = connect(db)
    chain = PROMPT | llm | StrOutputParser()
    schema, feedback = get_schema(con), ""
    try:
        for attempt in range(retries + 1):
            raw = chain.invoke({"schema": schema, "question": question, "feedback": feedback})
            try:
                sql = clean_sql(raw)
                cur = con.execute(sql)
                return sql, [c[0] for c in cur.description], cur.fetchmany(50)
            except (ValueError, sqlite3.Error) as e:
                if attempt == retries:
                    raise RuntimeError(f"Could not answer: {e}") from e
                feedback = f"Your previous query:\n{raw}\nfailed with: {e}\nFix it."
    finally:
        con.close()

def main():
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        sys.exit("Set GROQ_API_KEY in .env (see .env.example)")
    from langchain_groq import ChatGroq
    llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)
    print("Ask about the shop data (type 'exit' to quit)")
    while (q := input("\n> ").strip()).lower() != "exit":
        if not q:
            continue
        try:
            sql, cols, rows = ask(q, llm)
            print(f"\nSQL: {sql}\n\n" + " | ".join(cols))
            for row in rows:
                print(" | ".join(map(str, row)))
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    main()
