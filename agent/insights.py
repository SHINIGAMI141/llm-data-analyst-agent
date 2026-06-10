from agent.llm import run_prompt
from utils.logger import logger


def generate_insights(question, df):

    logger.info(
        "Generating business insights"
    )

    data_preview = df.head(20).to_string()

    prompt = f"""
You are a business analyst.

Question:
{question}

Results:
{data_preview}

Provide:

1. Direct answer
2. Key findings
3. Business implications
"""

    insights = run_prompt(prompt)

    logger.info(
        "Business insights generated successfully"
    )

    return insights