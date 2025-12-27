from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"
    chroma_db_path: str = "./chroma_db"
    secret_key: str = "dev-secret-key-change-in-production"
    log_level: str = "INFO"
    
    # S3 storage for ChromaDB (optional, for AWS deployments)
    chroma_s3_bucket: Optional[str] = None
    chroma_s3_prefix: str = "chroma_db"
    aws_region: Optional[str] = os.getenv("AWS_REGION", "us-east-1")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()


