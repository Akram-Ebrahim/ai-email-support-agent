from pydantic_settings import BaseSettings
from enum import Enum

class DistanceMetric(str, Enum):
    COSINE = "Cosine"
    EUCLID = "Euclid"
    DOT = "Dot"

class Settings(BaseSettings):

    AGENT_NAME: str
    AGENT_ROLE: str

    OPENAI_API_KEY: str
    OPENAI_API_BASE: str
    LLM_MODEL_NAME: str

    GMAIL_PUBSUB_TOPIC: str
    NGROK_AUTH_TOKEN: str

    LOADER_DIRECTORY: str
    CHUNKER_HEADERS_TO_SPLIT: list[tuple[str, str]]

    HF_TOKEN: str
    EMBEDDING_MODEL_NAME: str
    EMBEDDING_MODEL_SIZE: int
    EMBEDDING_MODEL_DISTANCE_METRIC: DistanceMetric
    VECTOR_STORE_COLLECTION_NAME: str

    QDRANT_HOST: str
    QDRANT_PORT: int

    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str

    class Config:
        env_file = ".env"

def get_settings():
    return Settings()