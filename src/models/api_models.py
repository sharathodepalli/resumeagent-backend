"""
Enhanced API Models for Database-Integrated SmartResume System
Comprehensive response models for all endpoints with database persistence
"""
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional, Union
from enum import Enum
from datetime import datetime

from models.schemas import ProcessingResult, ProcessingStatus


class ResumeOptimizationRequest(BaseModel):
    """Request model for resume optimization"""
    resume_text: str = Field(..., min_length=50, description="Resume text content")
    job_description: str = Field(..., min_length=50, description="Job description")
    resume_filename: Optional[str] = Field(None, description="Original filename if uploaded")


class ResumeOptimizationResponse(BaseModel):
    """Response model for resume optimization"""
    success: bool = Field(..., description="Whether optimization was successful")
    message: str = Field(..., description="Response message")
    workflow_id: Optional[str] = Field(None, description="Unique workflow identifier")
    execution_time: float = Field(..., description="Processing time in seconds")
    processing_result: Optional[ProcessingResult] = Field(None, description="Detailed processing results")
    stage_results: Dict[str, Any] = Field(default_factory=dict, description="Results from each processing stage")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
    errors: List[str] = Field(default_factory=list, description="Error messages")


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str = Field(..., description="Overall system health status")
    message: str = Field(..., description="Health check message")
    timestamp: float = Field(..., description="Health check timestamp")
    uptime: float = Field(..., description="System uptime in seconds")
    details: Optional[Dict[str, Any]] = Field(None, description="Detailed health information")


class AnalyticsResponse(BaseModel):
    """Response model for analytics data"""
    success: bool = Field(..., description="Whether analytics request was successful")
    data: Dict[str, Any] = Field(..., description="Analytics data")
    period_days: int = Field(..., description="Analytics period in days")
    user_id: Optional[str] = Field(None, description="User ID if user-specific analytics")
    error: Optional[str] = Field(None, description="Error message if failed")


class UserProfileResponse(BaseModel):
    """Response model for user profile"""
    success: bool = Field(..., description="Whether request was successful")
    profile: Optional[Dict[str, Any]] = Field(None, description="User profile data")
    error: Optional[str] = Field(None, description="Error message if failed")


class WorkflowHistoryResponse(BaseModel):
    """Response model for workflow history"""
    success: bool = Field(..., description="Whether request was successful")
    workflows: List[Dict[str, Any]] = Field(default_factory=list, description="List of workflows")
    total_count: int = Field(..., description="Total number of workflows")
    limit: int = Field(..., description="Results limit")
    offset: int = Field(..., description="Results offset")
    error: Optional[str] = Field(None, description="Error message if failed")


class WorkflowStatusResponse(BaseModel):
    """Response model for workflow status"""
    workflow_id: str = Field(..., description="Workflow identifier")
    status: str = Field(..., description="Current workflow status")
    progress: Optional[float] = Field(None, description="Progress percentage (0-100)")
    stage: Optional[str] = Field(None, description="Current processing stage")
    estimated_completion: Optional[str] = Field(None, description="Estimated completion time")
    error_message: Optional[str] = Field(None, description="Error message if failed")


class DocumentDownloadResponse(BaseModel):
    """Response model for document downloads"""
    success: bool = Field(..., description="Whether download was successful")
    document_type: str = Field(..., description="Type of document")
    filename: str = Field(..., description="Suggested filename")
    content: Optional[str] = Field(None, description="Document content")
    download_url: Optional[str] = Field(None, description="Download URL if applicable")
    error: Optional[str] = Field(None, description="Error message if failed")


class QualityReportResponse(BaseModel):
    """Response model for quality assessment reports"""
    workflow_id: str = Field(..., description="Workflow identifier")
    overall_score: Optional[float] = Field(None, description="Overall quality score (0-100)")
    quality_assessment: Optional[Dict[str, Any]] = Field(None, description="Detailed quality assessment")
    recommendations: List[str] = Field(default_factory=list, description="Quality improvement recommendations")
    metrics: Dict[str, float] = Field(default_factory=dict, description="Quality metrics")


class FeedbackRequest(BaseModel):
    """Request model for user feedback"""
    workflow_id: str = Field(..., description="Workflow identifier")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    comments: Optional[str] = Field(None, description="Additional comments")
    categories: Optional[List[str]] = Field(None, description="Feedback categories")


class FeedbackResponse(BaseModel):
    """Response model for feedback submission"""
    success: bool = Field(..., description="Whether feedback was saved")
    message: str = Field(..., description="Response message")
    feedback_id: Optional[str] = Field(None, description="Feedback identifier")


class SystemMetricsResponse(BaseModel):
    """Response model for system metrics"""
    success: bool = Field(..., description="Whether request was successful")
    metrics: Dict[str, Any] = Field(..., description="System metrics data")
    timestamp: float = Field(..., description="Metrics timestamp")
    collection_period: Optional[str] = Field(None, description="Metrics collection period")


class CacheStatsResponse(BaseModel):
    """Response model for cache statistics"""
    size: int = Field(..., description="Current cache size")
    max_size: int = Field(..., description="Maximum cache size")
    hit_rate: float = Field(..., description="Cache hit rate")
    miss_rate: float = Field(..., description="Cache miss rate")
    entries: int = Field(..., description="Number of cache entries")


