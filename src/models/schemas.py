"""
Pydantic models for SmartResume Agent System
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr
from enum import Enum


class ProcessingStatus(str, Enum):
    """Processing status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FileType(str, Enum):
    """Supported file types"""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"


# User Profile Models
class UserProfile(BaseModel):
    """User profile data model"""
    user_id: str
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    summary: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    languages: List[str] = Field(default_factory=list)
    preferences: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Resume Models
class ContactInfo(BaseModel):
    """Contact information model"""
    name: str
    email: EmailStr
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None


class Education(BaseModel):
    """Education model"""
    institution: str
    degree: str
    field_of_study: Optional[str] = None
    gpa: Optional[float] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class Experience(BaseModel):
    """Work experience model"""
    company: str
    position: str
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    description: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)


class Project(BaseModel):
    """Project model"""
    name: str
    description: str
    technologies: List[str] = Field(default_factory=list)
    url: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class Skill(BaseModel):
    """Skill model"""
    category: str
    skills: List[str]
    proficiency: Optional[str] = None


class ParsedResume(BaseModel):
    """Parsed resume data model"""
    contact_info: ContactInfo
    summary: Optional[str] = None
    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    skills: List[Skill] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    languages: List[str] = Field(default_factory=list)
    raw_text: str
    parsing_confidence: float = 0.0


# Job Analysis Models
class JobRequirement(BaseModel):
    """Job requirement model"""
    category: str
    requirement: str
    importance: str  # "required", "preferred", "nice-to-have"
    weight: float = 1.0


class JobAnalysis(BaseModel):
    """Job analysis result model"""
    job_title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    salary_range: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    requirements: List[JobRequirement] = Field(default_factory=list)
    company_culture: Optional[str] = None
    benefits: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)
    ats_keywords: List[str] = Field(default_factory=list)
    analysis_confidence: float = 0.0


# Skill Matching Models
class SkillMatch(BaseModel):
    """Individual skill match model"""
    skill: str
    user_has: bool
    job_requires: bool
    importance: str
    match_score: float
    gap_analysis: Optional[str] = None


class SkillMatchResult(BaseModel):
    """Skill matching result model"""
    overall_match_score: float
    matched_skills: List[SkillMatch] = Field(default_factory=list)
    missing_critical_skills: List[str] = Field(default_factory=list)
    missing_preferred_skills: List[str] = Field(default_factory=list)
    additional_skills: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


# Content Optimization Models
class OptimizedContent(BaseModel):
    """Optimized content model"""
    optimized_summary: str
    optimized_experience: List[Experience]
    optimized_skills: List[Skill]
    ats_score: float
    keyword_density: Dict[str, float] = Field(default_factory=dict)
    improvements: List[str] = Field(default_factory=list)


class CoverLetter(BaseModel):
    """Cover letter model"""
    content: str
    tone: str = "professional"
    length: str = "medium"
    personalization_score: float = 0.0


class LinkedInMessage(BaseModel):
    """LinkedIn message model"""
    content: str
    tone: str = "professional"
    length: str = "short"
    personalization_score: float = 0.0


# Quality Assurance Models
class QualityCheck(BaseModel):
    """Individual quality check model"""
    check_name: str
    passed: bool
    score: float
    issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class QualityAssessment(BaseModel):
    """Quality assessment result model"""
    overall_score: float
    ats_compliance_score: float
    content_quality_score: float
    formatting_score: float
    keyword_optimization_score: float
    checks: List[QualityCheck] = Field(default_factory=list)
    final_recommendations: List[str] = Field(default_factory=list)


# API Request/Response Models
class ResumeUploadRequest(BaseModel):
    """Resume upload request model"""
    job_description: str
    include_cover_letter: bool = True
    include_linkedin_message: bool = True
    user_preferences: Dict[str, Any] = Field(default_factory=dict)


class ProcessingResult(BaseModel):
    """Processing result model"""
    request_id: str
    status: ProcessingStatus
    parsed_resume: Optional[ParsedResume] = None
    job_analysis: Optional[JobAnalysis] = None
    skill_match: Optional[SkillMatchResult] = None
    optimized_content: Optional[OptimizedContent] = None
    cover_letter: Optional[CoverLetter] = None
    linkedin_message: Optional[LinkedInMessage] = None
    quality_assessment: Optional[QualityAssessment] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class ApplicationPackage(BaseModel):
    """Final application package model"""
    resume_file_path: str
    cover_letter_file_path: Optional[str] = None
    linkedin_message: Optional[str] = None
    processing_summary: ProcessingResult
    download_urls: Dict[str, str] = Field(default_factory=dict)
