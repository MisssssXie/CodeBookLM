import os
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

class AppConfig(BaseModel):
    GITEA_API_URL: str = os.getenv("GITEA_API_URL", "https://gitea.example.com/api/v1")
    GITEA_TOKEN: str = os.getenv("GITEA_TOKEN", "")
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    
    # Vector DB
    VECTOR_DB_TYPE: str = os.getenv("VECTOR_DB_TYPE", "chroma") # or supabase
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    
    # LLM
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Webhook
    WEBHOOK_SECRET: str = os.getenv("WEBHOOK_SECRET", "supersecret")
    
    # Storage
    REPO_STORAGE_PATH: str = os.getenv("REPO_STORAGE_PATH", "./repos")

settings = AppConfig()
