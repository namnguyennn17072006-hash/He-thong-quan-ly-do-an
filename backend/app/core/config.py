from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "mysql+pymysql://thesis_app:thesis_dev_pass@127.0.0.1:3306/thesis_mgmt?charset=utf8mb4"
    jwt_secret_key: str = "replace-this-with-a-long-random-secret"
    jwt_access_token_expire_minutes: int = 30
    upload_dir: str = "uploads"
    meeting_cancel_min_hours: int = 24

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="after")
    def validate_security_settings(self):
        if self.app_env.lower() in {"production", "prod"}:
            if len(self.jwt_secret_key) < 32 or self.jwt_secret_key == "replace-this-with-a-long-random-secret":
                raise ValueError("Production requires a unique JWT_SECRET_KEY of at least 32 characters")
            if "thesis_dev_pass" in self.database_url:
                raise ValueError("Production DATABASE_URL must not use the demo database password")
        return self


settings = Settings()
