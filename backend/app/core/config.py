from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg://bpsc:bpsc@localhost:5432/bpsc"
    JWT_SECRET: str = "please_change"
    JWT_EXPIRES_MIN: int = 1440  # 1 day

    class Config:
        env_file = ".env"

settings = Settings()
