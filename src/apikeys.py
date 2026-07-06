from openai import OpenAI

import os
from dotenv import load_dotenv

def get_openai_key() -> str:
    """Load the OpenAI API key from the .env file in the project root."""
    load_dotenv()  # reads .env and loads variables into os.environ
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found. Make sure it's set in your .env file."
        )
    return api_key