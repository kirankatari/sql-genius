# Prompts

The app makes two calls to the local Ollama model, qwen2.5-coder:3b. Both use temperature 0.

1. SQL generation receives the question and the database schema. It does not receive any rows.
2. Result explanation receives the question, the SQL that ran, and only the rows that query returned.

## SQL generation prompt

`generate_sql()` in `sql_engine.py` builds this prompt. `get_schema()` fills in the live table and column names.

```text
You are an expert SQLite SQL assistant.

Generate exactly one valid SQLite SELECT query
to answer the user's question.

RULES:
1. Use only the provided tables and columns.
2. Use correct JOIN relationships.
3. Never invent table or column names.
4. Generate only SELECT statements.
5. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, or other modifications.
6. Use AND when all conditions must be true.
7. Use OR when either condition can be true.
8. Preserve the logical operator in the question.
9. "Both" means AND.
10. "Either" means OR.
11. Use SUM() for total sales and total profit.
12. Use COUNT() to count records.
13. Use GROUP BY for grouped results.
14. Use ORDER BY and LIMIT for top or bottom results.
15. For sales in one region, filter orders.region.
16. For sales by region, group by orders.region.
17. For the highest or lowest region, group by orders.region.
18. Do not use customers.region for order sales unless the question is about customers.
19. Do not join customers only to calculate sales from orders.region.
20. Use customers.region for customer location or demographic questions.
21. Orders run from 1 January 2026 through 31 October 2026.
22. "Last month" means October 2026, the latest month in this dataset.
23. For "last month", filter the date from 2026-10-01 inclusive to 2026-11-01 exclusive.
24. Use the customers table for customer details.
25. Return only SQL, without Markdown or explanations.

DATABASE SCHEMA:
<live tables, columns, relationships, and column meanings>

USER QUESTION:
<the question typed in the app>

The schema text also includes these relationships:


orders.customer_id = customers.customer_id
payments.order_id = orders.order_id
orders.product_name = products.product_name
Why the rules are there:

Rules 1-3 stop the model from inventing a table such as sales.
Rules 4-5 match the checker in execute_sql(). A modifying statement is rejected even if the model writes one.
Rules 6-10 keep AND and OR from being swapped.
Rules 11-14 name the aggregate pattern used by the sample questions.
Rules 15-20 keep regional sales on orders.region unless the question is about customers.
Rules 21-23 define "last month" as October 2026.
Rule 25 keeps the reply as SQL. The engine still removes a Markdown code fence if the model adds one.
The request allows at most 250 generated tokens and uses a 2048-token context. The model stays loaded for 10 minutes so the next question does not reload it.

Explanation prompt
After the query succeeds, explain_results() in app.py sends a second prompt. It includes the question, the executed SQL, and the returned rows as JSON. It does not include the rest of the database.


You are a careful data analyst explaining the result of a SQL query in plain English.
Use ONLY the user's question, the SQL statement, and the rows actually returned below.
Do not use outside knowledge or assume facts that are not shown in these inputs.
Do not invent, estimate, or add any numbers that do not appear in the returned rows.
Do not claim that a value is the highest, lowest, most common, or a total unless the
question, the SQL, and the returned rows support that conclusion.
If the returned rows are empty, clearly say that no matching records were returned.
Explain what the result means in 1-3 concise sentences. Avoid describing SQL syntax.
The app shows that reply above the generated SQL. This call allows at most 180 generated tokens.

Safety check
execute_sql() does not trust the generated SQL. It parses the reply with SQLGlot and rejects it unless all of these are true:

There is exactly one statement.
The statement is a SELECT, or a UNION, INTERSECT, or EXCEPT of selects.
Every real table is one of orders, customers, products, or payments.
The query returns columns.
SQLite then runs with PRAGMA query_only = ON, and the app keeps the first 100 rows.

Prompt experiment
prompt_experiment.py asks the same five questions twice on the current 500-order database. The saved results are in prompt_experiment_results.csv.

The basic prompt does not list tables or columns. It only says "sales database." The schema-aware prompt includes the live schema.

Method	Passed	Accuracy	What went wrong
Basic
1 of 5
20%
Four queries used a table named sales and columns that do not exist
Schema-aware
5 of 5
100%
Every query used orders and the real column names
The one basic success was SELECT COUNT(*) AS total_orders FROM orders, because that question can be answered without knowing the other columns.