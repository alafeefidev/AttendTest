from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )
    
    API_PORT: str = Field(default="8989")
    OR_KEY: str = Field(default="")
    DEFAULT_MODEL: str = Field(default="google/gemma-3-27b-it")
    
    @field_validator("API_PORT", mode="before")
    @classmethod
    def validate_api_port(cls, v: str) -> str:
        if v.strip() == "":
            return "8989"
        
        port = int(v)
        if 0 <= port <= 65535:
            return v
        else:
            raise ValueError("API_PORT should be between 0 and 65535")
    
    @field_validator("OR_KEY")
    @classmethod
    def validate_or_key(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("OR_KEY must not be empty")
        return v
    
    @field_validator("DEFAULT_MODEL", mode="before")
    @classmethod
    def validate_default_model(cls, v: str) -> str:
        return v if v.strip() != "" else "google/gemma-3-27b-it"
    

settings = Settings()