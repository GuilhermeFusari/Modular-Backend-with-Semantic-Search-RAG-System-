from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "RAG Engine Pro"
    API_V1_STR: str = "/api/v1"
    
    # URL padrão (se rodar localmente fora do docker, usa localhost)
    DATABASE_URL: str = "postgresql+asyncpg://admin:adminpassword@localhost:5432/rag_db"
    SECRET_KEY: str = "sua_chave_super_secreta_e_aleatoria_aqui" 
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    model_config = SettingsConfigDict(
        env_file=".env", 
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()
