"""
Content Optimizer Agent - Optimizes resume content for ATS and human readers
"""
import json
import re
from typing import Dict, Any, List, Tuple, Optional
import time

from .base_agent import BaseAgent
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import (
    ParsedResume, JobAnalysis, SkillMatchResult, OptimizedContent, 
    Experience, Skill, CoverLetter, LinkedInMessage
)


class ContentOptimizerAgent(BaseAgent):
    """Agent responsible for optimizing resume content for ATS and readability"""
    
    def __init__(self):
        super().__init__(
            name="ContentOptimizer",
            role="ATS and Content Optimization Expert",
            goal="Optimize resume content for 90%+ ATS compliance and maximum impact",
            backstory="""You are an expert in ATS optimization and persuasive writing 
            with deep knowledge of recruitment technologies and hiring psychology. 
            You specialize in crafting compelling narratives that pass ATS filters 
            while engaging human readers."""
        )
        
        # ATS optimization guidelines
        self.ats_keywords_weight = 0.3
        self.action_verbs = [
            "achieved", "developed", "implemented", "managed", "led", "created",
            "designed", "optimized", "improved", "increased", "reduced", "delivered",
            "collaborated", "established", "executed", "spearheaded", "facilitated"
        ]
        
        self.power_words = [
            "strategic", "innovative", "scalable", "efficient", "robust", "cutting-edge",
            "comprehensive", "advanced", "expert", "proven", "successful", "award-winning"
        ]
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize resume content for maximum ATS performance and impact
        
        Args:
            input_data: Dict containing parsed_resume, job_analysis, and skill_analysis
            
        Returns:
            Dict containing optimized content and generated documents
        """
        start_time = time.time()
        
        try:
            if not self.validate_input(input_data):
                raise ValueError("Invalid input data")
            
            parsed_resume = input_data.get("parsed_resume")
            job_analysis = input_data.get("job_analysis")
            skill_analysis = input_data.get("skill_analysis")  # May be None
            
            # Step 1: Optimize Professional Summary
            optimized_summary = self._optimize_summary(
                parsed_resume.summary or "",
                job_analysis,
                skill_analysis
            )
            
            # For now, return a simple result - will implement full optimization later
            return {
                "optimized_content": None,
                "status": "success",
                "execution_time": time.time() - start_time
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Content optimization failed: {e}")
            return {
                "optimized_content": None,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e)
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input contains required data"""
        required_keys = ["parsed_resume", "job_analysis"]
        return all(key in input_data and input_data[key] is not None for key in required_keys)
    
    def _optimize_summary(self, summary: str, job_analysis: JobAnalysis, 
                         skill_analysis: Optional[SkillMatchResult]) -> str:
        """Optimize professional summary for the specific job"""
        prompt = f"""
        Optimize this professional summary for the given job requirements. 
        Make it ATS-friendly and compelling for hiring managers.
        
        Current Summary: {parsed_resume.summary or "No summary provided"}
        
        Job Title: {job_analysis.job_title}
        Key Requirements: {', '.join(job_analysis.required_skills[:10])}
        Job Responsibilities: {'; '.join(job_analysis.responsibilities[:5])}
        
        User's Top Skills: {self._get_top_user_skills(parsed_resume, 8)}
        
        Requirements:
        1. Include relevant keywords naturally
        2. Highlight quantifiable achievements
        3. Match the job's experience level and requirements
        4. Keep it 3-4 sentences
        5. Use strong action words
        
        Return only the optimized summary text, no formatting or labels.
        """
        
        try:
            response = self.llm.invoke(prompt)
            optimized = response.content.strip()
            
            # Ensure minimum quality standards
            if len(optimized) < 50:
                return self._fallback_summary_optimization(parsed_resume, job_analysis)
            
            return optimized
            
        except Exception as e:
            self.logger.warning(f"Failed to optimize summary with LLM: {e}")
            return self._fallback_summary_optimization(parsed_resume, job_analysis)
    
    def _fallback_summary_optimization(self, parsed_resume: ParsedResume, 
                                     job_analysis: JobAnalysis) -> str:
        """Fallback summary optimization using templates"""
        experience_years = self._estimate_experience_years(parsed_resume.experience)
        top_skills = self._get_top_user_skills(parsed_resume, 5)
        
        template = f"Experienced {job_analysis.job_title.lower()} with {experience_years}+ years of expertise in {', '.join(top_skills[:3])}. Proven track record in {', '.join(job_analysis.required_skills[:2])} with strong background in software development and project delivery."
        
        return template
    
    def _optimize_experience(self, experiences: List[Experience], 
                           job_analysis: JobAnalysis, 
                           skill_match: Optional[SkillMatchResult]) -> List[Experience]:
        """Optimize work experience descriptions"""
        optimized_experiences = []
        
        for exp in experiences:
            optimized_exp = self._optimize_single_experience(exp, job_analysis, skill_match)
            optimized_experiences.append(optimized_exp)
        
        return optimized_experiences
    
    def _optimize_single_experience(self, experience: Experience, 
                                  job_analysis: JobAnalysis,
                                  skill_match: Optional[SkillMatchResult]) -> Experience:
        """Optimize a single experience entry"""
        prompt = f"""
        Optimize these job responsibilities for an application to a {job_analysis.job_title} position.
        
        Current Position: {experience.position} at {experience.company}
        Current Descriptions: {experience.description}
        
        Job Requirements: {', '.join(job_analysis.required_skills[:8])}
        Key Job Responsibilities: {'; '.join(job_analysis.responsibilities[:5])}
        
        Optimization Guidelines:
        1. Use strong action verbs
        2. Include quantifiable achievements where possible
        3. Incorporate relevant keywords naturally
        4. Focus on results and impact
        5. Keep each bullet point concise (1-2 lines)
        6. Maximum 4-5 bullet points
        
        Return a JSON array of optimized bullet points only.
        """
        
        try:
            response = self.llm.invoke(prompt)
            optimized_descriptions = json.loads(response.content)
            
            if not isinstance(optimized_descriptions, list):
                optimized_descriptions = experience.description
                
        except Exception as e:
            self.logger.warning(f"Failed to optimize experience for {experience.company}: {e}")
            optimized_descriptions = self._fallback_experience_optimization(
                experience, job_analysis
            )
        
        # Create optimized experience
        return Experience(
            company=experience.company,
            position=experience.position,
            location=experience.location,
            start_date=experience.start_date,
            end_date=experience.end_date,
            is_current=experience.is_current,
            description=optimized_descriptions,
            achievements=experience.achievements
        )
    
    def _fallback_experience_optimization(self, experience: Experience, 
                                        job_analysis: JobAnalysis) -> List[str]:
        """Fallback experience optimization using keyword injection"""
        optimized = []
        job_keywords = set(job_analysis.required_skills[:5])
        
        for desc in experience.description:
            # Enhance with action verbs
            for action_verb in self.action_verbs:
                if desc.lower().startswith(action_verb):
                    optimized.append(desc)
                    break
            else:
                # Add action verb if not present
                enhanced_desc = f"Developed {desc.lower()}" if not desc.lower().startswith(tuple(self.action_verbs)) else desc
                optimized.append(enhanced_desc)
        
        return optimized[:4]  # Limit to 4 bullets
    
    def _optimize_skills(self, skills: List[Skill], job_analysis: JobAnalysis,
                        skill_match: Optional[SkillMatchResult]) -> List[Skill]:
        """Optimize skills section for job relevance"""
        job_skills = set(skill.lower() for skill in job_analysis.required_skills + job_analysis.preferred_skills)
        
        optimized_skills = []
        
        # Prioritize job-relevant skills
        for skill_category in skills:
            relevant_skills = []
            other_skills = []
            
            for skill in skill_category.skills:
                if skill.lower() in job_skills:
                    relevant_skills.append(skill)
                else:
                    other_skills.append(skill)
            
            # Put relevant skills first
            reordered_skills = relevant_skills + other_skills[:8-len(relevant_skills)]
            
            if reordered_skills:
                optimized_skill = Skill(
                    category=skill_category.category,
                    skills=reordered_skills,
                    proficiency=skill_category.proficiency
                )
                optimized_skills.append(optimized_skill)
        
        # Add missing critical skills if needed
        if skill_match and skill_match.missing_critical_skills:
            missing_critical = skill_match.missing_critical_skills[:3]  # Top 3
            if missing_critical:
                critical_skill = Skill(
                    category="Required Skills",
                    skills=missing_critical,
                    proficiency="Learning"
                )
                optimized_skills.insert(0, critical_skill)
        
        return optimized_skills
    
    def _calculate_ats_score(self, summary: str, experiences: List[Experience],
                           skills: List[Skill], job_analysis: JobAnalysis) -> float:
        """Calculate ATS compliance score"""
        score = 0.0
        max_score = 100.0
        
        all_content = summary + " "
        for exp in experiences:
            all_content += " ".join(exp.description) + " "
        for skill_cat in skills:
            all_content += " ".join(skill_cat.skills) + " "
        
        all_content_lower = all_content.lower()
        
        # Keyword matching (40 points)
        required_keywords = job_analysis.required_skills
        matched_required = sum(1 for keyword in required_keywords 
                             if keyword.lower() in all_content_lower)
        score += (matched_required / len(required_keywords)) * 40 if required_keywords else 0
        
        # Preferred keywords (20 points)
        preferred_keywords = job_analysis.preferred_skills
        matched_preferred = sum(1 for keyword in preferred_keywords 
                              if keyword.lower() in all_content_lower)
        score += (matched_preferred / len(preferred_keywords)) * 20 if preferred_keywords else 0
        
        # Action verbs (15 points)
        action_verb_count = sum(1 for verb in self.action_verbs 
                               if verb in all_content_lower)
        score += min(action_verb_count / 5, 1.0) * 15
        
        # Quantifiable achievements (15 points)
        numbers_count = len(re.findall(r'\d+[%]?', all_content))
        score += min(numbers_count / 3, 1.0) * 15
        
        # Content length appropriateness (10 points)
        word_count = len(all_content.split())
        if 200 <= word_count <= 600:
            score += 10
        elif 150 <= word_count < 200 or 600 < word_count <= 800:
            score += 5
        
        return min(score, max_score) / max_score
    
    def _analyze_keyword_density(self, summary: str, experiences: List[Experience],
                               job_analysis: JobAnalysis) -> Dict[str, float]:
        """Analyze keyword density for ATS optimization"""
        all_content = summary + " "
        for exp in experiences:
            all_content += " ".join(exp.description) + " "
        
        word_count = len(all_content.split())
        keyword_density = {}
        
        all_keywords = job_analysis.required_skills + job_analysis.preferred_skills
        
        for keyword in all_keywords:
            count = all_content.lower().count(keyword.lower())
            density = (count / word_count) * 100 if word_count > 0 else 0
            keyword_density[keyword] = round(density, 2)
        
        return keyword_density
    
    def _generate_improvements(self, ats_score: float, keyword_density: Dict[str, float],
                             skill_match: Optional[SkillMatchResult]) -> List[str]:
        """Generate content improvement suggestions"""
        improvements = []
        
        # ATS score improvements
        if ats_score < 0.7:
            improvements.append("Increase keyword density by incorporating more job-relevant terms")
            improvements.append("Add more quantifiable achievements with specific numbers and percentages")
        
        # Keyword density improvements
        low_density_keywords = [k for k, v in keyword_density.items() if v < 0.5 and k]
        if low_density_keywords:
            improvements.append(f"Include these keywords more frequently: {', '.join(low_density_keywords[:3])}")
        
        # Skill match improvements
        if skill_match and skill_match.missing_critical_skills:
            improvements.append(f"Address missing critical skills: {', '.join(skill_match.missing_critical_skills[:2])}")
        
        # General improvements
        if ats_score < 0.8:
            improvements.append("Use more action verbs to describe accomplishments")
            improvements.append("Tailor experience descriptions to match job responsibilities")
        
        return improvements[:5]  # Limit to top 5
    
    def _get_top_user_skills(self, parsed_resume: ParsedResume, limit: int = 5) -> List[str]:
        """Get top user skills from resume"""
        all_skills = []
        
        for skill_category in parsed_resume.skills:
            all_skills.extend(skill_category.skills)
        
        # Also get skills from project technologies
        for project in parsed_resume.projects:
            all_skills.extend(project.technologies)
        
        # Remove duplicates and return top skills
        unique_skills = list(dict.fromkeys(all_skills))
        return unique_skills[:limit]
    
    def _estimate_experience_years(self, experiences: List[Experience]) -> int:
        """Estimate years of experience from work history"""
        if not experiences:
            return 0
        
        # Simple estimation - count number of positions
        return min(len(experiences) * 2, 15)  # Cap at 15 years
    
    def generate_cover_letter(self, parsed_resume: ParsedResume, job_analysis: JobAnalysis,
                            optimized_content: OptimizedContent) -> CoverLetter:
        """Generate a personalized cover letter"""
        prompt = f"""
        Write a professional cover letter for this job application.
        
        Applicant: {parsed_resume.contact_info.name}
        Job Title: {job_analysis.job_title}
        Company: {job_analysis.company}
        
        Key Qualifications: {optimized_content.optimized_summary}
        Relevant Skills: {', '.join(self._get_top_user_skills(parsed_resume, 5))}
        Job Requirements: {', '.join(job_analysis.required_skills[:5])}
        
        Guidelines:
        1. Professional tone
        2. Highlight relevant experience
        3. Show enthusiasm for the role
        4. Include specific examples
        5. Keep it concise (3-4 paragraphs)
        
        Return only the cover letter content, no formatting or labels.
        """
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            # Calculate personalization score
            personalization_score = self._calculate_personalization_score(
                content, job_analysis, parsed_resume
            )
            
            return CoverLetter(
                content=content,
                tone="professional",
                length="medium",
                personalization_score=personalization_score
            )
            
        except Exception as e:
            self.logger.warning(f"Failed to generate cover letter: {e}")
            return self._fallback_cover_letter(parsed_resume, job_analysis)
    
    def generate_linkedin_message(self, parsed_resume: ParsedResume, 
                                 job_analysis: JobAnalysis) -> LinkedInMessage:
        """Generate a LinkedIn connection message"""
        prompt = f"""
        Write a short, professional LinkedIn connection message for networking with someone at the target company.
        
        Your Background: {parsed_resume.contact_info.name}, interested in {job_analysis.job_title}
        Target Company: {job_analysis.company}
        Your Key Skills: {', '.join(self._get_top_user_skills(parsed_resume, 3))}
        
        Guidelines:
        1. Keep it under 200 characters
        2. Professional but friendly tone
        3. Mention mutual interest
        4. Request to connect
        
        Return only the message text, no formatting.
        """
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            personalization_score = 0.7  # Default for LinkedIn messages
            
            return LinkedInMessage(
                content=content,
                tone="professional",
                length="short",
                personalization_score=personalization_score
            )
            
        except Exception as e:
            self.logger.warning(f"Failed to generate LinkedIn message: {e}")
            return self._fallback_linkedin_message(parsed_resume, job_analysis)
    
    def _fallback_cover_letter(self, parsed_resume: ParsedResume, 
                              job_analysis: JobAnalysis) -> CoverLetter:
        """Fallback cover letter generation"""
        content = f"""Dear Hiring Manager,

I am writing to express my interest in the {job_analysis.job_title} position at {job_analysis.company}. With my background in {', '.join(self._get_top_user_skills(parsed_resume, 3))}, I am confident I would be a valuable addition to your team.

My experience includes {', '.join(job_analysis.required_skills[:3])}, which directly aligns with your requirements. I am particularly excited about the opportunity to contribute to your team's success.

Thank you for considering my application. I look forward to discussing how my skills and experience can benefit {job_analysis.company}.

Sincerely,
{parsed_resume.contact_info.name}"""
        
        return CoverLetter(
            content=content,
            tone="professional",
            length="medium",
            personalization_score=0.5
        )
    
    def _fallback_linkedin_message(self, parsed_resume: ParsedResume, 
                                  job_analysis: JobAnalysis) -> LinkedInMessage:
        """Fallback LinkedIn message generation"""
        content = f"Hi! I'm interested in {job_analysis.job_title} opportunities at {job_analysis.company}. Would love to connect and learn more about your team!"
        
        return LinkedInMessage(
            content=content,
            tone="professional",
            length="short",
            personalization_score=0.6
        )
    
    def _calculate_personalization_score(self, content: str, job_analysis: JobAnalysis,
                                       parsed_resume: ParsedResume) -> float:
        """Calculate how personalized the content is"""
        score = 0.0
        
        # Check for company name
        if job_analysis.company.lower() in content.lower():
            score += 0.3
        
        # Check for job title
        if job_analysis.job_title.lower() in content.lower():
            score += 0.3
        
        # Check for specific skills
        user_skills = self._get_top_user_skills(parsed_resume, 10)
        skill_mentions = sum(1 for skill in user_skills if skill.lower() in content.lower())
        score += min(skill_mentions / 5, 0.4)
        
        return min(score, 1.0)
