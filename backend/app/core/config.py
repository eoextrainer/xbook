from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "EOEX Publishing"
    API_V1_STR: str = "/api/v1"
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///./eoex.db"
    JWT_SECRET_KEY: str = "change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    MEDIA_ROOT: str = "./media"
    FRONTEND_ORIGIN: str = "*"
    MAGZ_ROOT: str = "/home/sos10/Documents/XBOOX/magz"
    MAGZ_SEED_ON_STARTUP: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
