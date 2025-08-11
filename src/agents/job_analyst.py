"""
Job Analyst Agent - Analyzes job descriptions and extracts requirements
"""
import re
import json
from typing import Dict, Any, List, Optional
import time

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .base_agent import BaseAgent
from models.schemas import JobAnalysis, JobRequirement


class JobAnalystAgent(BaseAgent):
    """Agent responsible for analyzing job descriptions and extracting requirements"""
    
    def __init__(self):
        super().__init__(
            name="JobAnalyst",
            role="Expert Job Market Analyst",
            goal="Extract comprehensive job requirements and market intelligence with 90%+ accuracy",
            backstory="""You are an expert job market analyst with deep experience in 
            HR technology and recruitment. You specialize in analyzing job descriptions 
            to extract key requirements, skills, and company insights. Your expertise 
            helps job seekers understand what employers are really looking for."""
        )
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze job description and extract structured requirements
        
        Args:
            input_data: Dict containing 'job_description' key
            
        Returns:
            Dict containing job analysis data and metadata
        """
        start_time = time.time()
        
        try:
            if not self.validate_input(input_data):
                raise ValueError("Invalid input data")
            
            job_description = input_data.get("job_description", "")
            
            # Extract different components
            basic_info = self._extract_basic_info(job_description)
            required_skills = self._extract_required_skills(job_description)
            preferred_skills = self._extract_preferred_skills(job_description)
            responsibilities = self._extract_responsibilities(job_description)
            requirements = self._extract_detailed_requirements(job_description)
            company_info = self._extract_company_info(job_description)
            benefits = self._extract_benefits(job_description)
            keywords = self._extract_keywords(job_description)
            ats_keywords = self._extract_ats_keywords(job_description)
            
            # Calculate analysis confidence
            confidence = self._calculate_analysis_confidence(
                basic_info, required_skills, responsibilities, requirements
            )
            
            # Create job analysis object
            job_analysis = JobAnalysis(
                job_title=basic_info.get("job_title", ""),
                company=basic_info.get("company", ""),
                location=basic_info.get("location"),
                job_type=basic_info.get("job_type"),
                experience_level=basic_info.get("experience_level"),
                salary_range=basic_info.get("salary_range"),
                required_skills=required_skills,
                preferred_skills=preferred_skills,
                responsibilities=responsibilities,
                requirements=requirements,
                company_culture=company_info.get("culture"),
                benefits=benefits,
                keywords=keywords,
                ats_keywords=ats_keywords,
                analysis_confidence=confidence
            )
            
            execution_time = time.time() - start_time
            
            result = {
                "job_analysis": job_analysis,
                "analysis_confidence": confidence,
                "execution_time": execution_time,
                "status": "success"
            }
            
            self.log_execution(input_data, result, execution_time)
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            self.logger.error(f"Job analysis failed: {e}")
            return {
                "job_analysis": None,
                "analysis_confidence": 0.0,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e)
            }
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input contains job description"""
        return "job_description" in input_data and len(input_data["job_description"].strip()) > 50
    
    def _extract_basic_info(self, job_description: str) -> Dict[str, Any]:
        """Extract basic job information using LLM"""
        prompt = f"""
        Extract basic job information from the following job description. Return a JSON object with these fields:
        - job_title: The job title/position
        - company: Company name
        - location: Job location (if mentioned)
        - job_type: Employment type (full-time, part-time, contract, remote, etc.)
        - experience_level: Required experience level (entry, mid, senior, etc.)
        - salary_range: Salary range if mentioned
        
        Job description:
        {job_description[:1500]}
        
        Return only the JSON object, no other text.
        """
        
        try:
            response = self.llm.invoke(prompt)
            basic_info = json.loads(response.content)
            return basic_info
        except Exception as e:
            self.logger.warning(f"Failed to extract basic info with LLM: {e}")
            return self._extract_basic_info_regex(job_description)
    
    def _extract_basic_info_regex(self, job_description: str) -> Dict[str, Any]:
        """Fallback basic info extraction using regex"""
        # Try to extract job title (usually in the first few lines)
        lines = job_description.split('\n')
        job_title = lines[0].strip() if lines else "Unknown Position"
        
        # Look for common patterns
        location_patterns = [
            r'location[:\s]+([^,\n]+)',
            r'based in[:\s]+([^,\n]+)',
            r'(\w+,\s*\w{2})',  # City, State
        ]
        
        location = None
        for pattern in location_patterns:
            match = re.search(pattern, job_description, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                break
        
        # Look for job type keywords
        job_type = None
        type_keywords = {
            'full-time': ['full-time', 'full time', 'fulltime'],
            'part-time': ['part-time', 'part time', 'parttime'],
            'contract': ['contract', 'contractor', 'freelance'],
            'remote': ['remote', 'work from home', 'telecommute'],
            'hybrid': ['hybrid', 'flexible']
        }
        
        for job_type_key, keywords in type_keywords.items():
            for keyword in keywords:
                if keyword.lower() in job_description.lower():
                    job_type = job_type_key
                    break
            if job_type:
                break
        
        return {
            "job_title": job_title,
            "company": "Company Name Not Found",
            "location": location,
            "job_type": job_type,
            "experience_level": None,
            "salary_range": None
        }
    
    def _extract_required_skills(self, job_description: str) -> List[str]:
        """Extract required skills using LLM"""
        prompt = f"""
        Extract required skills from this job description. Focus on technical skills, 
        programming languages, frameworks, tools, and hard skills that are explicitly 
        marked as required or essential.
        
        Return a JSON array of skill names.
        
        Job description:
        {job_description}
        
        Return only the JSON array, no other text.
        """
        
        try:
            response = self.llm.invoke(prompt)
            skills = json.loads(response.content)
            return skills if isinstance(skills, list) else []
        except Exception as e:
            self.logger.warning(f"Failed to extract required skills: {e}")
            return self._extract_skills_regex(job_description, "required")
    
    def _extract_preferred_skills(self, job_description: str) -> List[str]:
        """Extract preferred/nice-to-have skills using LLM"""
        prompt = f"""
        Extract preferred, nice-to-have, or bonus skills from this job description. 
        Focus on skills that are mentioned as preferred, nice to have, bonus, or plus.
        
        Return a JSON array of skill names.
        
        Job description:
        {job_description}
        
        Return only the JSON array, no other text. If none found, return [].
        """
        
        try:
            response = self.llm.invoke(prompt)
            skills = json.loads(response.content)
            return skills if isinstance(skills, list) else []
        except Exception as e:
            self.logger.warning(f"Failed to extract preferred skills: {e}")
            return self._extract_skills_regex(job_description, "preferred")
    
    def _extract_skills_regex(self, job_description: str, skill_type: str) -> List[str]:
        """Fallback skill extraction using regex patterns"""
        skills = []
        
        # Common technical skills patterns
        tech_skills = [
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'Go', 'Rust',
            'React', 'Angular', 'Vue', 'Node.js', 'Django', 'Flask', 'Express',
            'SQL', 'PostgreSQL', 'MySQL', 'MongoDB', 'Redis',
            'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes',
            'Git', 'Linux', 'Bash', 'REST API', 'GraphQL'
        ]
        
        for skill in tech_skills:
            if skill.lower() in job_description.lower():
                skills.append(skill)
        
        return skills[:10]  # Limit to top 10
    
    def _extract_responsibilities(self, job_description: str) -> List[str]:
        """Extract job responsibilities using LLM"""
        prompt = f"""
        Extract the main job responsibilities and duties from this job description.
        Focus on what the person will actually be doing day-to-day.
        
        Return a JSON array of responsibility statements.
        
        Job description:
        {job_description}
        
        Return only the JSON array, no other text.
        """
        
        try:
            response = self.llm.invoke(prompt)
            responsibilities = json.loads(response.content)
            return responsibilities if isinstance(responsibilities, list) else []
        except Exception as e:
            self.logger.warning(f"Failed to extract responsibilities: {e}")
            return self._extract_responsibilities_regex(job_description)
    
    def _extract_responsibilities_regex(self, job_description: str) -> List[str]:
        """Fallback responsibility extraction using regex"""
        responsibilities = []
        
        # Look for bullet points or numbered lists
        bullet_patterns = [
            r'[•·*-]\s*(.+)',
            r'\d+\.\s*(.+)',
            r'^\s*[-*•]\s*(.+)$'
        ]
        
        lines = job_description.split('\n')
        for line in lines:
            for pattern in bullet_patterns:
                match = re.search(pattern, line.strip())
                if match and len(match.group(1)) > 20:  # Substantial content
                    responsibilities.append(match.group(1).strip())
        
        return responsibilities[:10]  # Limit to top 10
    
    def _extract_detailed_requirements(self, job_description: str) -> List[JobRequirement]:
        """Extract detailed requirements with importance levels"""
        prompt = f"""
        Extract detailed requirements from this job description. For each requirement,
        determine if it's "required", "preferred", or "nice-to-have".
        
        Return a JSON array of objects with these fields:
        - category: Type of requirement (education, experience, skills, etc.)
        - requirement: The actual requirement
        - importance: "required", "preferred", or "nice-to-have"
        - weight: Numeric weight from 0.1 to 1.0
        
        Job description:
        {job_description}
        
        Return only the JSON array, no other text.
        """
        
        try:
            response = self.llm.invoke(prompt)
            requirements_data = json.loads(response.content)
            
            return [
                JobRequirement(
                    category=req.get("category", "general"),
                    requirement=req.get("requirement", ""),
                    importance=req.get("importance", "required"),
                    weight=req.get("weight", 1.0)
                )
                for req in requirements_data
            ]
        except Exception as e:
            self.logger.warning(f"Failed to extract detailed requirements: {e}")
            return []
    
    def _extract_company_info(self, job_description: str) -> Dict[str, Any]:
        """Extract company culture and information"""
        prompt = f"""
        Extract information about company culture, values, and work environment 
        from this job description.
        
        Return a JSON object with:
        - culture: Description of company culture
        
        Job description:
        {job_description}
        
        Return only the JSON object, no other text. If no culture info found, return {{"culture": null}}.
        """
        
        try:
            response = self.llm.invoke(prompt)
            company_info = json.loads(response.content)
            return company_info
        except Exception as e:
            self.logger.warning(f"Failed to extract company info: {e}")
            return {"culture": None}
    
    def _extract_benefits(self, job_description: str) -> List[str]:
        """Extract benefits and perks"""
        prompt = f"""
        Extract benefits, perks, and compensation details from this job description.
        
        Return a JSON array of benefit descriptions.
        
        Job description:
        {job_description}
        
        Return only the JSON array, no other text. If no benefits found, return [].
        """
        
        try:
            response = self.llm.invoke(prompt)
            benefits = json.loads(response.content)
            return benefits if isinstance(benefits, list) else []
        except Exception as e:
            self.logger.warning(f"Failed to extract benefits: {e}")
            return []
    
    def _extract_keywords(self, job_description: str) -> List[str]:
        """Extract important keywords for general matching with enhanced coverage"""
        prompt = f"""
        Extract ALL important keywords and phrases from this job description that should appear in an optimized resume. 
        This includes but is not limited to:
        
        1. Technical skills and technologies
        2. Programming languages and frameworks  
        3. Methodologies and processes
        4. Job responsibilities and functions
        5. Required qualifications and education
        6. Industry-specific terms
        7. Company-specific processes
        8. Soft skills and competencies
        9. Experience requirements
        10. Tools and platforms
        
        Be comprehensive - extract 25+ keywords that are critical for ATS matching.
        
        Job description:
        {job_description}
        
        Return a JSON array of keywords. Include everything that might be searched for by an ATS system.
        Return only the JSON array, no other text.
        """
        
        try:
            response = self.llm.invoke(prompt)
            keywords = json.loads(response.content)
            
            # Combine with comprehensive extraction
            comprehensive_keywords = self._comprehensive_keyword_extraction(job_description)
            
            # Merge and deduplicate
            all_keywords = list(set((keywords if isinstance(keywords, list) else []) + comprehensive_keywords))
            
            return all_keywords[:30]  # Return top 30 general keywords
        except Exception as e:
            self.logger.warning(f"Failed to extract keywords with LLM: {e}")
            return self._comprehensive_keyword_extraction(job_description)[:30]
    
    def _extract_ats_keywords(self, job_description: str) -> List[str]:
        """Extract comprehensive ATS-specific keywords for maximum ATS compatibility"""
        prompt = f"""
        Extract EVERY possible keyword that an ATS system might scan for from this job description. 
        This is critical for resume optimization - we need maximum keyword coverage.
        
        Extract ALL of these categories:
        1. TECHNICAL SKILLS: Programming languages, frameworks, tools, technologies, software
        2. METHODOLOGIES: Agile, Scrum, DevOps, SDLC, CI/CD, etc.
        3. JOB FUNCTIONS: Development, testing, design, implementation, maintenance, etc.
        4. EXPERIENCE REQUIREMENTS: Years of experience, education levels, certifications
        5. INDUSTRY TERMS: Domain-specific terminology, company processes, role-specific terms
        6. SOFT SKILLS: Communication, leadership, collaboration, problem-solving, etc.
        7. QUALIFICATIONS: Degree types, specific requirements, licensing
        8. TOOLS & PLATFORMS: IDEs, databases, cloud platforms, operating systems
        9. BUSINESS TERMS: Company names, project types, business functions
        10. ACTION WORDS: Key verbs that describe responsibilities and achievements
        
        Be extremely comprehensive - include:
        - Exact phrases as they appear (e.g., "Software Development Life Cycle" AND "SDLC")
        - Technology versions (e.g., "HTML5", "CSS3")
        - Compound terms (e.g., "Object-oriented programming", "Full-stack development")
        - Company-specific terms and processes
        - Educational requirements (e.g., "Bachelor's Degree", "Computer Science")
        - Experience levels (e.g., "2 years experience", "Senior level")
        
        Job description:
        {job_description}
        
        Return a JSON array with 30+ keywords. Include EVERYTHING that might be relevant for ATS matching.
        Return only the JSON array, no other text.
        """
        
        try:
            response = self.llm.invoke(prompt)
            keywords = json.loads(response.content)
            
            # Add comprehensive fallback extraction
            fallback_keywords = self._comprehensive_keyword_extraction(job_description)
            
            # Combine and deduplicate
            all_keywords = list(set((keywords if isinstance(keywords, list) else []) + fallback_keywords))
            
            return all_keywords
        except Exception as e:
            self.logger.warning(f"Failed to extract ATS keywords with LLM: {e}")
            return self._comprehensive_keyword_extraction(job_description)
    
    def _comprehensive_keyword_extraction(self, job_description: str) -> List[str]:
        """Comprehensive keyword extraction using multiple strategies for maximum ATS coverage"""
        keywords = []
        text = job_description.lower()
        original_text = job_description
        
        # 1. TECHNICAL SKILLS AND TECHNOLOGIES (Expanded)
        tech_skills = [
            # Programming Languages
            'C#', 'Java', 'JavaScript', 'TypeScript', 'Python', 'C++', 'C', 'Go', 'Rust',
            'PHP', 'Ruby', 'Swift', 'Kotlin', 'Scala', 'R', 'MATLAB', 'VB.NET',
            
            # Web Technologies
            'HTML', 'HTML5', 'CSS', 'CSS3', 'React', 'Angular', 'Vue', 'Vue.js',
            'Node.js', 'Express', 'jQuery', 'Bootstrap', 'Sass', 'LESS',
            'ASP.NET', 'MVC', 'Web API', 'REST', 'GraphQL', 'SOAP',
            
            # Frameworks and Libraries
            'Entity Framework', 'EF', 'Django', 'Flask', 'Spring', 'Hibernate',
            '.NET', '.NET Core', '.NET Framework', 'WPF', 'WinForms',
            
            # Databases
            'SQL', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQLite',
            'Oracle', 'SQL Server', 'NoSQL', 'T-SQL', 'PL/SQL',
            
            # Cloud Platforms
            'AWS', 'Azure', 'GCP', 'Google Cloud', 'Azure DevOps',
            'Microsoft Azure', 'Amazon Web Services',
            
            # DevOps and Tools
            'Docker', 'Kubernetes', 'Jenkins', 'Git', 'GitHub', 'GitLab',
            'CI/CD', 'DevOps', 'Terraform', 'Ansible', 'Chef', 'Puppet',
            
            # Operating Systems
            'Linux', 'Windows', 'Unix', 'macOS', 'Ubuntu', 'CentOS',
            
            # Development Tools
            'Visual Studio', 'VS Code', 'IntelliJ', 'Eclipse', 'Xcode',
            'Postman', 'Swagger', 'JIRA', 'Confluence', 'Slack'
        ]
        
        # 2. METHODOLOGIES AND PROCESSES
        methodologies = [
            'Agile', 'Scrum', 'Kanban', 'Waterfall', 'DevOps', 'CI/CD',
            'SDLC', 'Software Development Life Cycle', 'Test Driven Development',
            'TDD', 'BDD', 'Behavior Driven Development', 'Pair Programming',
            'Code Review', 'Version Control', 'Release Management'
        ]
        
        # 3. JOB FUNCTIONS AND RESPONSIBILITIES
        job_functions = [
            'Software Development', 'Full Stack Development', 'Frontend Development',
            'Backend Development', 'Web Development', 'Application Development',
            'Software Engineering', 'Software Design', 'System Design',
            'Database Design', 'API Development', 'Microservices',
            'Requirements Gathering', 'Technical Documentation',
            'Code Refactoring', 'Performance Optimization', 'Debugging',
            'Testing', 'Unit Testing', 'Integration Testing', 'System Testing',
            'User Acceptance Testing', 'Quality Assurance', 'QA',
            'Troubleshooting', 'Bug Fixing', 'Maintenance', 'Support'
        ]
        
        # 4. SOFT SKILLS AND INTERPERSONAL SKILLS
        soft_skills = [
            'Communication', 'Written Communication', 'Oral Communication',
            'Verbal Communication', 'Team Collaboration', 'Teamwork',
            'Leadership', 'Problem Solving', 'Critical Thinking',
            'Analytical Skills', 'Attention to Detail', 'Time Management',
            'Project Management', 'Mentoring', 'Training', 'Presentation Skills'
        ]
        
        # 5. EDUCATION AND QUALIFICATIONS
        education_terms = [
            "Bachelor's Degree", "Bachelor's", "Bachelor Degree", "BS", "BA",
            "Master's Degree", "Master's", "Master Degree", "MS", "MA",
            "Computer Science", "Software Engineering", "Information Technology",
            "IT", "Engineering", "Mathematics", "Computer Engineering"
        ]
        
        # 6. EXPERIENCE LEVELS AND YEARS
        experience_patterns = [
            r'(\d+)\s*years?\s*(?:of\s*)?experience',
            r'(\d+)\+\s*years?',
            r'minimum\s*(\d+)\s*years?',
            r'at\s*least\s*(\d+)\s*years?'
        ]
        
        # Extract all categories
        all_terms = tech_skills + methodologies + job_functions + soft_skills + education_terms
        
        for term in all_terms:
            # Check for exact matches (case-insensitive)
            if term.lower() in text:
                keywords.append(term)
            
            # Check for variations and partial matches
            term_variations = [
                term.replace('.', ''),  # Remove dots
                term.replace('#', 'Sharp'),  # C# -> CSharp
                term.replace('-', ' '),  # Multi-word terms
                term.replace(' ', ''),   # Remove spaces
            ]
            
            for variation in term_variations:
                if variation.lower() in text and variation not in keywords:
                    keywords.append(variation)
        
        # 7. EXTRACT EXPERIENCE YEARS
        for pattern in experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                keywords.extend([f"{match} years experience", f"{match} years", f"{match}+ years"])
        
        # 8. EXTRACT PROPER NOUNS AND CAPITALIZED TERMS
        # These are often company names, technologies, or specific terms
        proper_nouns = re.findall(r'\b[A-Z][a-zA-Z]*(?:\s+[A-Z][a-zA-Z]*)*\b', original_text)
        for noun in proper_nouns:
            if len(noun) > 2 and noun not in keywords:
                keywords.append(noun)
        
        # 9. EXTRACT ACRONYMS
        acronyms = re.findall(r'\b[A-Z]{2,}\b', original_text)
        keywords.extend(acronyms)
        
        # 10. EXTRACT QUOTED TERMS (often important requirements)
        quoted_terms = re.findall(r'"([^"]+)"', original_text)
        quoted_terms.extend(re.findall(r"'([^']+)'", original_text))
        keywords.extend(quoted_terms)
        
        # 11. EXTRACT BULLETED OR NUMBERED REQUIREMENTS
        bullet_requirements = []
        lines = original_text.split('\n')
        for line in lines:
            # Match bullet points or numbers
            if re.match(r'^\s*[•·*\-\d+\.]\s*', line):
                # Extract key terms from the line
                clean_line = re.sub(r'^\s*[•·*\-\d+\.]\s*', '', line).strip()
                if len(clean_line) > 10:  # Substantial content
                    # Extract key phrases from requirements
                    key_phrases = self._extract_key_phrases(clean_line)
                    bullet_requirements.extend(key_phrases)
        
        keywords.extend(bullet_requirements)
        
        # 12. DOMAIN-SPECIFIC EXTRACTION
        # Look for specific patterns in the job description
        if 'clinical' in text or 'medical' in text or 'healthcare' in text:
            keywords.extend(['Clinical Trials', 'Medical Therapeutics', 'Healthcare', 'Clinical Research'])
        
        if 'medpace' in text.lower():
            keywords.append('Medpace')
        
        # 13. CLEAN AND DEDUPLICATE
        # Remove duplicates and clean up
        cleaned_keywords = []
        seen = set()
        
        for keyword in keywords:
            if isinstance(keyword, str):
                cleaned = keyword.strip()
                if cleaned and len(cleaned) > 1 and cleaned.lower() not in seen:
                    cleaned_keywords.append(cleaned)
                    seen.add(cleaned.lower())
        
        return cleaned_keywords[:50]  # Return top 50 keywords
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from a text line"""
        phrases = []
        
        # Look for technical terms and important phrases
        # Split by common delimiters but keep meaningful phrases
        potential_phrases = re.split(r'[,;\.]+', text)
        
        for phrase in potential_phrases:
            phrase = phrase.strip()
            if len(phrase) > 3 and len(phrase) < 50:  # Reasonable phrase length
                # Check if it contains important keywords
                if any(tech in phrase.lower() for tech in ['develop', 'design', 'implement', 'experience', 'skill', 'knowledge']):
                    phrases.append(phrase)
        
        return phrases
    
    def _calculate_analysis_confidence(self, basic_info: Dict, required_skills: List,
                                     responsibilities: List, requirements: List) -> float:
        """Calculate analysis confidence score"""
        score = 0.0
        max_score = 100.0
        
        # Basic info (30 points)
        if basic_info.get("job_title"):
            score += 15
        if basic_info.get("company"):
            score += 10
        if basic_info.get("location"):
            score += 5
        
        # Skills (25 points)
        if required_skills:
            score += min(25, len(required_skills) * 5)
        
        # Responsibilities (25 points)
        if responsibilities:
            score += min(25, len(responsibilities) * 3)
        
        # Requirements (20 points)
        if requirements:
            score += min(20, len(requirements) * 4)
        
        return min(score / max_score, 1.0)
