import os
from dotenv import load_dotenv

load_dotenv()

MODEL = "qwen3-vl-8b-instruct"

LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")

DATASET_PATH = os.path.join(
    os.getcwd(),
    "dataset",
    "2",
    "ecommerce_customer_behavior_dataset_v2.csv"
)