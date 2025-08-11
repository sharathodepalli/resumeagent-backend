"""
Configuration management for SmartResume Agent System
Enhanced with database integration support
"""
import os
from typing import Optional, List
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with database integration"""
    
    # Environment
    debug: bool = Field(default=True, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # API Keys
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    
    # Supabase Configuration (backward compatible)
    supabase_url: Optional[str] = Field(default=None, env="SUPABASE_URL")
    supabase_key: Optional[str] = Field(default=None, env="SUPABASE_KEY")
    supabase_service_key: Optional[str] = Field(default=None, env="SUPABASE_SERVICE_KEY")
    
    # Additional Supabase fields for new integration
    supabase_anon_key: Optional[str] = Field(default=None, env="SUPABASE_ANON_KEY")
    supabase_service_role_key: Optional[str] = Field(default=None, env="SUPABASE_SERVICE_ROLE_KEY")
    
    # API Settings
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_reload: bool = Field(default=True, env="API_RELOAD")
    host: str = Field(default="127.0.0.1", env="HOST")
    port: int = Field(default=8000, env="PORT")
    
    # Document Processing
    max_file_size: int = Field(default=10485760, env="MAX_FILE_SIZE")  # 10MB
    allowed_file_types: str = Field(default="pdf,docx,txt", env="ALLOWED_FILE_TYPES")
    output_format: str = Field(default="docx", env="OUTPUT_FORMAT")
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=10, env="RATE_LIMIT_PER_MINUTE")
    rate_limit_per_hour: int = Field(default=100, env="RATE_LIMIT_PER_HOUR")
    
    # Production Settings  
    allowed_origins: str = Field(default="*", env="ALLOWED_ORIGINS")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Allow extra fields without validation errors
    
    @property
    def allowed_file_types_list(self) -> list[str]:
        """Get allowed file types as a list"""
        return [ft.strip() for ft in self.allowed_file_types.split(",")]
    
    @property
    def allowed_origins_list(self) -> list[str]:
        """Get allowed origins as a list"""
        if self.allowed_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    @property
    def effective_supabase_anon_key(self) -> Optional[str]:
        """Get effective anon key (backward compatible)"""
        return self.supabase_anon_key or self.supabase_key
    
    @property
    def effective_supabase_service_key(self) -> Optional[str]:
        """Get effective service key (backward compatible)"""
        return self.supabase_service_role_key or self.supabase_service_key


# Global settings instance
settings = Settings()