class AgentHealthResponse(BaseModel):
    """Response model for individual agent health"""
    agent_name: str = Field(..., description="Agent name")
    status: str = Field(..., description="Agent health status")
    last_execution: Optional[float] = Field(None, description="Last successful execution timestamp")
    error_count: int = Field(default=0, description="Recent error count")
    performance_score: Optional[float] = Field(None, description="Performance score")


class CircuitBreakerStatusResponse(BaseModel):
    """Response model for circuit breaker status"""
    name: str = Field(..., description="Circuit breaker name")
    state: str = Field(..., description="Current state (CLOSED, OPEN, HALF_OPEN)")
    failure_count: int = Field(..., description="Current failure count")
    last_failure: Optional[float] = Field(None, description="Last failure timestamp")
    success_threshold: int = Field(..., description="Success threshold for recovery")


class BatchProcessingRequest(BaseModel):
    """Request model for batch processing"""
    jobs: List[ResumeOptimizationRequest] = Field(..., description="List of optimization jobs")
    priority: Optional[str] = Field("normal", description="Processing priority")
    callback_url: Optional[str] = Field(None, description="Callback URL for completion notification")


class BatchProcessingResponse(BaseModel):
    """Response model for batch processing"""
    success: bool = Field(..., description="Whether batch was accepted")
    batch_id: str = Field(..., description="Batch identifier")
    job_count: int = Field(..., description="Number of jobs in batch")
    estimated_completion: Optional[str] = Field(None, description="Estimated completion time")
    workflow_ids: List[str] = Field(default_factory=list, description="Individual workflow IDs")


class UserUsageResponse(BaseModel):
    """Response model for user usage statistics"""
    user_id: str = Field(..., description="User identifier")
    total_workflows: int = Field(..., description="Total workflows processed")
    successful_workflows: int = Field(..., description="Successfully completed workflows")
    failed_workflows: int = Field(..., description="Failed workflows")
    total_processing_time: float = Field(..., description="Total processing time in seconds")
    average_quality_score: Optional[float] = Field(None, description="Average quality score")
    last_activity: Optional[datetime] = Field(None, description="Last activity timestamp")
    subscription_tier: str = Field(..., description="User subscription tier")
    usage_limits: Dict[str, Any] = Field(default_factory=dict, description="Usage limits and current usage")


class ErrorLogResponse(BaseModel):
    """Response model for error logs"""
    error_id: str = Field(..., description="Error identifier")
    workflow_id: Optional[str] = Field(None, description="Associated workflow ID")
    agent_name: str = Field(..., description="Agent that generated the error")
    error_type: str = Field(..., description="Error type/category")
    error_message: str = Field(..., description="Error message")
    severity: str = Field(..., description="Error severity level")
    timestamp: datetime = Field(..., description="Error timestamp")
    resolved: bool = Field(default=False, description="Whether error has been resolved")


class PerformanceMetricResponse(BaseModel):
    """Response model for performance metrics"""
    metric_name: str = Field(..., description="Metric name")
    metric_value: float = Field(..., description="Metric value")
    timestamp: datetime = Field(..., description="Metric timestamp")
    workflow_id: Optional[str] = Field(None, description="Associated workflow ID")
    agent_name: Optional[str] = Field(None, description="Associated agent name")
    percentile_95: Optional[float] = Field(None, description="95th percentile value")
    percentile_99: Optional[float] = Field(None, description="99th percentile value")


class AlertResponse(BaseModel):
    """Response model for system alerts"""
    alert_id: str = Field(..., description="Alert identifier")
    alert_type: str = Field(..., description="Alert type")
    severity: str = Field(..., description="Alert severity")
    message: str = Field(..., description="Alert message")
    timestamp: datetime = Field(..., description="Alert timestamp")
    resolved: bool = Field(default=False, description="Whether alert has been resolved")
    affected_components: List[str] = Field(default_factory=list, description="Affected system components")


# Configuration and settings models
class APIConfiguration(BaseModel):
    """API configuration settings"""
    rate_limit_per_minute: int = Field(default=60, description="API rate limit per minute")
    max_file_size_mb: int = Field(default=5, description="Maximum file size in MB")
    supported_file_types: List[str] = Field(default=["pdf", "docx", "txt"], description="Supported file types")
    cache_ttl_seconds: int = Field(default=3600, description="Cache TTL in seconds")
    enable_analytics: bool = Field(default=True, description="Enable analytics collection")
    enable_monitoring: bool = Field(default=True, description="Enable performance monitoring")


class DatabaseHealthResponse(BaseModel):
    """Response model for database health"""
    connected: bool = Field(..., description="Database connection status")
    response_time_ms: float = Field(..., description="Database response time in milliseconds")
    active_connections: int = Field(..., description="Number of active connections")
    connection_pool_size: int = Field(..., description="Connection pool size")
    last_backup: Optional[datetime] = Field(None, description="Last backup timestamp")
    storage_usage_percent: Optional[float] = Field(None, description="Storage usage percentage")
