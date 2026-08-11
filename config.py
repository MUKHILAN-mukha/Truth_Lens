import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GOOGLE_FACTCHECK_API_KEY = os.getenv("GOOGLE_FACTCHECK_API_KEY", "")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

FACTCHECK_API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
NEWSAPI_URL = "https://newsapi.org/v2/everything"
