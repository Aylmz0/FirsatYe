from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "FırsatYe API"
    POSTGRES_USER: str = "firsatye_user"
    POSTGRES_PASSWORD: str = "secure_password_123"
    POSTGRES_DB: str = "firsatye_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: str = "5432"
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    class Config:
        env_file = "../../infrastructure/.env"

settings = Settings()
