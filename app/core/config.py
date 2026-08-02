from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = ""  # default placeholder

    class Config:
        env_file = ".env"

settings = Settings()
