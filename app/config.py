import os
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")

MAX_INPUT_TOKENS = 3000
MAX_OUTPUT_TOKENS = 1000

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"] 
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 720

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")