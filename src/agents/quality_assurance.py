"""
Quality Assurance Agent - Validates content quality and ATS compliance
"""
import re
import json
from typing import Dict, Any, List, Tuple
import time

from .base_agent import BaseAgent
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import (
    ParsedResume, JobAnalysis, OptimizedContent, QualityAssessment, QualityCheck
)


class QualityAssuranceAgent(BaseAgent):
    """Agent responsible for quality assurance and compliance validation"""
    
    def __init__(self):
        super().__init__(
            name="QualityAssurance",
            role="Resume Quality and Compliance Expert", 
            goal="Ensure >4.5/5 quality score and 90%+ ATS compliance",
            backstory="""You are a meticulous quality assurance expert with extensive 
            experience in recruitment technology and hiring processes. You have a keen 
            eye for detail and deep understanding of what makes resumes effective for 
            both ATS systems and human reviewers."""
        )
        
        # Quality check weights
        self.check_weights = {
            "ats_compliance": 0.25,
            "content_quality": 0.25,
            "formatting": 0.20,
            "keyword_optimization": 0.15,
            "readability": 0.15
        }
        
        # Common resume issues to check
        self.common_issues = [
            "typos", "formatting_inconsistency", "weak_action_verbs",
            "missing_keywords", "poor_quantification", "length_issues",
            "contact_info_problems", "date_formatting", "inconsistent_tense"
        ]
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive quality assurance on optimized resume content
        
        Args:
            input_data: Dict containing all processing results
            
        Returns:
            Dict containing quality assessment and recommendations
        """
        start_time = time.time()
        
        try:
            if not self.validate_input(input_data):
                raise ValueError("Invalid input data")
            
            parsed_resume = input_data.get("parsed_resume")
            job_analysis = input_data.get("job_analysis")
            optimized_content = input_data.get("optimized_content")
            
            # Perform quality checks
            quality_checks = []
            
            # ATS Compliance Check
            ats_check = self._check_ats_compliance(optimized_content, job_analysis)
            quality_checks.append(ats_check)
            
            # Content Quality Check
            content_check = self._check_content_quality(optimized_content, parsed_resume)
            quality_checks.append(content_check)
            
            # Formatting Check
            formatting_check = self._check_formatting(optimized_content)
            quality_checks.append(formatting_check)
            
            # Keyword Optimization Check
            keyword_check = self._check_keyword_optimization(optimized_content, job_analysis)
            quality_checks.append(keyword_check)
            
            # Readability Check
            readability_check = self._check_readability(optimized_content)
            quality_checks.append(readability_check)
            
            # Calculate overall scores
            overall_score = self._calculate_overall_score(quality_checks)
            ats_compliance_score = ats_check.score
            content_quality_score = content_check.score
            formatting_score = formatting_check.score
            keyword_optimization_score = keyword_check.score
            
            # Generate final recommendations
            final_recommendations = self._generate_final_recommendations(
                quality_checks, overall_score
            )
            
            # Create quality assessment
            quality_assessment = QualityAssessment(
                overall_score=overall_score,
                ats_compliance_score=ats_compliance_score,
                content_quality_score=content_quality_score,
                formatting_score=formatting_score,
                keyword_optimization_score=keyword_optimization_score,
                checks=quality_checks,
                final_recommendations=final_recommendations
            )
            
            execution_time = time.time() - start_time
            
            result = {
                "quality_assessment": quality_assessment,
                "overall_score": overall_score,
                "execution_time": execution_time,
                "status": "success"
            }
            
            self.log_execution(input_data, result, execution_time)
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Quality assurance failed: {e}")
            return {
                "quality_assessment": None,
                "overall_score": 0.0,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e)
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input contains required data"""
        required_keys = ["optimized_content", "job_analysis"]
        return all(key in input_data and input_data[key] is not None for key in required_keys)
    
    def _check_ats_compliance(self, optimized_content: OptimizedContent, 
                             job_analysis: JobAnalysis) -> QualityCheck:
        """Check ATS compliance and keyword optimization"""
        issues = []
        suggestions = []
        score = 0.0
        
        # Check keyword presence
        all_text = self._extract_all_text(optimized_content)
        required_keywords = job_analysis.required_skills
        preferred_keywords = job_analysis.preferred_skills
        
        # Required keywords check (60% of score)
        matched_required = 0
        missing_required = []
        for keyword in required_keywords:
            if keyword.lower() in all_text.lower():
                matched_required += 1
            else:
                missing_required.append(keyword)
        
        required_score = (matched_required / len(required_keywords)) * 0.6 if required_keywords else 0.6
        score += required_score
        
        if missing_required:
            issues.append(f"Missing {len(missing_required)} required keywords: {', '.join(missing_required[:3])}")
            suggestions.append(f"Include these keywords: {', '.join(missing_required[:3])}")
        
        # Preferred keywords check (20% of score)
        matched_preferred = 0
        for keyword in preferred_keywords:
            if keyword.lower() in all_text.lower():
                matched_preferred += 1
        
        preferred_score = (matched_preferred / len(preferred_keywords)) * 0.2 if preferred_keywords else 0.2
        score += preferred_score
        
        # Keyword density check (20% of score)
        keyword_density_score = self._check_keyword_density(all_text, required_keywords + preferred_keywords)
        score += keyword_density_score * 0.2
        
        if keyword_density_score < 0.7:
            issues.append("Keyword density too low for optimal ATS performance")
            suggestions.append("Increase natural keyword usage throughout the resume")
        
        return QualityCheck(
            check_name="ATS Compliance",
            passed=score >= 0.8,
            score=score,
            issues=issues,
            suggestions=suggestions
        )
    
    def _check_content_quality(self, optimized_content: OptimizedContent, 
                              parsed_resume: ParsedResume) -> QualityCheck:
        """Check overall content quality"""
        issues = []
        suggestions = []
        score = 0.0
        
        # Check summary quality (25% of score)
        summary_score = self._evaluate_summary_quality(optimized_content.optimized_summary)
        score += summary_score * 0.25
        
        if summary_score < 0.7:
            issues.append("Professional summary needs improvement")
            suggestions.append("Make summary more compelling and specific")
        
        # Check experience descriptions (40% of score)
        experience_score = self._evaluate_experience_quality(optimized_content.optimized_experience)
        score += experience_score * 0.4
        
        if experience_score < 0.7:
            issues.append("Experience descriptions lack impact")
            suggestions.append("Use more action verbs and quantify achievements")
        
        # Check quantifiable achievements (20% of score)
        quantification_score = self._check_quantification(optimized_content)
        score += quantification_score * 0.2
        
        if quantification_score < 0.6:
            issues.append("Insufficient quantifiable achievements")
            suggestions.append("Add specific numbers, percentages, and metrics")
        
        # Check action verb usage (15% of score)
        action_verb_score = self._check_action_verbs(optimized_content)
        score += action_verb_score * 0.15
        
        if action_verb_score < 0.7:
            issues.append("Weak action verbs used")
            suggestions.append("Replace weak verbs with strong action words")
        
        return QualityCheck(
            check_name="Content Quality",
            passed=score >= 0.75,
            score=score,
            issues=issues,
            suggestions=suggestions
        )
    
    def _check_formatting(self, optimized_content: OptimizedContent) -> QualityCheck:
        """Check formatting consistency and readability"""
        issues = []
        suggestions = []
        score = 1.0  # Start with perfect score
        
        # Check content length (25% weight)
        all_text = self._extract_all_text(optimized_content)
        word_count = len(all_text.split())
        
        if word_count < 200:
            score -= 0.25
            issues.append("Resume content too brief")
            suggestions.append("Add more detailed descriptions")
        elif word_count > 800:
            score -= 0.15
            issues.append("Resume content too verbose")
            suggestions.append("Condense content for better readability")
        
        # Check bullet point consistency (25% weight)
        bullet_consistency_score = self._check_bullet_consistency(optimized_content.optimized_experience)
        score -= (1 - bullet_consistency_score) * 0.25
        
        if bullet_consistency_score < 0.8:
            issues.append("Inconsistent bullet point formatting")
            suggestions.append("Standardize bullet point structure")
        
        # Check date formatting (25% weight)
        date_consistency_score = self._check_date_consistency(optimized_content.optimized_experience)
        score -= (1 - date_consistency_score) * 0.25
        
        if date_consistency_score < 0.8:
            issues.append("Inconsistent date formatting")
            suggestions.append("Use consistent date format throughout")
        
        # Check section organization (25% weight)
        organization_score = self._check_section_organization(optimized_content)
        score -= (1 - organization_score) * 0.25
        
        if organization_score < 0.8:
            issues.append("Poor section organization")
            suggestions.append("Reorganize sections for better flow")
        
        score = max(score, 0.0)  # Ensure score doesn't go negative
        
        return QualityCheck(
            check_name="Formatting",
            passed=score >= 0.8,
            score=score,
            issues=issues,
            suggestions=suggestions
        )
    
    def _check_keyword_optimization(self, optimized_content: OptimizedContent,
                                  job_analysis: JobAnalysis) -> QualityCheck:
        """Check keyword optimization effectiveness"""
        issues = []
        suggestions = []
        
        # Use the ATS score from optimized content
        ats_score = optimized_content.ats_score
        
        if ats_score < 0.7:
            issues.append("Low ATS optimization score")
            suggestions.append("Increase relevant keyword usage")
        
        if ats_score < 0.5:
            issues.append("Very poor keyword optimization")
            suggestions.append("Major keyword optimization needed")
        
        # Check keyword density distribution
        keyword_density = optimized_content.keyword_density
        low_density_keywords = [k for k, v in keyword_density.items() if v < 0.3]
        
        if len(low_density_keywords) > len(keyword_density) * 0.5:
            issues.append("Many keywords have low density")
            suggestions.append("Distribute keywords more evenly")
        
        return QualityCheck(
            check_name="Keyword Optimization",
            passed=ats_score >= 0.7,
            score=ats_score,
            issues=issues,
            suggestions=suggestions
        )
    
    def _check_readability(self, optimized_content: OptimizedContent) -> QualityCheck:
        """Check readability and human appeal"""
        issues = []
        suggestions = []
        score = 0.0
        
        all_text = self._extract_all_text(optimized_content)
        
        # Check sentence length (30% of score)
        avg_sentence_length = self._calculate_average_sentence_length(all_text)
        if 10 <= avg_sentence_length <= 20:
            score += 0.3
        elif 8 <= avg_sentence_length < 10 or 20 < avg_sentence_length <= 25:
            score += 0.2
        else:
            issues.append("Sentences too long or too short")
            suggestions.append("Aim for 10-20 words per sentence")
        
        # Check clarity (40% of score)
        clarity_score = self._assess_clarity(all_text)
        score += clarity_score * 0.4
        
        if clarity_score < 0.7:
            issues.append("Content lacks clarity")
            suggestions.append("Use simpler, clearer language")
        
        # Check flow and coherence (30% of score)
        flow_score = self._assess_flow(optimized_content)
        score += flow_score * 0.3
        
        if flow_score < 0.7:
            issues.append("Poor content flow")
            suggestions.append("Improve logical progression of ideas")
        
        return QualityCheck(
            check_name="Readability",
            passed=score >= 0.75,
            score=score,
            issues=issues,
            suggestions=suggestions
        )
    
    def _calculate_overall_score(self, quality_checks: List[QualityCheck]) -> float:
        """Calculate weighted overall quality score"""
        total_score = 0.0
        
        for check in quality_checks:
            weight = self.check_weights.get(check.check_name.lower().replace(" ", "_"), 0.2)
            total_score += check.score * weight
        
        return min(total_score, 1.0)
    
    def _generate_final_recommendations(self, quality_checks: List[QualityCheck],
                                      overall_score: float) -> List[str]:
        """Generate final recommendations based on all quality checks"""
        recommendations = []
        
        # Priority recommendations based on failed checks
        failed_checks = [check for check in quality_checks if not check.passed]
        
        for check in failed_checks:
            recommendations.extend(check.suggestions[:2])  # Top 2 suggestions per failed check
        
        # Overall recommendations
        if overall_score < 0.6:
            recommendations.insert(0, "Resume needs significant improvement before submission")
        elif overall_score < 0.8:
            recommendations.insert(0, "Address key issues to improve resume effectiveness")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                unique_recommendations.append(rec)
                seen.add(rec)
        
        return unique_recommendations[:8]  # Limit to top 8 recommendations
    
    # Helper methods
    def _extract_all_text(self, optimized_content: OptimizedContent) -> str:
        """Extract all text from optimized content"""
        text_parts = [optimized_content.optimized_summary]
        
        for exp in optimized_content.optimized_experience:
            text_parts.extend(exp.description)
        
        for skill_cat in optimized_content.optimized_skills:
            text_parts.extend(skill_cat.skills)
        
        return " ".join(text_parts)
    
    def _check_keyword_density(self, text: str, keywords: List[str]) -> float:
        """Check if keyword density is appropriate"""
        if not keywords:
            return 1.0
        
        word_count = len(text.split())
        total_keyword_occurrences = 0
        
        for keyword in keywords:
            occurrences = text.lower().count(keyword.lower())
            total_keyword_occurrences += occurrences
        
        density = total_keyword_occurrences / word_count if word_count > 0 else 0
        
        # Optimal density is 2-5%
        if 0.02 <= density <= 0.05:
            return 1.0
        elif 0.01 <= density < 0.02 or 0.05 < density <= 0.08:
            return 0.7
        else:
            return 0.3
    
    def _evaluate_summary_quality(self, summary: str) -> float:
        """Evaluate professional summary quality"""
        if not summary or len(summary) < 50:
            return 0.2
        
        score = 0.0
        
        # Length check
        word_count = len(summary.split())
        if 50 <= word_count <= 100:
            score += 0.3
        elif 30 <= word_count < 50 or 100 < word_count <= 150:
            score += 0.2
        
        # Check for specific elements
        if any(word in summary.lower() for word in ['experienced', 'proven', 'skilled']):
            score += 0.2
        
        if re.search(r'\d+', summary):  # Contains numbers
            score += 0.2
        
        if len(summary.split('.')) >= 2:  # Multiple sentences
            score += 0.3
        
        return min(score, 1.0)
    
    def _evaluate_experience_quality(self, experiences: List) -> float:
        """Evaluate experience descriptions quality"""
        if not experiences:
            return 0.0
        
        total_score = 0.0
        
        for exp in experiences:
            exp_score = 0.0
            
            if exp.description:
                # Check for action verbs
                action_verb_count = sum(1 for desc in exp.description 
                                      if any(desc.lower().startswith(verb) 
                                           for verb in ['developed', 'managed', 'led', 'implemented', 'created']))
                exp_score += min(action_verb_count / len(exp.description), 1.0) * 0.4
                
                # Check for quantification
                quantified_count = sum(1 for desc in exp.description if re.search(r'\d+', desc))
                exp_score += min(quantified_count / len(exp.description), 1.0) * 0.3
                
                # Check description length
                avg_length = sum(len(desc.split()) for desc in exp.description) / len(exp.description)
                if 8 <= avg_length <= 20:
                    exp_score += 0.3
                elif 5 <= avg_length < 8 or 20 < avg_length <= 30:
                    exp_score += 0.15
            
            total_score += exp_score
        
        return total_score / len(experiences)
    
    def _check_quantification(self, optimized_content: OptimizedContent) -> float:
        """Check for quantifiable achievements"""
        all_text = self._extract_all_text(optimized_content)
        
        # Count numbers, percentages, metrics
        numbers = len(re.findall(r'\d+[%]?', all_text))
        dollar_amounts = len(re.findall(r'\$[\d,]+', all_text))
        time_periods = len(re.findall(r'\d+\s*(year|month|week|day)s?', all_text))
        
        total_quantifications = numbers + dollar_amounts + time_periods
        
        # Normalize by content length
        word_count = len(all_text.split())
        quantification_ratio = total_quantifications / (word_count / 100) if word_count > 0 else 0
        
        # Good ratio is 1-3 quantifications per 100 words
        if 1 <= quantification_ratio <= 3:
            return 1.0
        elif 0.5 <= quantification_ratio < 1 or 3 < quantification_ratio <= 5:
            return 0.7
        else:
            return 0.3
    
    def _check_action_verbs(self, optimized_content: OptimizedContent) -> float:
        """Check usage of strong action verbs"""
        strong_verbs = [
            'achieved', 'developed', 'implemented', 'managed', 'led', 'created',
            'designed', 'optimized', 'improved', 'increased', 'reduced', 'delivered'
        ]
        
        all_descriptions = []
        for exp in optimized_content.optimized_experience:
            all_descriptions.extend(exp.description)
        
        if not all_descriptions:
            return 0.5
        
        strong_verb_count = 0
        for desc in all_descriptions:
            if any(desc.lower().startswith(verb) for verb in strong_verbs):
                strong_verb_count += 1
        
        return strong_verb_count / len(all_descriptions)
    
    def _check_bullet_consistency(self, experiences: List) -> float:
        """Check bullet point consistency"""
        if not experiences:
            return 1.0
        
        bullet_counts = [len(exp.description) for exp in experiences]
        
        if not bullet_counts:
            return 1.0
        
        # Check if bullet counts are reasonably consistent (3-5 per job)
        avg_bullets = sum(bullet_counts) / len(bullet_counts)
        if 3 <= avg_bullets <= 5:
            return 1.0
        else:
            return 0.6
    
    def _check_date_consistency(self, experiences: List) -> float:
        """Check date format consistency"""
        if not experiences:
            return 1.0
        
        # This is a simplified check - in practice, you'd parse actual dates
        date_formats = set()
        for exp in experiences:
            if exp.start_date:
                date_formats.add(len(exp.start_date.split()))
            if exp.end_date and exp.end_date.lower() != 'present':
                date_formats.add(len(exp.end_date.split()))
        
        # Consistent if all dates have same format
        return 1.0 if len(date_formats) <= 1 else 0.7
    
    def _check_section_organization(self, optimized_content: OptimizedContent) -> float:
        """Check if sections are well organized"""
        # Simplified check - assumes good organization if content exists
        has_summary = bool(optimized_content.optimized_summary)
        has_experience = bool(optimized_content.optimized_experience)
        has_skills = bool(optimized_content.optimized_skills)
        
        organization_score = (has_summary + has_experience + has_skills) / 3
        return organization_score
    
    def _calculate_average_sentence_length(self, text: str) -> float:
        """Calculate average sentence length"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return 0
        
        total_words = sum(len(sentence.split()) for sentence in sentences)
        return total_words / len(sentences)
    
    def _assess_clarity(self, text: str) -> float:
        """Assess content clarity (simplified)"""
        # Simple clarity metrics
        word_count = len(text.split())
        unique_words = len(set(text.lower().split()))
        
        # Higher vocabulary diversity = better clarity
        diversity_ratio = unique_words / word_count if word_count > 0 else 0
        
        if diversity_ratio >= 0.6:
            return 1.0
        elif diversity_ratio >= 0.4:
            return 0.8
        else:
            return 0.6
    
    def _assess_flow(self, optimized_content: OptimizedContent) -> float:
        """Assess content flow and coherence"""
        # Simplified flow assessment
        # In practice, this would use more sophisticated NLP
        
        # Check if experiences are in reverse chronological order
        experiences = optimized_content.optimized_experience
        if len(experiences) > 1:
            # Assume good flow if we have multiple experiences
            return 0.8
        
        return 0.7  # Default reasonable flow score
