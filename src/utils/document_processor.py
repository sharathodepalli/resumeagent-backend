"""
Document processing utilities for SmartResume Agent System
"""
import os
import tempfile
from typing import Optional, Union
from pathlib import Path
import PyPDF2
from docx import Document
import logging

from ..config import settings


logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Handles document processing operations"""
    
    @staticmethod
    def extract_text_from_file(file_path: Union[str, Path]) -> str:
        """
        Extract text from various file formats
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text content
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower()
        
        try:
            if file_extension == '.pdf':
                return DocumentProcessor._extract_from_pdf(file_path)
            elif file_extension == '.docx':
                return DocumentProcessor._extract_from_docx(file_path)
            elif file_extension == '.txt':
                return DocumentProcessor._extract_from_txt(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        except Exception as e:
            logger.error(f"Failed to extract text from {file_path}: {e}")
            raise
    
    @staticmethod
    def _extract_from_pdf(file_path: Path) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"Failed to extract text from PDF {file_path}: {e}")
            raise
        
        return text.strip()
    
    @staticmethod
    def _extract_from_docx(file_path: Path) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = []
            
            for paragraph in doc.paragraphs:
                text.append(paragraph.text)
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text.append(cell.text)
            
            return "\n".join(text)
        except Exception as e:
            logger.error(f"Failed to extract text from DOCX {file_path}: {e}")
            raise
    
    @staticmethod
    def _extract_from_txt(file_path: Path) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read()
    
    @staticmethod
    def validate_file(file_path: Union[str, Path], max_size: Optional[int] = None) -> bool:
        """
        Validate file format and size
        
        Args:
            file_path: Path to the file
            max_size: Maximum file size in bytes
            
        Returns:
            True if file is valid
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            return False
        
        # Check file extension
        file_extension = file_path.suffix.lower().lstrip('.')
        if file_extension not in settings.allowed_file_types_list:
            return False
        
        # Check file size
        max_size = max_size or settings.max_file_size
        if file_path.stat().st_size > max_size:
            return False
        
        return True
    
    @staticmethod
    def save_temp_file(content: bytes, filename: str) -> str:
        """
        Save content to a temporary file
        
        Args:
            content: File content as bytes
            filename: Original filename
            
        Returns:
            Path to the temporary file
        """
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, filename)
        
        try:
            with open(temp_path, 'wb') as temp_file:
                temp_file.write(content)
            return temp_path
        except Exception as e:
            logger.error(f"Failed to save temporary file: {e}")
            raise


class ResumeDocumentGenerator:
    """Generates resume documents in various formats"""
    
    def __init__(self, template_path: Optional[str] = None):
        self.template_path = template_path
    
    def generate_resume_docx(self, parsed_resume, optimized_content, output_path: str) -> str:
        """
        Generate a DOCX resume from parsed data
        
        Args:
            parsed_resume: ParsedResume object
            optimized_content: OptimizedContent object
            output_path: Path to save the generated resume
            
        Returns:
            Path to the generated file
        """
        try:
            # Create new document
            doc = Document()
            
            # Add header with contact info
            self._add_header(doc, parsed_resume.contact_info)
            
            # Add summary
            if optimized_content.optimized_summary:
                self._add_section(doc, "Professional Summary", optimized_content.optimized_summary)
            
            # Add experience
            if optimized_content.optimized_experience:
                self._add_experience_section(doc, optimized_content.optimized_experience)
            
            # Add skills
            if optimized_content.optimized_skills:
                self._add_skills_section(doc, optimized_content.optimized_skills)
            
            # Add education
            if parsed_resume.education:
                self._add_education_section(doc, parsed_resume.education)
            
            # Add projects
            if parsed_resume.projects:
                self._add_projects_section(doc, parsed_resume.projects)
            
            # Add certifications
            if parsed_resume.certifications:
                self._add_certifications_section(doc, parsed_resume.certifications)
            
            # Save document
            doc.save(output_path)
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to generate resume DOCX: {e}")
            raise
    
    def _add_header(self, doc, contact_info):
        """Add header with contact information"""
        # Name
        name_paragraph = doc.add_paragraph()
        name_run = name_paragraph.add_run(contact_info.name)
        name_run.bold = True
        name_run.font.size = 16
        name_paragraph.alignment = 1  # Center alignment
        
        # Contact details
        contact_paragraph = doc.add_paragraph()
        contact_details = []
        
        if contact_info.email:
            contact_details.append(contact_info.email)
        if contact_info.phone:
            contact_details.append(contact_info.phone)
        if contact_info.location:
            contact_details.append(contact_info.location)
        if contact_info.linkedin:
            contact_details.append(contact_info.linkedin)
        
        contact_text = " | ".join(contact_details)
        contact_paragraph.add_run(contact_text)
        contact_paragraph.alignment = 1  # Center alignment
        
        # Add spacing
        doc.add_paragraph()
    
    def _add_section(self, doc, title, content):
        """Add a section with title and content"""
        # Section title
        title_paragraph = doc.add_paragraph()
        title_run = title_paragraph.add_run(title.upper())
        title_run.bold = True
        title_run.font.size = 12
        
        # Section content
        content_paragraph = doc.add_paragraph(content)
        
        # Add spacing
        doc.add_paragraph()
    
    def _add_experience_section(self, doc, experiences):
        """Add experience section"""
        title_paragraph = doc.add_paragraph()
        title_run = title_paragraph.add_run("PROFESSIONAL EXPERIENCE")
        title_run.bold = True
        title_run.font.size = 12
        
        for exp in experiences:
            # Company and position
            exp_paragraph = doc.add_paragraph()
            exp_run = exp_paragraph.add_run(f"{exp.position} | {exp.company}")
            exp_run.bold = True
            
            # Dates and location
            if exp.start_date or exp.end_date or exp.location:
                date_info = []
                if exp.start_date:
                    date_info.append(exp.start_date)
                if exp.end_date:
                    date_info.append(f"to {exp.end_date}")
                elif exp.is_current:
                    date_info.append("to Present")
                if exp.location:
                    date_info.append(f"| {exp.location}")
                
                date_paragraph = doc.add_paragraph(" ".join(date_info))
            
            # Description
            for desc in exp.description:
                bullet_paragraph = doc.add_paragraph(f"• {desc}")
                bullet_paragraph.style = 'List Bullet'
        
        doc.add_paragraph()
    
    def _add_skills_section(self, doc, skills):
        """Add skills section"""
        title_paragraph = doc.add_paragraph()
        title_run = title_paragraph.add_run("TECHNICAL SKILLS")
        title_run.bold = True
        title_run.font.size = 12
        
        for skill_category in skills:
            skill_paragraph = doc.add_paragraph()
            category_run = skill_paragraph.add_run(f"{skill_category.category}: ")
            category_run.bold = True
            skill_paragraph.add_run(", ".join(skill_category.skills))
        
        doc.add_paragraph()
    
    def _add_education_section(self, doc, education):
        """Add education section"""
        title_paragraph = doc.add_paragraph()
        title_run = title_paragraph.add_run("EDUCATION")
        title_run.bold = True
        title_run.font.size = 12
        
        for edu in education:
            edu_paragraph = doc.add_paragraph()
            edu_text = f"{edu.degree}"
            if edu.field_of_study:
                edu_text += f" in {edu.field_of_study}"
            edu_text += f" | {edu.institution}"
            
            edu_run = edu_paragraph.add_run(edu_text)
            edu_run.bold = True
            
            if edu.gpa:
                gpa_paragraph = doc.add_paragraph(f"GPA: {edu.gpa}")
        
        doc.add_paragraph()
    
    def _add_projects_section(self, doc, projects):
        """Add projects section"""
        title_paragraph = doc.add_paragraph()
        title_run = title_paragraph.add_run("PROJECTS")
        title_run.bold = True
        title_run.font.size = 12
        
        for proj in projects:
            proj_paragraph = doc.add_paragraph()
            proj_run = proj_paragraph.add_run(proj.name)
            proj_run.bold = True
            
            if proj.technologies:
                tech_paragraph = doc.add_paragraph(f"Technologies: {', '.join(proj.technologies)}")
            
            desc_paragraph = doc.add_paragraph(proj.description)
        
        doc.add_paragraph()
    
    def _add_certifications_section(self, doc, certifications):
        """Add certifications section"""
        title_paragraph = doc.add_paragraph()
        title_run = title_paragraph.add_run("CERTIFICATIONS")
        title_run.bold = True
        title_run.font.size = 12
        
        for cert in certifications:
            cert_paragraph = doc.add_paragraph(f"• {cert}")
            cert_paragraph.style = 'List Bullet'
        
        doc.add_paragraph()
