# SQL Genius

SQL Genius turns an English question into a safe SQLite query, runs it on a sample sales database, and explains the result in plain English.

`sales.db` already contains 100 customers, 10 products, 500 orders, and 500 payments, from January 1, 2026 through October 31, 2026.

## Project structure

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit app: question box, SQL, results, and the plain-English explanation |
| `sql_engine.py` | Sends the question to Ollama, checks the SQL, and runs it read-only |
| `setup_db.py` | Creates and fills the database |
| `sales.db` | Database the app uses |
| `sales_backup.db` | Original 10-order database |
| `evaluate.py` | Five question tests and seven safety tests |
| `evaluate_extended.py` | Fifteen question tests |
| `prompt_experiment.py` | Compares a basic prompt with a schema-aware prompt |
| `prompt_experiment_results.csv` | Saved prompt-comparison results |
| `verify_safety.py` | Ten unsafe queries that must be rejected |
| `requirements.txt` | Python packages |
| `data/` | Readable copies of the database totals |
| `docs/prompts.md` | The SQL prompt and the explanation prompt |
| `docs/data.md` | Tables, totals, and example answers |

## Requirements

- Python 3.12 or later
- Ollama
- SQLite, included with Python
- The Ollama model `qwen2.5-coder:3b`

## Setup

Install Ollama from https://ollama.com, then download the model:

```bash
ollama pull qwen2.5-coder:3b
```

In this project folder, install the packages and start the app:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The page opens in the browser. SQL generation needs Ollama running at `http://localhost:11434`.

## Questions to try

| Question | Result in sales.db |
| --- | --- |
| What is the total profit? | $103,698.22 |
| How many orders are there? | 500 |
| What are the total sales for each region? | South $217,370; East $123,595; North $96,345; West $94,085 |
| Which product generated the highest total sales? | Laptop, $167,200 |
| Which payment method is used most frequently? | PayPal, 109 payments |
| Which customers have placed more than 5 orders? | 39 customers |

## How it works

1. The app reads the real table and column names.
2. Ollama writes one SQLite `SELECT` from the question and that schema. No database rows are sent for this step.
3. SQLGlot allows only one read-only statement, and only the tables `orders`, `customers`, `products`, and `payments`.
4. SQLite runs the query with `PRAGMA query_only = ON` and returns at most 100 rows.
5. A second Ollama call reads the question, the SQL, and those rows, then writes 1 to 3 plain-English sentences. It is told not to invent numbers.
6. The page shows the explanation, the SQL, and the result table.

In this database, "last month" means October 2026: from `2026-10-01` up to, but not including, `2026-11-01`.

## Tests

```bash
python evaluate_extended.py
python verify_safety.py
python prompt_experiment.py
```

| Test | Result |
| --- | --- |
| Extended SQL evaluation | 15/15 passed |
| SQL safety tests | 10/10 passed |
| Basic prompt | 1/5 passed |
| Schema-aware prompt | 5/5 passed |

These results are from the current 500-order database.

## Rebuild the database

```bash
python setup_db.py
```

Running it again does not add duplicate customers, products, or orders.

## Documentation

- [Prompt notes](docs/prompts.md)
- [Data notes](docs/data.md)
