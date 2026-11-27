
import time
import csv
import sqlite3
from pathlib import Path
from math import isclose

from sql_engine import generate_sql, execute_sql


DB_PATH = Path(__file__).resolve().parent / "sales.db"
REPORT_FILE = "extended_evaluation_results.csv"


TEST_CASES = [
    {
        "question": "How many orders are there?",
        "expected": [(500,)]
    },
    {
        "question": "What is the total sales?",
        "expected": [(531395.0,)]
    },
    {
        "question": "What is the total profit?",
        "expected": [(103698.22,)]
    },
    {
        "question": "How many distinct products are there?",
        "expected": [(10,)]
    },
    {
        "question": "Which product generated the highest total sales?",
        "expected": [("Laptop", 167200.0)]
    },
    {
        "question": "Which region generated the highest total sales?",
        "expected": [("South", 217370.0)]
    },
    {
        "question": "What are the total sales for each region?",
        "expected": [
            ("East", 123595.0),
            ("North", 96345.0),
            ("South", 217370.0),
            ("West", 94085.0)
        ]
    },
    {
        "question": "What is the average sales value per order?",
        "expected": [(1062.79,)]
    },
    {
        "question": "What are the total sales for Laptop?",
        "expected": [(167200.0,)]
    },
    {
        "question": "What are the total sales in the East region?",
        "expected": [(123595.0,)]
    },
    {
        "question": "What is the total quantity sold?",
        "expected": [(2816,)]
    },
    {
        "question": "What are the total sales for each product?",
        "expected": [
            ("Bookshelf", 64440.0),
            ("Chair", 24900.0),
            ("Desk", 46350.0),
            ("Headphones", 24525.0),
            ("Keyboard", 13500.0),
            ("Laptop", 167200.0),
            ("Monitor", 63000.0),
            ("Mouse", 5140.0),
            ("Office Table", 59840.0),
            ("Printer", 62500.0)
        ]
    },
    {
        "question": "Which regions share the lowest total sales?",
        "expected": [("West", 94085.0)]
    },
    {
        "question": (
            "Show the first 10 orders where sales are greater "
            "than 1000. Return exactly these columns: order_id, "
            "order_date, product_name, category, quantity, "
            "price, sales and profit. Order by order_id ascending."
        ),
        "reference_sql": """
            SELECT
                order_id,
                order_date,
                product_name,
                category,
                quantity,
                price,
                sales,
                profit
            FROM orders
            WHERE sales > 1000
            ORDER BY order_id ASC
            LIMIT 10
        """
    },
    {
        "question": "What are the total sales in the West region?",
        "expected": [(94085.0,)]
    }
]


def normalize(rows):
    """Convert results to a consistently ordered list."""

    return sorted(
        [tuple(row) for row in rows],
        key=lambda row: repr(row)
    )


def values_equal(actual, expected):
    """Compare numeric values with floating-point tolerance."""

    if (
        isinstance(actual, (int, float))
        and isinstance(expected, (int, float))
        and not isinstance(actual, bool)
        and not isinstance(expected, bool)
    ):
        return isclose(
            actual,
            expected,
            rel_tol=1e-9,
            abs_tol=1e-6
        )

    return actual == expected


def results_match(actual_rows, expected_rows):
    """Compare complete results without depending on row order."""

    actual = normalize(actual_rows)
    expected = normalize(expected_rows)

    if len(actual) != len(expected):
        return False

    for actual_row, expected_row in zip(actual, expected):

        if len(actual_row) != len(expected_row):
            return False

        for actual_value, expected_value in zip(
            actual_row, expected_row
        ):
            if not values_equal(actual_value, expected_value):
                return False

    return True


def get_reference_result(sql):
    """Execute trusted reference SQL to calculate expected results."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(sql)

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchall()

    return columns, rows


def get_expected(test):
    """Return expected columns and rows for a test."""

    if "reference_sql" in test:
        return get_reference_result(test["reference_sql"])

    return None, test["expected"]


def save_results(results):
    """Save detailed evaluation results to CSV."""

    fields = [
        "test_id",
        "question",
        "generated_sql",
        "expected",
        "actual",
        "status",
        "failure_reason",
        "error",
        "response_time_seconds"
    ]

    with open(
        REPORT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nDetailed report saved: {REPORT_FILE}")


def run_tests():

    results = []

    print("=" * 75)
    print("SQL GENIUS - EXTENDED EVALUATION")
    print("=" * 75)

    print("Database:", DB_PATH.name)
    print("Total tests:", len(TEST_CASES))
    print("SQL generation: LLM for every test")

    for index, test in enumerate(TEST_CASES, start=1):

        start = time.perf_counter()

        sql = ""
        actual = []
        expected = []
        status = "ERROR"
        error_message = ""
        failure_reason = ""

        print("\n" + "-" * 75)
        print(f"Test {index}: {test['question']}")

        try:
            expected_columns, expected = get_expected(test)

            # Generate SQL through the LLM for every test.
            sql = generate_sql(test["question"])

            print("\nGenerated SQL:")
            print(sql)

            columns, actual = execute_sql(sql)

            success = results_match(actual, expected)

            # Verify column names for the reference-query test.
            if success and expected_columns is not None:
                success = (
                    [name.lower() for name in columns]
                    == [name.lower() for name in expected_columns]
                )

            if success:
                status = "PASS"
            else:
                status = "FAIL"

                if len(actual) != len(expected):
                    failure_reason = (
                        f"Row count mismatch: expected {len(expected)}, "
                        f"received {len(actual)}."
                    )

                elif (
                    expected_columns is not None
                    and [name.lower() for name in columns]
                    != [name.lower() for name in expected_columns]
                ):
                    failure_reason = "Column names do not match."

                else:
                    failure_reason = (
                        "Generated SQL returned incorrect values."
                    )

            print("\nExpected:", normalize(expected))
            print("Actual:", normalize(actual))
            print("Status:", status)

            if failure_reason:
                print("Failure reason:", failure_reason)

        except Exception as error:
            error_message = str(error)

            print("Status: ERROR")
            print("Details:", error_message)

        elapsed = time.perf_counter() - start

        print(f"Response time: {elapsed:.2f} seconds")

        results.append({
            "test_id": index,
            "question": test["question"],
            "generated_sql": sql,
            "expected": repr(normalize(expected)),
            "actual": repr(normalize(actual)),
            "status": status,
            "failure_reason": failure_reason,
            "error": error_message,
            "response_time_seconds": round(elapsed, 2)
        })

    total = len(results)

    passed = sum(
        result["status"] == "PASS"
        for result in results
    )

    failed = sum(
        result["status"] == "FAIL"
        for result in results
    )

    errors = sum(
        result["status"] == "ERROR"
        for result in results
    )

    total_time = sum(
        result["response_time_seconds"]
        for result in results
    )

    accuracy = passed / total * 100 if total else 0

    print("\n" + "=" * 75)
    print("EXTENDED EVALUATION SUMMARY")
    print("=" * 75)

    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {errors}")
    print(f"Exact-result accuracy: {accuracy:.1f}%")

    print(
        f"Average response time: "
        f"{total_time / total:.2f} seconds"
    )

    if failed or errors:
        print("\nFAILED / ERROR TESTS:")

        for result in results:
            if result["status"] != "PASS":
                print(
                    f"Test {result['test_id']}: "
                    f"{result['status']}"
                )

                print(
                    "Reason:",
                    result["failure_reason"] or result["error"]
                )

    save_results(results)

    print("\nEvaluation completed.")


if __name__ == "__main__":
    run_tests()
