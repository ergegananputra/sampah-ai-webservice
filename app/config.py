from pydantic_settings import BaseSettings, SettingsConfigDict

class ConfigEnv(BaseSettings):
    APP_NAME: str
    APP_HOST: str 
    APP_PORT: int

    AI_MODEL_WEIGHT_PATH: str

    model_config = SettingsConfigDict(
        case_sensitive=True,
        env_file='.env'
    )

ENV = ConfigEnv() # type: ignore