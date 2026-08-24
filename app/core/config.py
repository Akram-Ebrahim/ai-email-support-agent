from pydantic_settings import BaseSettings

class Settings(BaseSettings):

    AGENT_NAME: str
    AGENT_ROLE: str

    OPENAI_API_KEY: str
    OPENAI_API_BASE: str
    LLM_MODEL_NAME: str

    class Config:
        env_file = ".env"

def get_settings():
    return Settings()