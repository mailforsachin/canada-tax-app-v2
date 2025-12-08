from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str

    class Config:
        env_prefix = "TAXAPP_"
        env_file = ".env"


settings = Settings()
