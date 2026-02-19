"""
[Module: Core Configuration]
Responsável por centralizar todas as variáveis de ambiente e configurações da aplicação.
Refatorações aplicadas:
- Remoção de chaves e senhas hardcoded (Secret Key, DB URL) para garantir segurança.
- Inclusão das variáveis OLLAMA_API_URL e UPLOAD_DIR para evitar acoplamento nos serviços.
- Uso estrito do Pydantic Settings para validação na inicialização da API.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    PROJECT_NAME: str = "RAG Engine Pro"
    API_V1_STR: str = "/api/v1"
    
    # Variáveis críticas sem valores default no código
    DATABASE_URL: str 
    SECRET_KEY: str 
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Dependências externas e sistema de arquivos
    OLLAMA_API_URL: str = "http://host.docker.internal:11434/api/generate"
    UPLOAD_DIR: str = "uploads"

    model_config = SettingsConfigDict(
        env_file=".env", 
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()

# Garante que o diretório de uploads exista na inicialização
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)