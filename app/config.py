from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from typing import List


class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., description="Telegram bot token")
    ADMIN_IDS: List[int] = Field(default_factory=list)
    
    # MySQL Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "your_password"
    DB_NAME: str = "oil_shop"

    PAYMENTS_ENABLED: bool = False
    PAYMENT_PROVIDER_TOKEN: str | None = None
    CURRENCY: str = "RUB"
    SHOP_TITLE: str = "Моторные масла"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    @field_validator('ADMIN_IDS', mode='before')
    @classmethod
    def parse_admin_ids(cls, v):
        if isinstance(v, str):
            return [int(x.strip()) for x in v.split(",") if x.strip()]
        elif isinstance(v, int):
            return [v]
        elif isinstance(v, list):
            return v
        return []

    @property
    def db_url(self) -> str:
        """Generate MySQL database URL"""
        return (f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}")


def load_settings() -> Settings:
    return Settings()
