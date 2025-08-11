"""
Enhanced Production Main Application
Full Supabase Integration with User Management and Analytics
"""
import asyncio
import os
import time
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Dict, Any
import uvicorn
from contextlib import asynccontextmanager
import logging
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.database_coordinator import DatabaseIntegratedCoordinator
from models.api_models import (
    ResumeOptimizationRequest, ResumeOptimizationResponse,
    HealthResponse, AnalyticsResponse, UserProfileResponse, WorkflowHistoryResponse
)
from utils.production_utils import setup_logging, performance_monitor
from utils.file_utils import extract_text_from_file
from database.operations import db_ops
from database.models import UserProfile

# Setup logging
logger = setup_logging("production_main")

# Security
security = HTTPBearer()


class ApplicationState:
    """Application state manager with database connection"""
    def __init__(self):
        self.coordinator = None
        self.startup_time = None
        self.db_connected = False
    
    async def initialize(self):
        """Initialize application with database connection"""
        try:
            self.startup_time = time.time()
            
            # Initialize database connection
            logger.info("Initializing database connection...")
            self.db_connected = await db_ops.test_connection()
            
            if not self.db_connected:
                logger.warning("Database connection failed - running in limited mode")
            else:
                logger.info("Database connection successful")
            
            # Initialize coordinator
            logger.info("Initializing database-integrated coordinator...")
            self.coordinator = DatabaseIntegratedCoordinator()
            
            # Initialize performance monitoring
            performance_monitor.start_monitoring()
            
            logger.info("Application initialized successfully")
            
        except Exception as e:
            logger.error(f"Application initialization failed: {e}")
            raise e
    
    async def cleanup(self):
        """Cleanup application resources"""
        try:
            logger.info("Cleaning up application resources...")
            performance_monitor.stop_monitoring()
            await db_ops.close_connections()
            logger.info("Application cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

# Global application state
app_state = ApplicationState()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    await app_state.initialize()
    yield
    # Shutdown
    await app_state.cleanup()

# Create FastAPI app
app = FastAPI(
    title="SmartResume Agent System",
    description="AI-powered resume optimization with database persistence and analytics",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency: Get current user
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Optional[str]:
    """Extract user ID from authorization token"""
    try:
        # In production, implement proper JWT validation
        # For now, use a simple token-based approach
        token = credentials.credentials
        
        # Simple validation - in production use proper JWT library
        if token and len(token) > 10:
            # Extract user ID from token (simplified)
            return token[:36] if len(token) >= 36 else token
        return None
    except Exception as e:
        logger.warning(f"Error extracting user from token: {e}")
        return None

# Root endpoint
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "SmartResume Agent System with Database Integration",
        "version": "2.0.0",
        "status": "active",
        "database_connected": str(app_state.db_connected)
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Comprehensive health check with database status"""
    try:
        if not app_state.coordinator:
            return HealthResponse(
                status="unhealthy",
                message="Coordinator not initialized",
                timestamp=time.time(),
                uptime=0
            )
        
        # Get comprehensive health status
        health_status = await app_state.coordinator.get_health_status()
        
        uptime = time.time() - app_state.startup_time if app_state.startup_time else 0
        
        return HealthResponse(
            status=health_status.get("overall_status", "unknown"),
            message="Health check completed",
            timestamp=health_status.get("timestamp", time.time()),
            uptime=uptime,
            details=health_status
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            message=f"Health check error: {str(e)}",
            timestamp=time.time(),
            uptime=0
        )

@app.post("/optimize-resume", response_model=ResumeOptimizationResponse)
async def optimize_resume(
    request: ResumeOptimizationRequest,
    current_user: Optional[str] = Depends(get_current_user)
):
    """
    Optimize resume with full database persistence and analytics
    """
    start_time = time.time()
    
    try:
        if not app_state.coordinator:
            raise HTTPException(status_code=503, detail="Service not available")
        
        # Prepare input data
        input_data = {
            "resume_text": request.resume_text,
            "job_description": request.job_description,
            "resume_filename": getattr(request, 'resume_filename', None)
        }
        
        # Execute workflow with database persistence
        result = await app_state.coordinator.execute(input_data, current_user)
        
        processing_time = time.time() - start_time
        
        # Create response
        response = ResumeOptimizationResponse(
            success=result["status"] == "success",
            message="Resume optimization completed successfully" if result["status"] == "success" else "Optimization completed with errors",
            workflow_id=result["workflow_id"],
            execution_time=result["execution_time"],
            processing_result=result["processing_result"],
            stage_results=result["stage_results"],
            warnings=result["warnings"],
            errors=result["errors"]
        )
        
        return response
        
    except Exception as e:
        processing_time = time.time() - start_time
        logger.error(f"Resume optimization failed: {e}")
        
        return ResumeOptimizationResponse(
            success=False,
            message=f"Optimization failed: {str(e)}",
            workflow_id=None,
            execution_time=processing_time,
            processing_result=None,
            stage_results={},
            warnings=[],
            errors=[str(e)]
        )

@app.post("/upload-resume", response_model=ResumeOptimizationResponse)
async def upload_and_optimize_resume(
    job_description: str = Form(...),
    resume_file: UploadFile = File(...),
    current_user: Optional[str] = Depends(get_current_user)
):
    """
    Upload resume file and optimize with job description
    """
    start_time = time.time()
    
    try:
        if not app_state.coordinator:
            raise HTTPException(status_code=503, detail="Service not available")
        
        # Extract text from uploaded file
        file_content = await resume_file.read()
        resume_text = extract_text_from_file(file_content, resume_file.filename)
        
        if not resume_text:
            raise HTTPException(status_code=400, detail="Could not extract text from resume file")
        
        # Prepare input data
        input_data = {
            "resume_text": resume_text,
            "job_description": job_description,
            "resume_filename": resume_file.filename
        }
        
        # Execute workflow
        result = await app_state.coordinator.execute(input_data, current_user)
        
        processing_time = time.time() - start_time
        
        response = ResumeOptimizationResponse(
            success=result["status"] == "success",
            message="File upload and optimization completed successfully" if result["status"] == "success" else "Upload and optimization completed with errors",
            workflow_id=result["workflow_id"],
            execution_time=result["execution_time"],
            processing_result=result["processing_result"],
            stage_results=result["stage_results"],
            warnings=result["warnings"],
            errors=result["errors"]
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        processing_time = time.time() - start_time
        logger.error(f"File upload and optimization failed: {e}")
        
        return ResumeOptimizationResponse(
            success=False,
            message=f"Upload and optimization failed: {str(e)}",
            workflow_id=None,
            execution_time=processing_time,
            processing_result=None,
            stage_results={},
            warnings=[],
            errors=[str(e)]
        )

@app.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    days: int = 30,
    current_user: Optional[str] = Depends(get_current_user)
):
    """
    Get workflow analytics from database
    """
    try:
        if not app_state.coordinator:
            raise HTTPException(status_code=503, detail="Service not available")
        
        # Get analytics data
        analytics = await app_state.coordinator.get_workflow_analytics(current_user, days)
        
        return AnalyticsResponse(
            success=True,
            data=analytics,
            period_days=days,
            user_id=current_user
        )
        
    except Exception as e:
        logger.error(f"Analytics request failed: {e}")
        return AnalyticsResponse(
            success=False,
            data={},
            error=str(e),
            period_days=days,
            user_id=current_user
        )

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": time.time()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "timestamp": time.time()
        }
    )

# Run application
if __name__ == "__main__":
    # Load environment variables
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    log_level = os.getenv("LOG_LEVEL", "info")
    
    logger.info(f"Starting SmartResume Agent System on {host}:{port}")
    
    uvicorn.run(
        "production_main:app",
        host=host,
        port=port,
        log_level=log_level,
        reload=False,  # Set to False in production
        workers=1  # Adjust based on your needs
    )
        
        logger.info(f"Started workflow {workflow_id} for file: {resume_file.filename}")
        
        return {
            "workflow_id": workflow_id,
            "status": "accepted",
            "message": "Resume upload successful. Processing started.",
            "estimated_completion_time": "2-3 minutes"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed for workflow {workflow_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status/{workflow_id}")
async def get_status(workflow_id: str):
    """Get processing status for a workflow"""
    try:
        if workflow_id not in processing_results:
            raise HTTPException(status_code=404, detail="Workflow not found")
        
        result = processing_results[workflow_id]
        
        # Calculate progress based on completion
        progress = 0.0
        if result.parsed_resume:
            progress += 20.0
        if result.job_analysis:
            progress += 20.0
        if result.skill_match:
            progress += 20.0
        if result.optimized_content:
            progress += 20.0
        if result.quality_assessment:
            progress += 20.0
        
        return {
            "workflow_id": workflow_id,
            "status": result.status.value,
            "progress_percentage": progress,
            "result": result,
            "created_at": result.created_at,
            "completed_at": result.completed_at
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{workflow_id}/{document_type}")
async def download_document(workflow_id: str, document_type: str):
    """Download generated documents (resume, cover_letter, linkedin_message)"""
    try:
        if workflow_id not in processing_results:
            raise HTTPException(status_code=404, detail="Workflow not found")
        
        result = processing_results[workflow_id]
        
        if result.status != ProcessingStatus.COMPLETED:
            raise HTTPException(status_code=400, detail="Processing not completed")
        
        if document_type == "resume":
            if not result.optimized_content:
                raise HTTPException(status_code=404, detail="Optimized resume not available")
            
            # Generate resume content
            content = f"""
{result.optimized_content.optimized_summary}

EXPERIENCE
{chr(10).join([f"{exp.company} - {exp.position} ({exp.start_date} - {exp.end_date})" + chr(10) + chr(10).join(exp.description) for exp in result.optimized_content.optimized_experience])}

SKILLS
{chr(10).join([f"{cat.category}: {', '.join(cat.skills)}" for cat in result.optimized_content.optimized_skills])}
            """
            
            return Response(
                content=content,
                media_type="text/plain",
                headers={"Content-Disposition": f"attachment; filename=optimized_resume_{workflow_id}.txt"}
            )
            
        elif document_type == "cover_letter":
            if not result.cover_letter:
                raise HTTPException(status_code=404, detail="Cover letter not available")
            
            return Response(
                content=result.cover_letter.content,
                media_type="text/plain",
                headers={"Content-Disposition": f"attachment; filename=cover_letter_{workflow_id}.txt"}
            )
            
        elif document_type == "linkedin_message":
            if not result.linkedin_message:
                raise HTTPException(status_code=404, detail="LinkedIn message not available")
            
            return Response(
                content=result.linkedin_message.content,
                media_type="text/plain",
                headers={"Content-Disposition": f"attachment; filename=linkedin_message_{workflow_id}.txt"}
            )
            
        else:
            raise HTTPException(status_code=400, detail="Invalid document type")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/quality-report/{workflow_id}")
async def get_quality_report(workflow_id: str):
    """Get detailed quality assessment report"""
    try:
        if workflow_id not in processing_results:
            raise HTTPException(status_code=404, detail="Workflow not found")
        
        result = processing_results[workflow_id]
        
        if not result.quality_assessment:
            raise HTTPException(status_code=404, detail="Quality assessment not available")
        
        return {
            "workflow_id": workflow_id,
            "quality_assessment": result.quality_assessment,
            "overall_score": result.overall_score,
            "status": "success"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting quality report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        health_status = coordinator.get_health_status()
        
        return {
            "status": health_status["overall_status"],
            "timestamp": time.time(),
            "version": "2.0.0",
            "environment": settings.environment,
            "agents": health_status["agents"],
            "performance": health_status["performance"],
            "circuit_breakers": health_status["circuit_breakers"],
            "cache": health_status["cache_stats"],
            "active_workflows": len(processing_results)
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "timestamp": time.time(),
            "error": str(e)
        }


@app.get("/metrics")
async def get_metrics():
    """Get performance metrics (for monitoring systems)"""
    try:
        if settings.environment == "production":
            # In production, this endpoint should be protected
            # Add authentication/authorization here
            pass
        
        return {
            "performance_summary": performance_monitor.get_performance_summary(),
            "health_check": performance_monitor.check_performance_health(),
            "cache_stats": {
                "size": len(cache_manager.cache),
                "max_size": cache_manager.max_size,
                "hit_rate": "calculated from metrics"  # Would need to implement
            },
            "active_workflows": len(processing_results),
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/test-workflow")
async def test_workflow():
    """Test endpoint for system validation"""
    if settings.environment == "production":
        raise HTTPException(status_code=404, detail="Not found")
    
    try:
        test_data = {
            "resume_text": """
            John Doe
            Software Engineer
            john.doe@email.com
            
            Experience:
            - Developed software applications
            - Worked on team projects
            """,
            "job_description": """
            Senior Software Engineer position requiring Python, JavaScript, 
            and experience with web development frameworks.
            """
        }
        
        result = coordinator.execute(test_data)
        
        return {
            "test_status": "success" if result["status"] == "success" else "failed",
            "execution_time": result["execution_time"],
            "details": result
        }
        
    except Exception as e:
        logger.error(f"Test workflow failed: {e}")
        return {
            "test_status": "failed",
            "error": str(e)
        }


if __name__ == "__main__":
    # Production server configuration
    uvicorn.run(
        "production_main:app",
        host="0.0.0.0",
        port=8000,
        workers=1,  # Single worker for this implementation
        log_level="info",
        access_log=True,
        use_colors=False,
        server_header=False,
        date_header=False
    )
