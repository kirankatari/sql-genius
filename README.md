# SQL Genius

SQL Genius is a local application that converts natural-language questions into SQLite queries, validates the generated SQL for safety, executes it against a sample sales database, and explains the result in plain English.

The database is already populated. `sales.db` contains 100 customers, 10 products, 500 orders, and 500 payments, dated January 1, 2026, through October 31, 2026.

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit application with Query Studio, query history, and database explorer |
| `sql_engine.py` | Generates SQL using Ollama, validates queries, and executes read-only SQL |
| `setup_db.py` | Creates and populates the SQLite database |
| `sales.db` | Active database used by the application |
| `sales_backup.db` | Original database containing 10 orders |
| `evaluate.py` | Original evaluation script |
| `evaluate_extended.py` | Extended evaluation with 15 test questions |
| `prompt_experiment.py` | Compares basic and schema-aware prompts |
| `prompt_experiment_results.csv` | Results of the prompt comparison |
| `verify_safety.py` | Tests SQL validation using 10 unsafe queries |
| `requirements.txt` | Required Python packages |
| `data/` | Readable copies of database totals |
| `docs/prompts.md` | Explanation of the SQL prompt and the result-explanation prompt |
| `docs/data.md` | Database tables, totals, and example answers |

## Requirements

- Python 3.12 or later
- Ollama
- SQLite (included with Python)
- The `qwen2.5-coder:3b` Ollama model

## Installation and Setup

### 1. Install Ollama

Download and install Ollama from:

https://ollama.com

### 2. Download the model

Open PowerShell or a terminal and run:

```bash
ollama pull qwen2.5-coder:3b
3. Install Python dependencies
Navigate to the SQL Genius project folder:


cd sql-genius
Install the required packages:


python -m pip install -r requirements.txt
4. Run the application

streamlit run app.py
The application will open in your browser.

Note: SQL Genius uses the local Ollama endpoint at http://localhost:11434 and the qwen2.5-coder:3b model. The Streamlit interface can open without Ollama, but SQL generation requires Ollama to be running and the model to be available.

Questions to Try
These are examples of questions supported by the application. The results below were calculated directly from sales.db.

Question	Result
What is the total profit?
$103,698.22
How many orders are there?
500
What are the total sales for each region?
South: $217,370; East: $123,595; North: $96,345; West: $94,085
Which product generated the highest total sales?
Laptop: $167,200
Which payment method is used most frequently?
PayPal: 109 payments
Which customers have placed more than 5 orders?
39 customers
How It Works
The application reads the database schema, including table and column names.
It builds a prompt containing the schema, SQL generation rules, and the user's question.
Ollama generates a SQLite query.
SQLGlot validates that the query contains a single supported read-only statement and uses only authorized tables: orders, customers, products, and payments.
SQLite executes the query in read-only mode and returns at most 100 rows.
A second Ollama call reads the question, the SQL that ran, and the rows that came back, then writes a short plain-English explanation. It is told not to invent numbers.
The application shows that explanation, the generated SQL, and the result table.
No database rows are sent when the SQL is generated. Only the rows that query returned are sent for the explanation. In this dataset, "last month" means October 2026, from 2026-10-01 up to but not including 2026-11-01.

Testing and Evaluation
Run the extended evaluation:


python evaluate_extended.py
This script evaluates 15 natural-language questions against expected database results.

Run the SQL safety tests:


python verify_safety.py
This script checks whether unsafe queries, such as unauthorized table access, data modification statements, and invalid SQL, are rejected.

Run the prompt comparison experiment:


python prompt_experiment.py
This compares a basic prompt with a schema-aware prompt and saves the results to prompt_experiment_results.csv.

Latest Test Results
Test	Result
Extended SQL evaluation
15/15 passed
SQL safety tests
10/10 passed
Basic prompt experiment
1/5 passed
Schema-aware prompt experiment
5/5 passed
These results reflect the latest test runs on the current sample database.

Rebuild the Database
To recreate the database, run:


python setup_db.py
The setup script is designed to be safe to run again without adding duplicate customer, product, or order records.

Documentation
docs/prompts.md – SQL prompt, explanation prompt, and safety rules.
docs/data.md – Database schema, sample data, and expected results.