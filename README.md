# SQL Agent
Ask questions in plain English and get SQL plus results. Stack: Python, LangChain, Groq, SQLite.

## Run
    pip install -r requirements.txt
    cp .env.example .env      # add your key from console.groq.com
    python seed_db.py
    python agent.py

Try: "Top 3 customers by total spend", "Monthly revenue in 2026", "Which product sells most in Pune?"

## How it works
1. Reads the table definitions from the database.
2. Sends the schema and question to the model.
3. Allows only SELECT/WITH and opens the database read-only.
4. If a query fails, sends the error back to the model to fix (2 retries).

## Test
    pytest -q
