"""
Database-Integrated Production Coordinator Agent
Enhanced with Supabase persistence and analytics
"""
import time
import uuid
import hashlib
from typing import Dict, Any, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from agents.resume_parser import ResumeParserAgent
from agents.job_analyst import JobAnalystAgent
from agents.skill_matcher import SkillMatcherAgent
from agents.content_optimizer import ContentOptimizerAgent
from agents.quality_assurance import QualityAssuranceAgent
from models.schemas import ProcessingResult, ProcessingStatus
from utils.production_utils import (
    error_handler, performance_monitor, cache_manager, CircuitBreaker
)
from database.operations import db_ops
from database.models import (
    WorkflowRecord, GeneratedDocument, PerformanceMetric, ErrorLog
)


class DatabaseIntegratedCoordinator(BaseAgent):
    """Production coordinator with Supabase database integration"""
    
    def __init__(self):
        super().__init__(
            name="DatabaseCoordinator",
            role="Database-Integrated Workflow Orchestrator",
            goal="Deliver 99.9% reliable resume optimization with comprehensive data persistence",
            backstory="""You are an enterprise-grade workflow orchestrator with full 
            database integration. You persist all workflow data, enable analytics, 
            and provide comprehensive audit trails while maintaining high performance 
            and reliability."""
        )
        
        # Initialize all agents
        self.resume_parser = ResumeParserAgent()
        self.job_analyst = JobAnalystAgent()
        self.skill_matcher = SkillMatcherAgent()
        self.content_optimizer = ContentOptimizerAgent()
        self.quality_assurance = QualityAssuranceAgent()
        
        # Circuit breakers for each agent
        self.circuit_breakers = {
            "resume_parser": CircuitBreaker(failure_threshold=3, recovery_timeout=30),
            "job_analyst": CircuitBreaker(failure_threshold=3, recovery_timeout=30),
            "skill_matcher": CircuitBreaker(failure_threshold=5, recovery_timeout=60),
            "content_optimizer": CircuitBreaker(failure_threshold=3, recovery_timeout=45),
            "quality_assurance": CircuitBreaker(failure_threshold=5, recovery_timeout=60)
        }
        
        # Workflow stages
        self.stages = [
            {
                "name": "resume_parsing",
                "agent": self.resume_parser,
                "required": True,
                "fallback": self._fallback_resume_parsing
            },
            {
                "name": "job_analysis",
                "agent": self.job_analyst,
                "required": True,
                "fallback": self._fallback_job_analysis
            },
            {
                "name": "skill_matching",
                "agent": self.skill_matcher,
                "required": False,
                "fallback": self._fallback_skill_matching
            },
            {
                "name": "content_optimization",
                "agent": self.content_optimizer,
                "required": False,
                "fallback": self._fallback_content_optimization
            },
            {
                "name": "quality_assurance",
                "agent": self.quality_assurance,
                "required": False,
                "fallback": self._fallback_quality_assurance
            }
        ]
    
    async def execute(self, input_data: Dict[str, Any], user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute workflow with database persistence
        
        Args:
            input_data: Dict containing resume_text and job_description
            user_id: Optional user ID for tracking
            
        Returns:
            Dict containing complete processing results with database persistence
        """
        workflow_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Check cache first using database
        cache_key = self._generate_cache_key(input_data)
        cached_result = await db_ops.get_cache_entry(cache_key)
        if cached_result:
            self.logger.info(f"Returning cached result for workflow {workflow_id}")
            await self._record_performance_metric("cache_hit", 1.0, workflow_id)
            return cached_result
        
        try:
            # Create workflow record in database
            workflow_data = {
                "workflow_id": workflow_id,
                "job_description": input_data.get("job_description", ""),
                "resume_text": input_data.get("resume_text", ""),
                "resume_filename": input_data.get("resume_filename"),
                "job_title": self._extract_job_title(input_data.get("job_description", "")),
                "company_name": self._extract_company_name(input_data.get("job_description", ""))
            }
            
            workflow_record = await db_ops.create_workflow_record(workflow_data, user_id)
            self.logger.info(f"Created workflow record: {workflow_id}")
            
            # Update status to in progress
            await db_ops.update_workflow_status(workflow_id, "in_progress")
            
            # Initialize result tracking
            result = ProcessingResult(
                workflow_id=workflow_id,
                status=ProcessingStatus.IN_PROGRESS
            )
            
            stage_results = {}
            errors = []
            warnings = []
            
            # Execute each stage with database persistence
            for stage in self.stages:
                stage_start_time = time.time()
                stage_name = stage["name"]
                
                try:
                    self.logger.info(f"Executing stage: {stage_name}")
                    
                    # Execute stage with circuit breaker protection
                    circuit_breaker = self.circuit_breakers.get(stage_name)
                    stage_result = await self._execute_stage_with_protection(
                        stage, input_data, result, circuit_breaker
                    )
                    
                    stage_execution_time = time.time() - stage_start_time
                    
                    # Record performance metric in database
                    await self._record_performance_metric(
                        f"{stage_name}_time", stage_execution_time, workflow_id, stage_name
                    )
                    
                    stage_results[stage_name] = {
                        "status": "success",
                        "execution_time": stage_execution_time,
                        "result": stage_result
                    }
                    
                    # Update result object
                    self._update_result_from_stage(result, stage_name, stage_result)
                    
                    # Save intermediate results to database
                    await self._save_stage_results(workflow_id, stage_name, stage_result)
                    
                except Exception as e:
                    stage_execution_time = time.time() - stage_start_time
                    
                    # Log error to database
                    await self._log_error_to_database(
                        workflow_id, stage_name, e, input_data
                    )
                    
                    error_info = error_handler.handle_agent_error(stage_name, e, input_data)
                    
                    stage_results[stage_name] = {
                        "status": "error",
                        "execution_time": stage_execution_time,
                        "error": error_info
                    }
                    
                    if stage["required"]:
                        # Try fallback for required stages
                        try:
                            self.logger.info(f"Attempting fallback for required stage: {stage_name}")
                            fallback_result = await stage["fallback"](input_data, result)
                            self._update_result_from_stage(result, stage_name, fallback_result)
                            await self._save_stage_results(workflow_id, stage_name, fallback_result)
                            warnings.append(f"Used fallback for {stage_name}")
                        except Exception as fallback_error:
                            errors.append(f"Stage {stage_name} failed: {e}")
                            self.logger.error(f"Fallback also failed for {stage_name}: {fallback_error}")
                            await db_ops.update_workflow_status(
                                workflow_id, "failed", f"Critical stage {stage_name} failed"
                            )
                            raise Exception(f"Critical stage {stage_name} failed")
                    else:
                        # Optional stage failure - continue with warning
                        warnings.append(f"Optional stage {stage_name} failed: {e}")
            
            # Calculate total execution time
            total_execution_time = time.time() - start_time
            await self._record_performance_metric("total_time", total_execution_time, workflow_id)
            
            # Determine final status
            if errors:
                result.status = ProcessingStatus.FAILED
                result.error_message = "; ".join(errors)
                await db_ops.update_workflow_status(workflow_id, "failed", result.error_message)
            else:
                result.status = ProcessingStatus.COMPLETED
                await db_ops.update_workflow_status(workflow_id, "completed")
                
                # Save generated documents to database
                await self._save_generated_documents(workflow_id, result)
                
                # Cache successful results in database
                final_result = {
                    "processing_result": result,
                    "stage_results": stage_results,
                    "warnings": warnings,
                    "execution_time": total_execution_time,
                    "status": "success"
                }
                await db_ops.set_cache_entry(cache_key, final_result, ttl=3600)
            
            # Save final results to database
            await db_ops.save_workflow_results(workflow_id, {
                "processing_time": total_execution_time,
                "overall_score": getattr(result, 'overall_score', None),
                "parsed_resume": result.parsed_resume.__dict__ if result.parsed_resume else None,
                "job_analysis": result.job_analysis.__dict__ if result.job_analysis else None,
                "skill_analysis": result.skill_match.__dict__ if result.skill_match else None,
                "optimized_content": result.optimized_content.__dict__ if result.optimized_content else None,
                "quality_assessment": result.quality_assessment.__dict__ if result.quality_assessment else None
            })
            
            # Record success metrics
            success_rate = 1.0 if result.status == ProcessingStatus.COMPLETED else 0.0
            await self._record_performance_metric("success_rate", success_rate, workflow_id)
            
            # Update user usage if user_id provided
            if user_id:
                db_ops.update_user_usage(user_id)
            
            final_result = {
                "processing_result": result,
                "stage_results": stage_results,
                "warnings": warnings,
                "errors": errors,
                "execution_time": total_execution_time,
                "workflow_id": workflow_id,
                "status": "success" if result.status == ProcessingStatus.COMPLETED else "error"
            }
            
            self.log_execution(input_data, final_result, total_execution_time)
            
            return final_result
            
        except Exception as e:
            total_execution_time = time.time() - start_time
            self.logger.error(f"Database workflow {workflow_id} failed: {e}")
            
            # Log critical error to database
            await self._log_error_to_database(workflow_id, "coordinator", e, input_data)
            await db_ops.update_workflow_status(workflow_id, "failed", str(e))
            await self._record_performance_metric("success_rate", 0.0, workflow_id)
            
            return {
                "processing_result": None,
                "stage_results": {},
                "warnings": [],
                "errors": [str(e)],
                "execution_time": total_execution_time,
                "workflow_id": workflow_id,
                "status": "error"
            }
    
    async def _execute_stage_with_protection(self, stage: Dict[str, Any], input_data: Dict[str, Any],
                                           result: ProcessingResult, circuit_breaker: CircuitBreaker) -> Any:
        """Execute a stage with circuit breaker protection"""
        stage_name = stage["name"]
        agent = stage["agent"]
        
        # Prepare stage input
        stage_input = self._prepare_stage_input(stage_name, input_data, result)
        
        # Execute with circuit breaker
        return circuit_breaker.call(agent.execute, stage_input)
    
    async def _save_stage_results(self, workflow_id: str, stage_name: str, stage_result: Any):
        """Save stage results to database"""
        try:
            results = {}
            
            if stage_name == "resume_parsing" and stage_result.get("status") == "success":
                results["parsed_resume"] = stage_result.get("parsed_resume").__dict__ if stage_result.get("parsed_resume") else None
            elif stage_name == "job_analysis" and stage_result.get("status") == "success":
                results["job_analysis"] = stage_result.get("job_analysis").__dict__ if stage_result.get("job_analysis") else None
            elif stage_name == "skill_matching" and stage_result.get("status") == "success":
                results["skill_analysis"] = stage_result.get("skill_match_result").__dict__ if stage_result.get("skill_match_result") else None
            elif stage_name == "content_optimization" and stage_result.get("status") == "success":
                results["optimized_content"] = stage_result.get("optimized_content").__dict__ if stage_result.get("optimized_content") else None
            elif stage_name == "quality_assurance" and stage_result.get("status") == "success":
                results["quality_assessment"] = stage_result.get("quality_assessment").__dict__ if stage_result.get("quality_assessment") else None
                results["overall_score"] = stage_result.get("overall_score")
            
            if results:
                await db_ops.save_workflow_results(workflow_id, results)
                
        except Exception as e:
            self.logger.error(f"Error saving stage results: {e}")
    
    async def _save_generated_documents(self, workflow_id: str, result: ProcessingResult):
        """Save generated documents to database"""
        try:
            if result.cover_letter:
                doc = GeneratedDocument(
                    workflow_id=workflow_id,
                    document_type="cover_letter",
                    content=result.cover_letter.content,
                    personalization_score=result.cover_letter.personalization_score,
                    keywords_included=result.cover_letter.keywords_included
                )
                await db_ops.save_generated_document(doc)
            
            if result.linkedin_message:
                doc = GeneratedDocument(
                    workflow_id=workflow_id,
                    document_type="linkedin_message",
                    content=result.linkedin_message.content,
                    personalization_score=result.linkedin_message.personalization_score
                )
                await db_ops.save_generated_document(doc)
                
        except Exception as e:
            self.logger.error(f"Error saving generated documents: {e}")
    
    async def _record_performance_metric(self, metric_name: str, value: float, 
                                       workflow_id: str, agent_name: Optional[str] = None):
        """Record performance metric to database"""
        try:
            metric = PerformanceMetric(
                metric_name=metric_name,
                metric_value=value,
                workflow_id=workflow_id,
                agent_name=agent_name
            )
            await db_ops.record_performance_metric(metric)
        except Exception as e:
            self.logger.error(f"Error recording performance metric: {e}")
    
    async def _log_error_to_database(self, workflow_id: str, agent_name: str, 
                                   error: Exception, input_data: Dict[str, Any]):
        """Log error to database"""
        try:
            error_log = ErrorLog(
                workflow_id=workflow_id,
                agent_name=agent_name,
                error_type=type(error).__name__,
                error_message=str(error),
                error_severity=self._assess_error_severity(error),
                input_data_hash=self._generate_hash(str(input_data))
            )
            await db_ops.log_error(error_log)
        except Exception as e:
            self.logger.error(f"Error logging to database: {e}")
    
    def _assess_error_severity(self, error: Exception) -> str:
        """Assess error severity"""
        if isinstance(error, (ConnectionError, TimeoutError)):
            return "high"
        elif isinstance(error, (ValueError, KeyError)):
            return "medium"
        elif isinstance(error, MemoryError):
            return "critical"
        else:
            return "low"
    
    def _prepare_stage_input(self, stage_name: str, input_data: Dict[str, Any],
                           result: ProcessingResult) -> Dict[str, Any]:
        """Prepare input data for a specific stage"""
        base_input = input_data.copy()
        
        if stage_name == "resume_parsing":
            return {"resume_text": input_data.get("resume_text", "")}
        elif stage_name == "job_analysis":
            return {"job_description": input_data.get("job_description", "")}
        elif stage_name == "skill_matching":
            base_input.update({
                "parsed_resume": result.parsed_resume,
                "job_analysis": result.job_analysis
            })
        elif stage_name == "content_optimization":
            base_input.update({
                "parsed_resume": result.parsed_resume,
                "job_analysis": result.job_analysis,
                "skill_analysis": result.skill_match
            })
        elif stage_name == "quality_assurance":
            base_input.update({
                "parsed_resume": result.parsed_resume,
                "job_analysis": result.job_analysis,
                "skill_analysis": result.skill_match,
                "optimized_content": result.optimized_content
            })
        
        return base_input
    
    def _update_result_from_stage(self, result: ProcessingResult, stage_name: str, stage_result: Any):
        """Update the result object with stage output"""
        if stage_name == "resume_parsing" and stage_result.get("status") == "success":
            result.parsed_resume = stage_result.get("parsed_resume")
        elif stage_name == "job_analysis" and stage_result.get("status") == "success":
            result.job_analysis = stage_result.get("job_analysis")
        elif stage_name == "skill_matching" and stage_result.get("status") == "success":
            result.skill_match = stage_result.get("skill_match_result")
        elif stage_name == "content_optimization" and stage_result.get("status") == "success":
            result.optimized_content = stage_result.get("optimized_content")
            result.cover_letter = stage_result.get("cover_letter")
            result.linkedin_message = stage_result.get("linkedin_message")
        elif stage_name == "quality_assurance" and stage_result.get("status") == "success":
            result.quality_assessment = stage_result.get("quality_assessment")
            result.overall_score = stage_result.get("overall_score")
    
    def _generate_cache_key(self, input_data: Dict[str, Any]) -> str:
        """Generate cache key from input data"""
        resume_hash = self._generate_hash(input_data.get("resume_text", ""))
        job_hash = self._generate_hash(input_data.get("job_description", ""))
        return f"workflow_{resume_hash}_{job_hash}"
    
    def _generate_hash(self, text: str) -> str:
        """Generate SHA-256 hash of text"""
        return hashlib.sha256(text.encode()).hexdigest()
    
    def _extract_job_title(self, job_description: str) -> Optional[str]:
        """Extract job title from job description"""
        # Simple extraction - could be enhanced with NLP
        lines = job_description.split('\n')
        for line in lines[:3]:  # Check first 3 lines
            if any(word in line.lower() for word in ['position', 'role', 'job', 'title']):
                return line.strip()[:100]  # Limit length
        return None
    
    def _extract_company_name(self, job_description: str) -> Optional[str]:
        """Extract company name from job description"""
        # Simple extraction - could be enhanced with NLP
        lines = job_description.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            if any(word in line.lower() for word in ['company', 'corporation', 'inc', 'ltd']):
                return line.strip()[:100]  # Limit length
        return None
    
    # Fallback methods (simplified for database integration)
    async def _fallback_resume_parsing(self, input_data: Dict[str, Any], 
                                     result: ProcessingResult) -> Dict[str, Any]:
        """Fallback resume parsing"""
        self.logger.info("Using fallback resume parsing")
        return {"status": "fallback", "parsed_resume": None}
    
    async def _fallback_job_analysis(self, input_data: Dict[str, Any],
                                   result: ProcessingResult) -> Dict[str, Any]:
        """Fallback job analysis"""
        self.logger.info("Using fallback job analysis")
        return {"status": "fallback", "job_analysis": None}
    
    async def _fallback_skill_matching(self, input_data: Dict[str, Any],
                                     result: ProcessingResult) -> Dict[str, Any]:
        """Fallback skill matching"""
        self.logger.info("Using fallback skill matching")
        return {"status": "fallback", "skill_match_result": None}
    
    async def _fallback_content_optimization(self, input_data: Dict[str, Any],
                                           result: ProcessingResult) -> Dict[str, Any]:
        """Fallback content optimization"""
        self.logger.info("Using fallback content optimization")
        return {"status": "fallback", "optimized_content": None}
    
    async def _fallback_quality_assurance(self, input_data: Dict[str, Any],
                                        result: ProcessingResult) -> Dict[str, Any]:
        """Fallback quality assurance"""
        self.logger.info("Using fallback quality assurance")
        return {"status": "fallback", "quality_assessment": None}
    
    async def get_workflow_analytics(self, user_id: Optional[str] = None, days: int = 30) -> Dict[str, Any]:
        """Get workflow analytics from database"""
        try:
            return await db_ops.get_workflow_analytics(user_id, days)
        except Exception as e:
            self.logger.error(f"Error getting analytics: {e}")
            return {}
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status with database metrics"""
        try:
            # Get basic health status
            agent_health = self.get_agent_health()
            performance_health = performance_monitor.check_performance_health()
            
            # Get database analytics
            analytics = await db_ops.get_workflow_analytics(days=1)  # Last 24 hours
            
            circuit_breaker_status = {}
            for name, cb in self.circuit_breakers.items():
                circuit_breaker_status[name] = {
                    "state": cb.state,
                    "failure_count": cb.failure_count,
                    "last_failure": cb.last_failure_time
                }
            
            return {
                "overall_status": "healthy" if agent_health and performance_health["status"] == "healthy" else "degraded",
                "agents": agent_health,
                "performance": performance_health,
                "circuit_breakers": circuit_breaker_status,
                "database_analytics": analytics,
                "timestamp": time.time()
            }
        except Exception as e:
            self.logger.error(f"Error getting health status: {e}")
            return {
                "overall_status": "unhealthy",
                "error": str(e),
                "timestamp": time.time()
            }
    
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
                self.logger.warning(f"Agent {agent_name} health check failed: {e}")
                health_status[agent_name] = False
        
        return health_status
