import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM Settings
    AZURE_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
    AZURE_DEPLOYMENT = os.getenv("AZURE_DEPLOYMENT_NAME")

    # Infrastructure Settings
    CONTAINER_NAME = "sentinel-target-service"
    IMAGE_NAME = "sentinel-target-image"
    HOST_PORT = 5001
    CONTAINER_PORT = 5000
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RAG_PATH = os.path.join(BASE_DIR, "src", "knowledge", "chroma_db")

    @classmethod
    def validate(cls):
        if not cls.AZURE_KEY:
            raise ValueError("❌ CRITICAL: AZURE_OPENAI_API_KEY is missing in .env")
