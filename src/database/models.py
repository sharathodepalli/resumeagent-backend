"""
Database Models for Supabase Integration
"""
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import json


class UserProfile(BaseModel):
    """User profile model"""
    id: Optional[str] = None
    email: str
    full_name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    subscription_tier: str = "free"  # free, premium, enterprise
    usage_count: int = 0
    last_login: Optional[datetime] = None


class WorkflowRecord(BaseModel):
    """Database model for workflow records"""
    id: Optional[str] = None
    user_id: Optional[str] = None
    workflow_id: str
    status: str  # pending, in_progress, completed, failed
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    resume_filename: Optional[str] = None
    job_description_hash: Optional[str] = None
    resume_text_hash: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None
    
    # Results
    parsed_resume: Optional[Dict[str, Any]] = None
    job_analysis: Optional[Dict[str, Any]] = None
    skill_analysis: Optional[Dict[str, Any]] = None
    optimized_content: Optional[Dict[str, Any]] = None
    quality_assessment: Optional[Dict[str, Any]] = None
    overall_score: Optional[float] = None


class GeneratedDocument(BaseModel):
    """Database model for generated documents"""
    id: Optional[str] = None
    workflow_id: str
    document_type: str  # resume, cover_letter, linkedin_message
    content: str
    filename: Optional[str] = None
    file_path: Optional[str] = None
    personalization_score: Optional[float] = None
    keywords_included: List[str] = Field(default_factory=list)
    created_at: Optional[datetime] = None


class PerformanceMetric(BaseModel):
    """Database model for performance metrics"""
    id: Optional[str] = None
    metric_name: str
    metric_value: float
    context: Optional[str] = None
    workflow_id: Optional[str] = None
    agent_name: Optional[str] = None
    timestamp: Optional[datetime] = None


class ErrorLog(BaseModel):
    """Database model for error logging"""
    id: Optional[str] = None
    workflow_id: Optional[str] = None
    agent_name: Optional[str] = None
    error_type: str
    error_message: str
    error_severity: str  # low, medium, high, critical
    stack_trace: Optional[str] = None
    input_data_hash: Optional[str] = None
    recovery_strategy: Optional[str] = None
    timestamp: Optional[datetime] = None


class CacheEntry(BaseModel):
    """Database model for cache entries"""
    id: Optional[str] = None
    cache_key: str
    cache_value: Dict[str, Any]
    ttl: int  # Time to live in seconds
    created_at: Optional[datetime] = None
    accessed_at: Optional[datetime] = None
    access_count: int = 0
