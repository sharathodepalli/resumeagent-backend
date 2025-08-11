"""
Environment Configuration for Database-Integrated SmartResume System
"""
import os
from typing import Dict, Any

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://your-project.supabase.co")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "your-anon-key")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "your-service-role-key")

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", f"postgresql://postgres:password@{SUPABASE_URL.split('//')[1]}/postgres")
DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "10"))
DATABASE_MAX_OVERFLOW = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))

# Application Configuration
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# Security Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-jwt-secret-key")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

# API Configuration
API_RATE_LIMIT_PER_MINUTE = int(os.getenv("API_RATE_LIMIT_PER_MINUTE", "60"))
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
SUPPORTED_FILE_TYPES = os.getenv("SUPPORTED_FILE_TYPES", "pdf,docx,txt").split(",")

# Cache Configuration
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "3600"))
ENABLE_DATABASE_CACHE = os.getenv("ENABLE_DATABASE_CACHE", "true").lower() == "true"

# AI/LLM Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "openai")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2000"))

# Monitoring and Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
ENABLE_PERFORMANCE_MONITORING = os.getenv("ENABLE_PERFORMANCE_MONITORING", "true").lower() == "true"
ENABLE_ERROR_TRACKING = os.getenv("ENABLE_ERROR_TRACKING", "true").lower() == "true"
METRICS_RETENTION_DAYS = int(os.getenv("METRICS_RETENTION_DAYS", "30"))

# Production Settings
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",") if os.getenv("ALLOWED_ORIGINS") else ["*"]
ENABLE_DOCS = os.getenv("ENABLE_DOCS", "true" if ENVIRONMENT == "development" else "false").lower() == "true"

# Feature Flags
ENABLE_ANALYTICS = os.getenv("ENABLE_ANALYTICS", "true").lower() == "true"
ENABLE_USER_MANAGEMENT = os.getenv("ENABLE_USER_MANAGEMENT", "true").lower() == "true"
ENABLE_WORKFLOW_PERSISTENCE = os.getenv("ENABLE_WORKFLOW_PERSISTENCE", "true").lower() == "true"
ENABLE_DOCUMENT_GENERATION = os.getenv("ENABLE_DOCUMENT_GENERATION", "true").lower() == "true"

# Email Configuration (for notifications)
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@smartresume.com")

# Validation
def validate_configuration() -> Dict[str, Any]:
    """Validate configuration and return status"""
    errors = []
    warnings = []
    
    # Check required Supabase configuration
    if not SUPABASE_URL or SUPABASE_URL == "https://your-project.supabase.co":
        errors.append("SUPABASE_URL is not configured")
    
    if not SUPABASE_ANON_KEY or SUPABASE_ANON_KEY == "your-anon-key":
        errors.append("SUPABASE_ANON_KEY is not configured")
    
    # Check LLM configuration
    if not OPENAI_API_KEY and not ANTHROPIC_API_KEY:
        warnings.append("No LLM API keys configured - agents may not function properly")
    
    # Check production settings
    if ENVIRONMENT == "production":
        if SECRET_KEY == "your-secret-key-change-in-production":
            errors.append("SECRET_KEY must be changed in production")
        
        if DEBUG:
            warnings.append("DEBUG should be disabled in production")
        
        if "*" in ALLOWED_ORIGINS:
            warnings.append("ALLOWED_ORIGINS should be restricted in production")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }

# Export configuration
config = {
    "supabase": {
        "url": SUPABASE_URL,
        "anon_key": SUPABASE_ANON_KEY,
        "service_role_key": SUPABASE_SERVICE_ROLE_KEY
    },
    "database": {
        "url": DATABASE_URL,
        "pool_size": DATABASE_POOL_SIZE,
        "max_overflow": DATABASE_MAX_OVERFLOW
    },
    "app": {
        "environment": ENVIRONMENT,
        "debug": DEBUG,
        "host": HOST,
        "port": PORT
    },
    "security": {
        "secret_key": SECRET_KEY,
        "jwt_secret_key": JWT_SECRET_KEY,
        "jwt_algorithm": JWT_ALGORITHM,
        "jwt_expiration_hours": JWT_EXPIRATION_HOURS
    },
    "api": {
        "rate_limit_per_minute": API_RATE_LIMIT_PER_MINUTE,
        "max_file_size_mb": MAX_FILE_SIZE_MB,
        "supported_file_types": SUPPORTED_FILE_TYPES,
        "allowed_origins": ALLOWED_ORIGINS
    },
    "cache": {
        "ttl_seconds": CACHE_TTL_SECONDS,
        "enable_database_cache": ENABLE_DATABASE_CACHE
    },
    "llm": {
        "openai_api_key": OPENAI_API_KEY,
        "anthropic_api_key": ANTHROPIC_API_KEY,
        "default_provider": DEFAULT_LLM_PROVIDER,
        "model": LLM_MODEL,
        "temperature": LLM_TEMPERATURE,
        "max_tokens": LLM_MAX_TOKENS
    },
    "monitoring": {
        "log_level": LOG_LEVEL,
        "enable_performance_monitoring": ENABLE_PERFORMANCE_MONITORING,
        "enable_error_tracking": ENABLE_ERROR_TRACKING,
        "metrics_retention_days": METRICS_RETENTION_DAYS
    },
    "features": {
        "enable_analytics": ENABLE_ANALYTICS,
        "enable_user_management": ENABLE_USER_MANAGEMENT,
        "enable_workflow_persistence": ENABLE_WORKFLOW_PERSISTENCE,
        "enable_document_generation": ENABLE_DOCUMENT_GENERATION,
        "enable_docs": ENABLE_DOCS
    },
    "email": {
        "smtp_host": SMTP_HOST,
        "smtp_port": SMTP_PORT,
        "smtp_username": SMTP_USERNAME,
        "smtp_password": SMTP_PASSWORD,
        "from_email": FROM_EMAIL
    }
}

if __name__ == "__main__":
    # Validate configuration when run directly
    validation = validate_configuration()
    
    print("Configuration Validation Results:")
    print(f"Valid: {validation['valid']}")
    
    if validation['errors']:
        print("\nErrors:")
        for error in validation['errors']:
            print(f"  - {error}")
    
    if validation['warnings']:
        print("\nWarnings:")
        for warning in validation['warnings']:
            print(f"  - {warning}")
    
    print(f"\nEnvironment: {ENVIRONMENT}")
    print(f"Debug: {DEBUG}")
    print(f"Database URL configured: {'Yes' if DATABASE_URL else 'No'}")
    print(f"Supabase configured: {'Yes' if SUPABASE_URL and SUPABASE_ANON_KEY else 'No'}")
