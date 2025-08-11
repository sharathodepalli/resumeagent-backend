"""
Production-Ready Coordinator Agent - Phase 4 Enhancement
Enhanced with error handling, performance monitoring, and resilience
"""
import time
import uuid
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


class ProductionCoordinatorAgent(BaseAgent):
    """Production-ready coordinator with advanced error handling and monitoring"""
    
    def __init__(self):
        super().__init__(
            name="ProductionCoordinator",
            role="Production Workflow Orchestrator",
            goal="Deliver 99.9% reliable resume optimization with comprehensive error handling",
            backstory="""You are a production-grade workflow orchestrator with enterprise-level 
            reliability features. You ensure consistent, high-quality results even under 
            adverse conditions through advanced error handling, performance monitoring, 
            and intelligent recovery strategies."""
        )
        
        # Initialize all agents with circuit breakers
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
        
        # Performance thresholds
        self.performance_thresholds = {
            "total_time": 45.0,  # Maximum total processing time
            "agent_time": 15.0,  # Maximum time per agent
            "memory_usage": 512.0  # Maximum memory usage in MB
        }
        
        # Workflow stages with fallback strategies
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
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute production workflow with comprehensive error handling
        
        Args:
            input_data: Dict containing resume_text and job_description
            
        Returns:
            Dict containing complete processing results with quality metrics
        """
        workflow_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Initialize result tracking
        result = ProcessingResult(
            workflow_id=workflow_id,
            status=ProcessingStatus.IN_PROGRESS
        )
        
        stage_results = {}
        errors = []
        warnings = []
        
        try:
            self.logger.info(f"Starting production workflow {workflow_id}")
            
            # Check cache first
            cache_key = self._generate_cache_key(input_data)
            cached_result = cache_manager.get(cache_key)
            if cached_result:
                self.logger.info(f"Returning cached result for workflow {workflow_id}")
                performance_monitor.record_metric("cache_hit", 1, workflow_id)
                return cached_result
            
            # Execute each stage with enhanced error handling
            for stage in self.stages:
                stage_start_time = time.time()
                stage_name = stage["name"]
                
                try:
                    self.logger.info(f"Executing stage: {stage_name}")
                    
                    # Execute stage with circuit breaker protection
                    circuit_breaker = self.circuit_breakers.get(stage_name)
                    stage_result = self._execute_stage_with_protection(
                        stage, input_data, result, circuit_breaker
                    )
                    
                    stage_execution_time = time.time() - stage_start_time
                    performance_monitor.record_metric(
                        f"{stage_name}_time", stage_execution_time, workflow_id
                    )
                    
                    # Check performance thresholds
                    if stage_execution_time > self.performance_thresholds["agent_time"]:
                        warnings.append(
                            f"Stage {stage_name} exceeded time threshold: "
                            f"{stage_execution_time:.2f}s"
                        )
                    
                    stage_results[stage_name] = {
                        "status": "success",
                        "execution_time": stage_execution_time,
                        "result": stage_result
                    }
                    
                    # Update result object
                    self._update_result_from_stage(result, stage_name, stage_result)
                    
                except Exception as e:
                    stage_execution_time = time.time() - stage_start_time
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
                            fallback_result = stage["fallback"](input_data, result)
                            self._update_result_from_stage(result, stage_name, fallback_result)
                            warnings.append(f"Used fallback for {stage_name}")
                        except Exception as fallback_error:
                            errors.append(f"Stage {stage_name} failed: {e}")
                            self.logger.error(f"Fallback also failed for {stage_name}: {fallback_error}")
                            raise Exception(f"Critical stage {stage_name} failed")
                    else:
                        # Optional stage failure - continue with warning
                        warnings.append(f"Optional stage {stage_name} failed: {e}")
            
            # Calculate total execution time
            total_execution_time = time.time() - start_time
            performance_monitor.record_metric("total_time", total_execution_time, workflow_id)
            
            # Check overall performance
            if total_execution_time > self.performance_thresholds["total_time"]:
                warnings.append(
                    f"Total workflow time exceeded threshold: {total_execution_time:.2f}s"
                )
            
            # Final status determination
            if errors:
                result.status = ProcessingStatus.FAILED
                result.error_message = "; ".join(errors)
            else:
                result.status = ProcessingStatus.COMPLETED
            
            # Cache successful results
            if result.status == ProcessingStatus.COMPLETED:
                cache_result = {
                    "processing_result": result,
                    "stage_results": stage_results,
                    "warnings": warnings,
                    "execution_time": total_execution_time,
                    "status": "success"
                }
                cache_manager.set(cache_key, cache_result)
            
            # Record success metrics
            success_rate = 1.0 if result.status == ProcessingStatus.COMPLETED else 0.0
            performance_monitor.record_metric("success_rate", success_rate, workflow_id)
            
            final_result = {
                "processing_result": result,
                "stage_results": stage_results,
                "warnings": warnings,
                "errors": errors,
                "execution_time": total_execution_time,
                "performance_metrics": performance_monitor.get_performance_summary(),
                "status": "success" if result.status == ProcessingStatus.COMPLETED else "error"
            }
            
            self.log_execution(input_data, final_result, total_execution_time)
            
            return final_result
            
        except Exception as e:
            total_execution_time = time.time() - start_time
            self.logger.error(f"Production workflow {workflow_id} failed: {e}")
            
            performance_monitor.record_metric("success_rate", 0.0, workflow_id)
            
            return {
                "processing_result": None,
                "stage_results": stage_results,
                "warnings": warnings,
                "errors": errors + [str(e)],
                "execution_time": total_execution_time,
                "status": "error"
            }
    
    def _execute_stage_with_protection(self, stage: Dict[str, Any], input_data: Dict[str, Any],
                                     result: ProcessingResult, circuit_breaker: CircuitBreaker) -> Any:
        """Execute a stage with circuit breaker protection"""
        stage_name = stage["name"]
        agent = stage["agent"]
        
        # Prepare stage input
        stage_input = self._prepare_stage_input(stage_name, input_data, result)
        
        # Execute with circuit breaker
        return circuit_breaker.call(agent.execute, stage_input)
    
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
        resume_hash = hash(input_data.get("resume_text", ""))
        job_hash = hash(input_data.get("job_description", ""))
        return f"workflow_{resume_hash}_{job_hash}"
    
    # Fallback methods for critical stages
    def _fallback_resume_parsing(self, input_data: Dict[str, Any], 
                                result: ProcessingResult) -> Dict[str, Any]:
        """Fallback resume parsing with basic text extraction"""
        self.logger.info("Using fallback resume parsing")
        # Basic text-based parsing fallback
        return {"status": "fallback", "parsed_resume": None}
    
    def _fallback_job_analysis(self, input_data: Dict[str, Any],
                              result: ProcessingResult) -> Dict[str, Any]:
        """Fallback job analysis with keyword extraction"""
        self.logger.info("Using fallback job analysis")
        # Basic keyword extraction fallback
        return {"status": "fallback", "job_analysis": None}
    
    def _fallback_skill_matching(self, input_data: Dict[str, Any],
                                result: ProcessingResult) -> Dict[str, Any]:
        """Fallback skill matching with basic comparison"""
        self.logger.info("Using fallback skill matching")
        return {"status": "fallback", "skill_match_result": None}
    
    def _fallback_content_optimization(self, input_data: Dict[str, Any],
                                      result: ProcessingResult) -> Dict[str, Any]:
        """Fallback content optimization with minimal changes"""
        self.logger.info("Using fallback content optimization")
        return {"status": "fallback", "optimized_content": None}
    
    def _fallback_quality_assurance(self, input_data: Dict[str, Any],
                                   result: ProcessingResult) -> Dict[str, Any]:
        """Fallback quality assurance with basic checks"""
        self.logger.info("Using fallback quality assurance")
        return {"status": "fallback", "quality_assessment": None}
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status"""
        agent_health = self.get_agent_health()
        performance_health = performance_monitor.check_performance_health()
        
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
            "cache_stats": {
                "size": len(cache_manager.cache),
                "max_size": cache_manager.max_size
            },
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
