"""
Configuration management for MicroMesh
Stores credentials and settings (not actively used in Phase 1)
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings and credentials"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Allow extra fields from environment
        case_sensitive=False  # HF_API_TOKEN -> hf_api_token
    )
    
    # API Configuration
    app_name: str = "MicroMesh"
    app_version: str = "0.1.0"
    debug: bool = True
    
    # Hugging Face (Phase 2+)
    hf_api_token: Optional[str] = None
    hf_text_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    hf_image_model: str = "openai/clip-vit-base-patch32"
    
    # Qdrant (Phase 3+)
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_path: Optional[str] = None  # If set, uses local file storage (no server needed)
    
    # Firebase (Optional - Phase 4+)
    firebase_project_id: Optional[str] = None
    firebase_client_email: Optional[str] = None
    firebase_credentials_path: Optional[str] = None
    
    # Vendor Isolation
    vendor_id_min_length: int = 1
    vendor_id_max_length: int = 64
    
    # Search Configuration
    default_top_k: int = 10
    max_top_k: int = 100


# Global settings instance
settings = Settings()

