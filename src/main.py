"""
Main application entry point for SmartResume Agent System
"""
import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import tempfile
import os
from typing import Optional
import uuid
import time

from config import settings
from models.schemas import (
    ProcessingResult, ProcessingStatus, ResumeUploadRequest
)
from agents.coordinator import CoordinatorAgent
from utils.document_processor import DocumentProcessor
import logging

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="SmartResume Agent System",
    description="AI-powered resume optimization platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize coordinator (manages all agents)
coordinator = CoordinatorAgent()

# In-memory storage for demo (Phase 1)
processing_results = {}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SmartResume Agent System API",
        "version": "1.0.0",
        "status": "running",
        "available_endpoints": [
            "/docs",
            "/upload-resume",
            "/status/{request_id}",
            "/health"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    agent_health = coordinator.get_agent_health()
    
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "agents": agent_health,
        "all_agents_healthy": all(agent_health.values())
    }


@app.post("/upload-resume")
async def upload_resume(
    resume_file: UploadFile = File(...),
    job_description: str = Form(...)
):
    """
    Upload resume and job description for processing (Phase 2: Full workflow)
    """
    try:
        # Validate file
        if not resume_file.filename:
            raise HTTPException(status_code=400, detail="No file uploaded")
        
        # Check file type
        file_extension = resume_file.filename.split('.')[-1].lower()
        if file_extension not in settings.allowed_file_types_list:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed: {settings.allowed_file_types}"
            )
        
        # Check file size
        content = await resume_file.read()
        if len(content) > settings.max_file_size:
            raise HTTPException(
                status_code=400, 
                detail=f"File too large. Maximum size: {settings.max_file_size} bytes"
            )
        
        # Generate request ID
        request_id = str(uuid.uuid4())
        
        # Save temporary file
        temp_file_path = DocumentProcessor.save_temp_file(content, resume_file.filename)
        
        try:
            # Extract text from resume
            resume_text = DocumentProcessor.extract_text_from_file(temp_file_path)
            
            # Validate input
            workflow_input = {
                "request_id": request_id,
                "resume_text": resume_text,
                "job_description": job_description
            }
            
            if not coordinator.validate_input(workflow_input):
                raise HTTPException(status_code=400, detail="Invalid input data")
            
            # Execute complete workflow
            workflow_result = coordinator.execute(workflow_input)
            
            if workflow_result["status"] == "success":
                result = workflow_result["processing_result"]
                # Store result
                processing_results[request_id] = result
                
                return {
                    "request_id": request_id,
                    "status": result.status,
                    "message": "Resume processed successfully",
                    "processing_time": result.processing_time,
                    "summary": {
                        "parsing_confidence": result.parsed_resume.parsing_confidence if result.parsed_resume else 0.0,
                        "job_analysis_confidence": result.job_analysis.analysis_confidence if result.job_analysis else 0.0,
                        "skill_match_score": result.skill_match.overall_match_score if result.skill_match else 0.0
                    }
                }
            else:
                result = workflow_result["processing_result"]
                processing_results[request_id] = result
                
                return {
                    "request_id": request_id,
                    "status": result.status,
                    "message": "Processing failed",
                    "error": result.error_message,
                    "processing_time": result.processing_time
                }
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.warning(f"Failed to delete temporary file: {e}")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Resume upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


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
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/results/{request_id}")
async def delete_processing_result(request_id: str):
    """Delete processing result"""
    if request_id not in processing_results:
        raise HTTPException(status_code=404, detail="Request ID not found")
    
    del processing_results[request_id]
    return {"message": "Processing result deleted successfully"}


@app.get("/test-workflow")
async def test_workflow():
    """Test endpoint for complete workflow (development only)"""
    if not settings.debug:
        raise HTTPException(status_code=404, detail="Endpoint not available in production")
    
    # Test with sample data
    sample_resume = """
    John Doe
    Software Engineer
    john.doe@email.com
    (555) 123-4567
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5 years in web development and machine learning.
    
    EXPERIENCE
    Senior Software Engineer | Tech Corp | 2021 - Present
    - Developed scalable web applications using Python and React
    - Led a team of 3 junior developers
    - Implemented CI/CD pipelines reducing deployment time by 50%
    
    Software Engineer | StartupXYZ | 2019 - 2021
    - Built RESTful APIs using Django and PostgreSQL
    - Collaborated with cross-functional teams on product development
    
    EDUCATION
    Bachelor of Science in Computer Science | University of Tech | 2015 - 2019
    GPA: 3.8/4.0
    
    SKILLS
    Programming Languages: Python, JavaScript, Java
    Frameworks: Django, React, Flask
    Databases: PostgreSQL, MongoDB
    Tools: Docker, Git, AWS
    """
    
    sample_job_description = """
    Senior Python Developer
    
    We are looking for an experienced Python developer to join our team.
    
    Required Skills:
    - 3+ years Python development experience
    - Experience with Django or Flask
    - Knowledge of PostgreSQL
    - Experience with REST APIs
    - Git version control
    
    Preferred Skills:
    - React.js experience
    - AWS cloud experience
    - Docker containerization
    - CI/CD pipeline experience
    
    Responsibilities:
    - Develop and maintain web applications
    - Design and implement REST APIs
    - Collaborate with frontend developers
    - Write unit tests and documentation
    """
    
    try:
        workflow_input = {
            "request_id": "test-workflow",
            "resume_text": sample_resume,
            "job_description": sample_job_description
        }
        
        result = coordinator.execute(workflow_input)
        
        return {
            "test_status": "success" if result["status"] == "success" else "failed",
            "workflow_result": result
        }
    except Exception as e:
        logger.error(f"Workflow test failed: {e}")
        return {
            "test_status": "failed",
            "error": str(e)
        }


def start_server():
    """Start the development server"""
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )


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
        
    except Exception as e:
        logger.error(f"Error getting quality report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    start_server()
