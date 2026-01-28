import os
from dotenv import load_dotenv

load_dotenv()


class Secrets:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_api_model = os.getenv("GEMINI_API_MODEL")
        self.gemini_base_url = os.getenv("GEMINI_BASE_URL")

        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is missing in environment variables")

        if not self.gemini_api_model:
            raise ValueError("GEMINI_API_MODEL is missing in environment variables")

        if not self.gemini_base_url:
            raise ValueError("GEMINI_BASE_URL is missing in environment variables")
