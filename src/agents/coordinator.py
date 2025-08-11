"""
Coordinator Agent - Orchestrates the entire workflow
"""
from typing import Dict, Any, Optional
import time
import logging

from .base_agent import BaseAgent
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .resume_parser import ResumeParserAgent
from .job_analyst import JobAnalystAgent
from .skill_matcher import SkillMatcherAgent
from .content_optimizer import ContentOptimizerAgent
from .quality_assurance import QualityAssuranceAgent
from models.schemas import ProcessingResult, ProcessingStatus


class CoordinatorAgent(BaseAgent):
    """Agent responsible for coordinating the entire resume optimization workflow"""
    
    def __init__(self):
        super().__init__(
            name="Coordinator",
            role="Workflow Orchestrator",
            goal="Orchestrate end-to-end resume optimization with 95%+ success rate",
            backstory="""You are an expert workflow coordinator with deep understanding 
            of recruitment processes and resume optimization. You ensure all agents work 
            together seamlessly to deliver the best possible results."""
        )
        
        # Initialize all agents
        self.resume_parser = ResumeParserAgent()
        self.job_analyst = JobAnalystAgent()
        self.skill_matcher = SkillMatcherAgent()
        self.content_optimizer = ContentOptimizerAgent()
        self.quality_assurance = QualityAssuranceAgent()
        
        # Workflow stages
        self.stages = [
            "resume_parsing",
            "job_analysis", 
            "skill_matching",
            "content_optimization",
            "quality_assurance"
        ]
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate the complete resume optimization workflow
        
        Args:
            input_data: Dict containing 'resume_text', 'job_description', and optional 'user_profile'
            
        Returns:
            Dict containing complete processing results
        """
        start_time = time.time()
        request_id = input_data.get("request_id", "unknown")
        
        # Initialize result tracking
        result = ProcessingResult(
            request_id=request_id,
            status=ProcessingStatus.PROCESSING
        )
        
        try:
            self.logger.info(f"Starting workflow coordination for request {request_id}")
            
            # Stage 1: Resume Parsing
            self.logger.info("Stage 1: Resume Parsing")
            parsing_result = self._execute_stage(
                self.resume_parser, 
                {"resume_text": input_data.get("resume_text", "")},
                "resume_parsing"
            )
            
            if parsing_result["status"] != "success":
                raise Exception(f"Resume parsing failed: {parsing_result.get('error', 'Unknown error')}")
            
            result.parsed_resume = parsing_result["parsed_resume"]
            
            # Stage 2: Job Analysis
            self.logger.info("Stage 2: Job Analysis")
            analysis_result = self._execute_stage(
                self.job_analyst,
                {"job_description": input_data.get("job_description", "")},
                "job_analysis"
            )
            
            if analysis_result["status"] != "success":
                raise Exception(f"Job analysis failed: {analysis_result.get('error', 'Unknown error')}")
            
            result.job_analysis = analysis_result["job_analysis"]
            
            # Stage 3: Skill Matching
            self.logger.info("Stage 3: Skill Matching")
            matching_result = self._execute_stage(
                self.skill_matcher,
                {
                    "parsed_resume": result.parsed_resume,
                    "job_analysis": result.job_analysis
                },
                "skill_matching"
            )
            
            if matching_result["status"] != "success":
                self.logger.warning(f"Skill matching failed: {matching_result.get('error', 'Unknown error')}")
                # Continue with partial results
            else:
                result.skill_match = matching_result["skill_match_result"]
            
            # TODO: Stage 4 & 5 will be implemented in Phase 3
            # Stage 4: Content Optimization
            self.logger.info("Stage 4: Content Optimization")
            optimization_result = self._execute_stage(
                self.content_optimizer,
                {
                    "parsed_resume": result.parsed_resume,
                    "job_analysis": result.job_analysis,
                    "skill_analysis": result.skill_match if hasattr(result, 'skill_match') else None
                },
                "content_optimization"
            )
            
            if optimization_result["status"] != "success":
                self.logger.warning(f"Content optimization failed: {optimization_result.get('error', 'Unknown error')}")
                # Continue with partial results
            else:
                result.optimized_content = optimization_result.get("optimized_content")
                result.cover_letter = optimization_result.get("cover_letter")
                result.linkedin_message = optimization_result.get("linkedin_message")
            
            # Stage 5: Quality Assurance
            self.logger.info("Stage 5: Quality Assurance")
            qa_result = self._execute_stage(
                self.quality_assurance,
                {
                    "parsed_resume": result.parsed_resume,
                    "job_analysis": result.job_analysis,
                    "skill_analysis": result.skill_match if hasattr(result, 'skill_match') else None,
                    "optimized_content": result.optimized_content if hasattr(result, 'optimized_content') else None
                },
                "quality_assurance"
            )
            
            if qa_result["status"] != "success":
                self.logger.warning(f"Quality assurance failed: {qa_result.get('error', 'Unknown error')}")
                # Continue with partial results
            else:
                result.quality_assessment = qa_result.get("quality_assessment")
                result.overall_score = qa_result.get("overall_score", 0.0)
            
            execution_time = time.time() - start_time
            result.processing_time = execution_time
            result.status = ProcessingStatus.COMPLETED
            
            self.logger.info(f"Workflow completed successfully in {execution_time:.2f}s")
            
            return {
                "processing_result": result,
                "status": "success",
                "execution_time": execution_time
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            result.processing_time = execution_time
            result.status = ProcessingStatus.FAILED
            result.error_message = str(e)
            
            self.logger.error(f"Workflow failed: {e}")
            
            return {
                "processing_result": result,
                "status": "error",
                "error": str(e),
                "execution_time": execution_time
            }
    
    def _execute_stage(self, agent: BaseAgent, input_data: Dict[str, Any], 
                      stage_name: str) -> Dict[str, Any]:
        """
        Execute a single processing stage with error handling
        
        Args:
            agent: The agent to execute
            input_data: Input data for the agent
            stage_name: Name of the current stage
            
        Returns:
            Dict containing stage results
        """
        try:
            self.logger.info(f"Executing stage: {stage_name}")
            start_time = time.time()
            
            result = agent.execute(input_data)
            
            execution_time = time.time() - start_time
            self.logger.info(f"Stage {stage_name} completed in {execution_time:.2f}s")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Stage {stage_name} failed: {e}")
            return {
                "status": "error",
                "error": str(e),
                "stage": stage_name
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data for the complete workflow"""
        required_fields = ["resume_text", "job_description"]
        
        for field in required_fields:
            if field not in input_data or not input_data[field].strip():
                self.logger.error(f"Missing or empty required field: {field}")
                return False
        
        # Check minimum content length
        if len(input_data["resume_text"].strip()) < 100:
            self.logger.error("Resume text too short")
            return False
        
        if len(input_data["job_description"].strip()) < 50:
            self.logger.error("Job description too short")
            return False
        
        return True
    
    def get_workflow_status(self, request_id: str) -> Dict[str, Any]:
        """Get the current status of a workflow (placeholder for now)"""
        # This would typically query a database or cache
        # For now, return a placeholder
        return {
            "request_id": request_id,
            "status": "unknown",
            "message": "Status tracking not yet implemented"
        }
    
    def estimate_processing_time(self, input_data: Dict[str, Any]) -> float:
        """Estimate processing time based on input complexity"""
        base_time = 5.0  # Base 5 seconds
        
        # Add time based on content length
        resume_length = len(input_data.get("resume_text", ""))
        job_desc_length = len(input_data.get("job_description", ""))
        
        # Roughly 1 second per 1000 characters
        content_time = (resume_length + job_desc_length) / 1000
        
        estimated_time = base_time + content_time
        
        # Cap at 30 seconds for reasonable user experience
        return min(estimated_time, 30.0)
    
    def get_agent_health(self) -> Dict[str, bool]:
        """Check health status of all agents"""
        health_status = {}
        
        agents = {
            "resume_parser": self.resume_parser,
            "job_analyst": self.job_analyst,
            "skill_matcher": self.skill_matcher,
            "content_optimizer": self.content_optimizer,
            "quality_assurance": self.quality_assurance
        }
        
        for agent_name, agent in agents.items():
            try:
                # Simple health check - try to access agent properties
                _ = agent.name
                _ = agent.role
                health_status[agent_name] = True
            except Exception as e:
                self.logger.error(f"Agent {agent_name} health check failed: {e}")
                health_status[agent_name] = False
        
        return health_status
