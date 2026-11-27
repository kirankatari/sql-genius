# Prompts

The app calls the local model `qwen2.5-coder:3b` twice. Both calls use temperature 0.

1. SQL generation receives the question and the schema. It does not receive any rows.
2. The explanation receives the question, the SQL that ran, and only the rows that query returned.

## SQL generation

`generate_sql()` in `sql_engine.py` builds the prompt. `get_schema()` fills in the live table and column names.

The model is told to:

- Use only the provided tables and columns, and the real joins.
- Return one `SELECT` and never `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, or `CREATE`.
- Keep AND and OR as written. "Both" means AND. "Either" means OR.
- Use `SUM` for money, `COUNT` for rows, `GROUP BY` for a breakdown, and `ORDER BY` with `LIMIT` for a top or bottom result.
- For order sales by region, use `orders.region`. Use `customers.region` only when the question is about customers.
- Treat the order dates as 1 January 2026 through 31 October 2026.
- Treat "last month" as October 2026, from `2026-10-01` inclusive to `2026-11-01` exclusive.
- Return only SQL, with no explanation.

The schema also states these relationships:

- `orders.customer_id = customers.customer_id`
- `payments.order_id = orders.order_id`
- `orders.product_name = products.product_name`

The call allows 250 generated tokens and a 2048-token context. The model stays loaded for 10 minutes.

## Explanation

After the query succeeds, `explain_results()` in `app.py` sends a second prompt with the question, the executed SQL, and the returned rows as JSON. The rest of the database is not included.

The model is told to:

- Use only that question, that SQL, and those rows.
- Not invent numbers.
- Not call a value the highest, lowest, or a total unless the rows support it.
- Say when no rows were returned.
- Answer in 1 to 3 sentences and not describe SQL syntax.

The page shows that reply above the SQL. This call allows 180 generated tokens.

## Safety check

`execute_sql()` parses the reply with SQLGlot and rejects it unless all of these are true:

- There is exactly one statement.
- It is a `SELECT`, or a `UNION`, `INTERSECT`, or `EXCEPT` of selects.
- Every real table is `orders`, `customers`, `products`, or `payments`.
- The query returns columns.

SQLite then runs with `PRAGMA query_only = ON`. The app keeps the first 100 rows.

## Prompt experiment

`prompt_experiment.py` asks five questions twice on the current 500-order database. Results are in `prompt_experiment_results.csv`.

The basic prompt does not list tables or columns. The schema-aware prompt does.

| Method | Passed | Accuracy | What went wrong |
| --- | --- | --- | --- |
| Basic | 1 of 5 | 20% | Four queries invented a `sales` table and columns that do not exist |
| Schema-aware | 5 of 5 | 100% | Every query used `orders` and the real column names |

The one basic success was `SELECT COUNT(*) FROM orders`, because that question does not need the other column names.
