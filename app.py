import os
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from langchain_groq import ChatGroq

from agent import ask
from seed_db import seed

load_dotenv()
app = FastAPI()

# Vercel only allows writing to the temp folder
DB = (Path(tempfile.gettempdir()) / "shop.db").as_posix()
seed(DB)

PAGE = """<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SQL Agent</title>
<body style="font-family:sans-serif;max-width:700px;margin:40px auto;padding:0 16px">
<h1>SQL Agent</h1>
<p>Ask about the sample shop data.</p>
<input id="q" style="width:75%" maxlength="200" value="Top 3 customers by total spend">
<button onclick="run()">Ask</button>
<pre id="out" style="white-space:pre-wrap"></pre>
<script>
async function run() {
  out.textContent = "Thinking...";
  try {
    const r = await fetch("/ask?q=" + encodeURIComponent(q.value));
    const d = await r.json();
    out.textContent = d.error || d.sql + "\\n\\n" +
      [d.columns, ...d.rows].map(x => x.join(" | ")).join("\\n");
  } catch (e) { out.textContent = "Request failed"; }
}
</script>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

@app.get("/ask")
def answer(q: str = Query(max_length=200)):
    try:
        llm = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)
        sql, columns, rows = ask(q, llm, DB)
        return {"sql": sql, "columns": columns, "rows": rows}
    except Exception as e:
        print(e)
        return {"error": "Could not answer that. Try rephrasing."}