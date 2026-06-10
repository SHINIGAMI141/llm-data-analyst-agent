from agent.sql_generator import generate_sql
from database.queries import run_sql
from utils.validator import validate_sql
from agent.insights import generate_insights

def ask(question):

    print("\n" + "=" * 80)
    print(f"QUESTION:\n{question}")

    sql = generate_sql(question)

    print("\nGENERATED SQL:")
    print(sql)

    if not validate_sql(sql):

        print("\nBLOCKED")
        return

    try:

        df = run_sql(sql)

        print("\nRESULT:")
        print(df.head())

        insights = generate_insights(
            question,
            df
        )

        print("\nINSIGHTS:")
        print(insights)

    except Exception as e:

        print("\nERROR:")
        print(e)


if __name__ == "__main__":

    test_questions = [

        "What are the top 5 cities by total revenue?",

        "Which product category has the highest average customer rating?",

        "Do returning customers spend more than new customers?"
    ]

    for question in test_questions:

        ask(question)