"""
Skill Matcher Agent - Performs multi-dimensional skill compatibility analysis
"""
import json
from typing import Dict, Any, List, Set
import time
from collections import defaultdict

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .base_agent import BaseAgent
from models.schemas import (
    ParsedResume, JobAnalysis, SkillMatch, SkillMatchResult, Skill, JobRequirement
)


class SkillMatcherAgent(BaseAgent):
    """Agent responsible for matching user skills with job requirements"""
    
    def __init__(self):
        super().__init__(
            name="SkillMatcher",
            role="Expert Skill Compatibility Analyst",
            goal="Perform comprehensive skill matching with 88%+ accuracy",
            backstory="""You are an expert in skill assessment and job-candidate 
            matching. You have deep knowledge of how different technologies relate 
            to each other and can identify transferable skills. Your expertise 
            helps candidates understand their fit for positions and identify 
            skill gaps."""
        )
        
        # Skill similarity mapping for better matching
        self.skill_synonyms = {
            "javascript": ["js", "es6", "ecmascript", "node.js", "nodejs"],
            "python": ["py", "python3"],
            "react": ["reactjs", "react.js"],
            "angular": ["angularjs", "angular.js"],
            "vue": ["vuejs", "vue.js"],
            "aws": ["amazon web services", "amazon aws"],
            "gcp": ["google cloud", "google cloud platform"],
            "azure": ["microsoft azure"],
            "sql": ["mysql", "postgresql", "sqlite", "t-sql"],
            "nosql": ["mongodb", "cassandra", "dynamodb"],
            "ci/cd": ["continuous integration", "continuous deployment", "devops"],
            "rest": ["rest api", "restful", "restful api"],
            "agile": ["scrum", "kanban", "agile methodology"],
            "machine learning": ["ml", "artificial intelligence", "ai"],
            "data science": ["data analysis", "data analytics", "statistics"],
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform skill matching between resume and job requirements
        
        Args:
            input_data: Dict containing 'parsed_resume' and 'job_analysis' keys
            
        Returns:
            Dict containing skill match results and metadata
        """
        start_time = time.time()
        
        try:
            if not self.validate_input(input_data):
                raise ValueError("Invalid input data")
            
            parsed_resume = input_data.get("parsed_resume")
            job_analysis = input_data.get("job_analysis")
            
            # Extract skills from resume and job
            user_skills = self._extract_user_skills(parsed_resume)
            job_required_skills = self._normalize_skills(job_analysis.required_skills)
            job_preferred_skills = self._normalize_skills(job_analysis.preferred_skills)
            
            # Perform skill matching
            skill_matches = self._match_skills(
                user_skills, job_required_skills, job_preferred_skills
            )
            
            # Calculate overall match score
            overall_score = self._calculate_overall_score(skill_matches)
            
            # Identify skill gaps and recommendations
            missing_critical = self._find_missing_critical_skills(
                skill_matches, job_required_skills
            )
            missing_preferred = self._find_missing_preferred_skills(
                skill_matches, job_preferred_skills
            )
            additional_skills = self._find_additional_skills(
                user_skills, job_required_skills + job_preferred_skills
            )
            recommendations = self._generate_recommendations(
                missing_critical, missing_preferred, skill_matches
            )
            
            # Create skill match result
            skill_match_result = SkillMatchResult(
                overall_match_score=overall_score,
                matched_skills=skill_matches,
                missing_critical_skills=missing_critical,
                missing_preferred_skills=missing_preferred,
                additional_skills=additional_skills,
                recommendations=recommendations
            )
            
            execution_time = time.time() - start_time
            
            result = {
                "skill_match_result": skill_match_result,
                "overall_match_score": overall_score,
                "execution_time": execution_time,
                "status": "success"
            }
            
            self.log_execution(input_data, result, execution_time)
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Skill matching failed: {e}")
            return {
                "skill_match_result": None,
                "overall_match_score": 0.0,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e)
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input contains required data"""
        return (
            "parsed_resume" in input_data and 
            "job_analysis" in input_data and
            input_data["parsed_resume"] is not None and
            input_data["job_analysis"] is not None
        )
    
    def _extract_user_skills(self, parsed_resume: ParsedResume) -> Set[str]:
        """Extract and normalize all skills from user's resume"""
        skills = set()
        
        # Extract from skill sections
        for skill_category in parsed_resume.skills:
            for skill in skill_category.skills:
                skills.add(skill.lower().strip())
        
        # Extract from experience descriptions
        for experience in parsed_resume.experience:
            for description in experience.description:
                extracted = self._extract_skills_from_text(description)
                skills.update(extracted)
        
        # Extract from project technologies
        for project in parsed_resume.projects:
            for tech in project.technologies:
                skills.add(tech.lower().strip())
        
        # Extract from certifications (they often contain skill names)
        for cert in parsed_resume.certifications:
            extracted = self._extract_skills_from_text(cert)
            skills.update(extracted)
        
        return self._normalize_skills(list(skills))
    
    def _extract_skills_from_text(self, text: str) -> Set[str]:
        """Extract technical skills from text using pattern matching"""
        skills = set()
        text_lower = text.lower()
        
        # Common technical skill patterns
        common_skills = [
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust',
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'express',
            'sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'git', 'linux', 'bash', 'rest', 'graphql', 'microservices',
            'agile', 'scrum', 'devops', 'ci/cd', 'terraform', 'ansible'
        ]
        
        for skill in common_skills:
            if skill in text_lower:
                skills.add(skill)
        
        return skills
    
    def _normalize_skills(self, skills: List[str]) -> Set[str]:
        """Normalize skills by handling synonyms and variations"""
        normalized = set()
        
        for skill in skills:
            skill_lower = skill.lower().strip()
            normalized.add(skill_lower)
            
            # Add synonyms
            for main_skill, synonyms in self.skill_synonyms.items():
                if skill_lower in synonyms or skill_lower == main_skill:
                    normalized.add(main_skill)
                    normalized.update(synonyms)
        
        return normalized
    
    def _match_skills(self, user_skills: Set[str], required_skills: Set[str], 
                     preferred_skills: Set[str]) -> List[SkillMatch]:
        """Match user skills against job requirements"""
        skill_matches = []
        all_job_skills = required_skills.union(preferred_skills)
        
        # Create matches for all job skills
        for skill in all_job_skills:
            is_required = skill in required_skills
            is_preferred = skill in preferred_skills
            user_has = skill in user_skills
            
            # Calculate match score
            if user_has:
                if is_required:
                    match_score = 1.0
                elif is_preferred:
                    match_score = 0.8
                else:
                    match_score = 0.6
            else:
                match_score = 0.0
            
            # Determine importance
            if is_required:
                importance = "required"
            elif is_preferred:
                importance = "preferred"
            else:
                importance = "nice-to-have"
            
            # Generate gap analysis if skill is missing
            gap_analysis = None
            if not user_has and is_required:
                gap_analysis = self._generate_gap_analysis(skill)
            
            skill_match = SkillMatch(
                skill=skill,
                user_has=user_has,
                job_requires=is_required,
                importance=importance,
                match_score=match_score,
                gap_analysis=gap_analysis
            )
            
            skill_matches.append(skill_match)
        
        # Also check for transferable skills
        transferable_matches = self._find_transferable_skills(
            user_skills, required_skills, preferred_skills
        )
        skill_matches.extend(transferable_matches)
        
        return skill_matches
    
    def _generate_gap_analysis(self, missing_skill: str) -> str:
        """Generate gap analysis for missing skills using LLM"""
        prompt = f"""
        Provide a brief gap analysis for the missing skill "{missing_skill}".
        Include learning difficulty, time to acquire, and importance for the role.
        Keep it concise (1-2 sentences).
        
        Return only the analysis text, no formatting.
        """
        
        try:
            response = self.llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            self.logger.warning(f"Failed to generate gap analysis for {missing_skill}: {e}")
            return f"Consider learning {missing_skill} to meet job requirements."
    
    def _find_transferable_skills(self, user_skills: Set[str], 
                                required_skills: Set[str], 
                                preferred_skills: Set[str]) -> List[SkillMatch]:
        """Find transferable skills using LLM analysis"""
        prompt = f"""
        Analyze transferable skills between user skills and job requirements.
        
        User has these skills: {list(user_skills)[:20]}
        Job requires: {list(required_skills)[:15]}
        Job prefers: {list(preferred_skills)[:10]}
        
        Identify skills the user has that are transferable or related to job requirements.
        Return a JSON array of objects with:
        - user_skill: The skill user has
        - job_skill: The related job requirement
        - transferability: Score from 0.1 to 0.9
        - explanation: Brief explanation of the relationship
        
        Return only the JSON array, no other text. Limit to top 5 transferable skills.
        """
        
        transferable_matches = []
        
        try:
            response = self.llm.invoke(prompt)
            transferable_data = json.loads(response.content)
            
            for item in transferable_data:
                if isinstance(item, dict):
                    skill_match = SkillMatch(
                        skill=item.get("job_skill", ""),
                        user_has=True,  # User has transferable skill
                        job_requires=item.get("job_skill") in required_skills,
                        importance="transferable",
                        match_score=item.get("transferability", 0.5),
                        gap_analysis=f"Transferable from {item.get('user_skill', '')}: {item.get('explanation', '')}"
                    )
                    transferable_matches.append(skill_match)
        
        except Exception as e:
            self.logger.warning(f"Failed to find transferable skills: {e}")
        
        return transferable_matches
    
    def _calculate_overall_score(self, skill_matches: List[SkillMatch]) -> float:
        """Calculate overall skill match score"""
        if not skill_matches:
            return 0.0
        
        total_weight = 0.0
        weighted_score = 0.0
        
        for match in skill_matches:
            # Weight required skills more heavily
            if match.importance == "required":
                weight = 3.0
            elif match.importance == "preferred":
                weight = 2.0
            elif match.importance == "transferable":
                weight = 1.5
            else:
                weight = 1.0
            
            total_weight += weight
            weighted_score += match.match_score * weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0
    
    def _find_missing_critical_skills(self, skill_matches: List[SkillMatch], 
                                    required_skills: Set[str]) -> List[str]:
        """Find missing critical/required skills"""
        matched_required = {
            match.skill for match in skill_matches 
            if match.importance == "required" and match.user_has
        }
        
        return list(required_skills - matched_required)
    
    def _find_missing_preferred_skills(self, skill_matches: List[SkillMatch], 
                                     preferred_skills: Set[str]) -> List[str]:
        """Find missing preferred skills"""
        matched_preferred = {
            match.skill for match in skill_matches 
            if match.importance == "preferred" and match.user_has
        }
        
        return list(preferred_skills - matched_preferred)
    
    def _find_additional_skills(self, user_skills: Set[str], 
                              job_skills: List[str]) -> List[str]:
        """Find additional skills user has that aren't in job requirements"""
        job_skills_set = set(skill.lower() for skill in job_skills)
        additional = user_skills - job_skills_set
        return list(additional)[:10]  # Limit to top 10
    
    def _generate_recommendations(self, missing_critical: List[str], 
                                missing_preferred: List[str], 
                                skill_matches: List[SkillMatch]) -> List[str]:
        """Generate skill development recommendations"""
        recommendations = []
        
        # Recommendations for missing critical skills
        if missing_critical:
            recommendations.append(
                f"Priority: Learn these critical skills: {', '.join(missing_critical[:3])}"
            )
        
        # Recommendations for missing preferred skills
        if missing_preferred:
            recommendations.append(
                f"Consider learning these preferred skills: {', '.join(missing_preferred[:3])}"
            )
        
        # Recommendations based on transferable skills
        transferable_skills = [
            match for match in skill_matches 
            if match.importance == "transferable" and match.match_score > 0.6
        ]
        
        if transferable_skills:
            recommendations.append(
                "Highlight your transferable skills in applications"
            )
        
        # Generic recommendations
        if not recommendations:
            recommendations.append(
                "Focus on strengthening your core technical skills"
            )
        
        return recommendations[:5]  # Limit to top 5 recommendations
