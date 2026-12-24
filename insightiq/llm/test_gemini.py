
from insightiq.llm.sql_generator import generate_sql


if __name__ == "__main__":

    question = "Which category had the highest revenue in May 2026?"

    print("\nUser question:")
    print(question)

    try:
        sql = generate_sql(question)

        print("\nGemini generated SQL:")
        print("-" * 60)
        print(sql)
        print("-" * 60)

    except Exception as exc:
        print("\nSQL generation failed.")
        print(type(exc).__name__)
        print(str(exc))
