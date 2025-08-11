"""
Database Operations for Supabase Integration
"""
import hashlib
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import uuid

from .supabase_config import get_supabase_client, get_admin_client
from .models import (
    UserProfile, WorkflowRecord, GeneratedDocument, 
    PerformanceMetric, ErrorLog, CacheEntry
)

logger = logging.getLogger(__name__)


class DatabaseOperations:
    """Database operations for SmartResume system"""
    
    def __init__(self):
        self.client = get_supabase_client()
        self.admin_client = get_admin_client()
    
    # User Operations
    async def create_or_get_user(self, email: str, full_name: Optional[str] = None) -> UserProfile:
        """Create or get user profile"""
        try:
            # Try to get existing user
            response = self.client.table("user_profiles").select("*").eq("email", email).execute()
            
            if response.data:
                user_data = response.data[0]
                # Update last login
                self.client.table("user_profiles").update({
                    "last_login": datetime.now().isoformat()
                }).eq("id", user_data["id"]).execute()
                
                return UserProfile(**user_data)
            else:
                # Create new user
                user_data = {
                    "email": email,
                    "full_name": full_name,
                    "created_at": datetime.now().isoformat(),
                    "last_login": datetime.now().isoformat()
                }
                
                response = self.client.table("user_profiles").insert(user_data).execute()
                return UserProfile(**response.data[0])
                
        except Exception as e:
            logger.error(f"Error creating/getting user: {e}")
            raise
    
    def update_user_usage(self, user_id: str):
        """Increment user usage count"""
        try:
            self.client.table("user_profiles").update({
                "usage_count": "usage_count + 1"
            }).eq("id", user_id).execute()
        except Exception as e:
            logger.error(f"Error updating user usage: {e}")
    
    # Workflow Operations
    async def create_workflow_record(self, workflow_data: Dict[str, Any], user_id: Optional[str] = None) -> WorkflowRecord:
        """Create a new workflow record"""
        try:
            # Generate hashes for caching
            job_hash = self._generate_hash(workflow_data.get("job_description", ""))
            resume_hash = self._generate_hash(workflow_data.get("resume_text", ""))
            
            record_data = {
                "workflow_id": workflow_data["workflow_id"],
                "user_id": user_id,
                "status": "pending",
                "job_title": workflow_data.get("job_title"),
                "company_name": workflow_data.get("company_name"),
                "resume_filename": workflow_data.get("resume_filename"),
                "job_description_hash": job_hash,
                "resume_text_hash": resume_hash,
                "created_at": datetime.now().isoformat()
            }
            
            response = self.admin_client.table("workflow_records").insert(record_data).execute()
            return WorkflowRecord(**response.data[0])
            
        except Exception as e:
            logger.error(f"Error creating workflow record: {e}")
            raise
    
    async def update_workflow_status(self, workflow_id: str, status: str, 
                                   error_message: Optional[str] = None):
        """Update workflow status"""
        try:
            update_data = {
                "status": status,
                "updated_at": datetime.now().isoformat()
            }
            
            if status == "completed":
                update_data["completed_at"] = datetime.now().isoformat()
            
            if error_message:
                update_data["error_message"] = error_message
            
            self.admin_client.table("workflow_records").update(update_data).eq(
                "workflow_id", workflow_id
            ).execute()
            
        except Exception as e:
            logger.error(f"Error updating workflow status: {e}")
    
    async def save_workflow_results(self, workflow_id: str, results: Dict[str, Any]):
        """Save workflow processing results"""
        try:
            update_data = {
                "updated_at": datetime.now().isoformat()
            }
            
            # Save each result type if present
            if "parsed_resume" in results:
                update_data["parsed_resume"] = results["parsed_resume"]
            
            if "job_analysis" in results:
                update_data["job_analysis"] = results["job_analysis"]
            
            if "skill_analysis" in results:
                update_data["skill_analysis"] = results["skill_analysis"]
            
            if "optimized_content" in results:
                update_data["optimized_content"] = results["optimized_content"]
            
            if "quality_assessment" in results:
                update_data["quality_assessment"] = results["quality_assessment"]
            
            if "overall_score" in results:
                update_data["overall_score"] = results["overall_score"]
            
            if "processing_time" in results:
                update_data["processing_time"] = results["processing_time"]
            
            self.admin_client.table("workflow_records").update(update_data).eq(
                "workflow_id", workflow_id
            ).execute()
            
        except Exception as e:
            logger.error(f"Error saving workflow results: {e}")
    
    async def get_workflow_record(self, workflow_id: str) -> Optional[WorkflowRecord]:
        """Get workflow record by ID"""
        try:
            response = self.admin_client.table("workflow_records").select("*").eq(
                "workflow_id", workflow_id
            ).execute()
            
            if response.data:
                return WorkflowRecord(**response.data[0])
            return None
            
        except Exception as e:
            logger.error(f"Error getting workflow record: {e}")
            return None
    
    # Document Operations
    async def save_generated_document(self, document: GeneratedDocument) -> str:
        """Save generated document"""
        try:
            document_data = {
                "workflow_id": document.workflow_id,
                "document_type": document.document_type,
                "content": document.content,
                "filename": document.filename,
                "file_path": document.file_path,
                "personalization_score": document.personalization_score,
                "keywords_included": document.keywords_included,
                "created_at": datetime.now().isoformat()
            }
            
            response = self.admin_client.table("generated_documents").insert(document_data).execute()
            return response.data[0]["id"]
            
        except Exception as e:
            logger.error(f"Error saving generated document: {e}")
            raise
    
    async def get_generated_documents(self, workflow_id: str) -> List[GeneratedDocument]:
        """Get all generated documents for a workflow"""
        try:
            response = self.admin_client.table("generated_documents").select("*").eq(
                "workflow_id", workflow_id
            ).execute()
            
            return [GeneratedDocument(**doc) for doc in response.data]
            
        except Exception as e:
            logger.error(f"Error getting generated documents: {e}")
            return []
    
    # Performance Metrics Operations
    async def record_performance_metric(self, metric: PerformanceMetric):
        """Record a performance metric"""
        try:
            metric_data = {
                "metric_name": metric.metric_name,
                "metric_value": metric.metric_value,
                "context": metric.context,
                "workflow_id": metric.workflow_id,
                "agent_name": metric.agent_name,
                "timestamp": datetime.now().isoformat()
            }
            
            self.admin_client.table("performance_metrics").insert(metric_data).execute()
            
        except Exception as e:
            logger.error(f"Error recording performance metric: {e}")
    
    async def get_performance_metrics(self, hours: int = 24) -> List[PerformanceMetric]:
        """Get performance metrics for the last N hours"""
        try:
            since = datetime.now() - timedelta(hours=hours)
            
            response = self.admin_client.table("performance_metrics").select("*").gte(
                "timestamp", since.isoformat()
            ).execute()
            
            return [PerformanceMetric(**metric) for metric in response.data]
            
        except Exception as e:
            logger.error(f"Error getting performance metrics: {e}")
            return []
    
    # Error Logging Operations
    async def log_error(self, error_log: ErrorLog):
        """Log an error to the database"""
        try:
            error_data = {
                "workflow_id": error_log.workflow_id,
                "agent_name": error_log.agent_name,
                "error_type": error_log.error_type,
                "error_message": error_log.error_message,
                "error_severity": error_log.error_severity,
                "stack_trace": error_log.stack_trace,
                "input_data_hash": error_log.input_data_hash,
                "recovery_strategy": error_log.recovery_strategy,
                "timestamp": datetime.now().isoformat()
            }
            
            self.admin_client.table("error_logs").insert(error_data).execute()
            
        except Exception as e:
            logger.error(f"Error logging error: {e}")
    
    # Cache Operations
    async def get_cache_entry(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Get cache entry by key"""
        try:
            response = self.admin_client.table("cache_entries").select("*").eq(
                "cache_key", cache_key
            ).execute()
            
            if response.data:
                entry = response.data[0]
                created_at = datetime.fromisoformat(entry["created_at"].replace("Z", "+00:00"))
                
                # Check if expired
                if datetime.now().timestamp() - created_at.timestamp() > entry["ttl"]:
                    # Delete expired entry
                    self.admin_client.table("cache_entries").delete().eq(
                        "cache_key", cache_key
                    ).execute()
                    return None
                
                # Update access info
                self.admin_client.table("cache_entries").update({
                    "accessed_at": datetime.now().isoformat(),
                    "access_count": entry["access_count"] + 1
                }).eq("cache_key", cache_key).execute()
                
                return entry["cache_value"]
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting cache entry: {e}")
            return None
    
    async def set_cache_entry(self, cache_key: str, cache_value: Dict[str, Any], ttl: int = 3600):
        """Set cache entry"""
        try:
            cache_data = {
                "cache_key": cache_key,
                "cache_value": cache_value,
                "ttl": ttl,
                "created_at": datetime.now().isoformat(),
                "accessed_at": datetime.now().isoformat()
            }
            
            # Use upsert to handle key conflicts
            self.admin_client.table("cache_entries").upsert(cache_data).execute()
            
        except Exception as e:
            logger.error(f"Error setting cache entry: {e}")
    
    async def cleanup_expired_cache(self):
        """Clean up expired cache entries"""
        try:
            self.admin_client.rpc("cleanup_expired_cache").execute()
        except Exception as e:
            logger.error(f"Error cleaning up cache: {e}")
    
    # Analytics Operations
    async def get_workflow_analytics(self, user_id: Optional[str] = None, days: int = 30) -> Dict[str, Any]:
        """Get workflow analytics"""
        try:
            since = datetime.now() - timedelta(days=days)
            
            query = self.admin_client.table("workflow_records").select("*").gte(
                "created_at", since.isoformat()
            )
            
            if user_id:
                query = query.eq("user_id", user_id)
            
            response = query.execute()
            
            workflows = response.data
            total_workflows = len(workflows)
            completed_workflows = len([w for w in workflows if w["status"] == "completed"])
            failed_workflows = len([w for w in workflows if w["status"] == "failed"])
            
            avg_processing_time = 0
            if completed_workflows > 0:
                processing_times = [w["processing_time"] for w in workflows 
                                  if w["processing_time"] is not None]
                if processing_times:
                    avg_processing_time = sum(processing_times) / len(processing_times)
            
            avg_quality_score = 0
            if completed_workflows > 0:
                quality_scores = [w["overall_score"] for w in workflows 
                                if w["overall_score"] is not None]
                if quality_scores:
                    avg_quality_score = sum(quality_scores) / len(quality_scores)
            
            return {
                "total_workflows": total_workflows,
                "completed_workflows": completed_workflows,
                "failed_workflows": failed_workflows,
                "success_rate": completed_workflows / total_workflows if total_workflows > 0 else 0,
                "average_processing_time": avg_processing_time,
                "average_quality_score": avg_quality_score,
                "period_days": days
            }
            
        except Exception as e:
            logger.error(f"Error getting workflow analytics: {e}")
            return {}
    
    def _generate_hash(self, text: str) -> str:
        """Generate SHA-256 hash of text"""
        return hashlib.sha256(text.encode()).hexdigest()


# Global instance - lazy initialization
_db_ops = None

def get_db_operations() -> DatabaseOperations:
    """Get global database operations instance"""
    global _db_ops
    if _db_ops is None:
        _db_ops = DatabaseOperations()
    return _db_ops
