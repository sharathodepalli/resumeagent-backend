"""
Enhanced File Utilities for Database-Integrated SmartResume System
Comprehensive file handling with support for multiple formats and database integration
"""
import os
import io
import logging
from typing import Optional, Union, BinaryIO
from pathlib import Path
import hashlib
import magic
import PyPDF2
import docx
from docx import Document
import chardet
import tempfile
import zipfile
import mimetypes

# Setup logging
logger = logging.getLogger(__name__)


class FileProcessingError(Exception):
    """Custom exception for file processing errors"""
    pass


class FileValidator:
    """Validates uploaded files for security and compatibility"""
    
    ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.doc', '.txt', '.rtf', '.odt'}
    ALLOWED_MIME_TYPES = {
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/msword',
        'text/plain',
        'application/rtf',
        'application/vnd.oasis.opendocument.text'
    }
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    @classmethod
    def validate_file(cls, file_content: bytes, filename: str) -> dict:
        """
        Validate file for security and compatibility
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            
        Returns:
            dict: Validation result with status and details
        """
        try:
            result = {
                'valid': True,
                'errors': [],
                'warnings': [],
                'file_info': {}
            }
            
            # Check file size
            if len(file_content) > cls.MAX_FILE_SIZE:
                result['valid'] = False
                result['errors'].append(f"File size {len(file_content)} exceeds maximum {cls.MAX_FILE_SIZE}")
            
            # Check file extension
            file_ext = Path(filename).suffix.lower()
            if file_ext not in cls.ALLOWED_EXTENSIONS:
                result['valid'] = False
                result['errors'].append(f"File extension {file_ext} not allowed")
            
            # Detect MIME type
            try:
                mime_type = magic.from_buffer(file_content, mime=True)
                result['file_info']['mime_type'] = mime_type
                
                if mime_type not in cls.ALLOWED_MIME_TYPES:
                    result['valid'] = False
                    result['errors'].append(f"MIME type {mime_type} not allowed")
            except Exception as e:
                logger.warning(f"Could not detect MIME type: {e}")
                result['warnings'].append("Could not verify file type")
            
            # Check for malicious content patterns
            malicious_patterns = [
                b'<script',
                b'javascript:',
                b'vbscript:',
                b'<?php',
                b'<%',
                b'<object',
                b'<embed'
            ]
            
            for pattern in malicious_patterns:
                if pattern in file_content.lower():
                    result['valid'] = False
                    result['errors'].append("Potentially malicious content detected")
                    break
            
            # Additional file-specific validation
            if file_ext == '.pdf':
                cls._validate_pdf(file_content, result)
            elif file_ext in ['.docx', '.doc']:
                cls._validate_docx(file_content, result)
            
            # Generate file hash
            result['file_info']['sha256'] = hashlib.sha256(file_content).hexdigest()
            result['file_info']['size'] = len(file_content)
            result['file_info']['extension'] = file_ext
            
            return result
            
        except Exception as e:
            logger.error(f"File validation error: {e}")
            return {
                'valid': False,
                'errors': [f"Validation error: {str(e)}"],
                'warnings': [],
                'file_info': {}
            }
    
    @classmethod
    def _validate_pdf(cls, file_content: bytes, result: dict):
        """Validate PDF specific content"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            
            # Check if PDF is encrypted
            if pdf_reader.is_encrypted:
                result['valid'] = False
                result['errors'].append("Encrypted PDFs are not supported")
            
            # Check page count
            page_count = len(pdf_reader.pages)
            if page_count > 50:
                result['warnings'].append(f"Large PDF with {page_count} pages may take longer to process")
            
            result['file_info']['pages'] = page_count
            
        except Exception as e:
            logger.warning(f"PDF validation error: {e}")
            result['warnings'].append("Could not fully validate PDF structure")
    
    @classmethod
    def _validate_docx(cls, file_content: bytes, result: dict):
        """Validate DOCX specific content"""
        try:
            # Check if it's a valid ZIP file (DOCX is ZIP-based)
            with zipfile.ZipFile(io.BytesIO(file_content), 'r') as zip_file:
                # Check for required DOCX files
                required_files = ['word/document.xml', '[Content_Types].xml']
                for req_file in required_files:
                    if req_file not in zip_file.namelist():
                        result['warnings'].append("Document may not be a valid DOCX file")
                        break
            
        except Exception as e:
            logger.warning(f"DOCX validation error: {e}")
            result['warnings'].append("Could not fully validate DOCX structure")


class TextExtractor:
    """Extracts text from various file formats"""
    
    @staticmethod
    def extract_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            
            if pdf_reader.is_encrypted:
                raise FileProcessingError("Cannot process encrypted PDF files")
            
            text_parts = []
            for page in pdf_reader.pages:
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_parts.append(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting text from PDF page: {e}")
                    continue
            
            full_text = '\n'.join(text_parts)
            
            if not full_text.strip():
                raise FileProcessingError("No readable text found in PDF")
            
            return full_text
            
        except FileProcessingError:
            raise
        except Exception as e:
            logger.error(f"PDF text extraction error: {e}")
            raise FileProcessingError(f"Failed to extract text from PDF: {str(e)}")
    
    @staticmethod
    def extract_from_docx(file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(io.BytesIO(file_content))
            
            text_parts = []
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_parts.append(' | '.join(row_text))
            
            full_text = '\n'.join(text_parts)
            
            if not full_text.strip():
                raise FileProcessingError("No readable text found in DOCX")
            
            return full_text
            
        except FileProcessingError:
            raise
        except Exception as e:
            logger.error(f"DOCX text extraction error: {e}")
            raise FileProcessingError(f"Failed to extract text from DOCX: {str(e)}")
    
    @staticmethod
    def extract_from_doc(file_content: bytes) -> str:
        """Extract text from legacy DOC file"""
        try:
            # For legacy DOC files, we'll try to use python-docx2txt if available
            # Otherwise, return an error message
            try:
                import docx2txt
                
                # Save to temporary file and extract
                with tempfile.NamedTemporaryFile(suffix='.doc', delete=False) as temp_file:
                    temp_file.write(file_content)
                    temp_file.flush()
                    
                    text = docx2txt.process(temp_file.name)
                    os.unlink(temp_file.name)
                    
                    if not text.strip():
                        raise FileProcessingError("No readable text found in DOC file")
                    
                    return text
                    
            except ImportError:
                raise FileProcessingError("Legacy DOC format not supported. Please convert to DOCX or PDF.")
                
        except FileProcessingError:
            raise
        except Exception as e:
            logger.error(f"DOC text extraction error: {e}")
            raise FileProcessingError(f"Failed to extract text from DOC: {str(e)}")
    
    @staticmethod
    def extract_from_txt(file_content: bytes) -> str:
        """Extract text from plain text file"""
        try:
            # Detect encoding
            encoding_result = chardet.detect(file_content)
            encoding = encoding_result.get('encoding', 'utf-8')
            
            if encoding is None:
                encoding = 'utf-8'
            
            try:
                text = file_content.decode(encoding)
            except UnicodeDecodeError:
                # Fallback to utf-8 with error handling
                text = file_content.decode('utf-8', errors='replace')
            
            if not text.strip():
                raise FileProcessingError("Text file is empty")
            
            return text
            
        except FileProcessingError:
            raise
        except Exception as e:
            logger.error(f"Text file processing error: {e}")
            raise FileProcessingError(f"Failed to process text file: {str(e)}")
    
    @staticmethod
    def extract_from_rtf(file_content: bytes) -> str:
        """Extract text from RTF file"""
        try:
            # For RTF files, we'll try to use striprtf if available
            try:
                from striprtf.striprtf import rtf_to_text
                
                # Decode RTF content
                rtf_text = file_content.decode('utf-8', errors='replace')
                text = rtf_to_text(rtf_text)
                
                if not text.strip():
                    raise FileProcessingError("No readable text found in RTF file")
                
                return text
                
            except ImportError:
                raise FileProcessingError("RTF format not supported. Please convert to DOCX, PDF, or TXT.")
                
        except FileProcessingError:
            raise
        except Exception as e:
            logger.error(f"RTF text extraction error: {e}")
            raise FileProcessingError(f"Failed to extract text from RTF: {str(e)}")


def extract_text_from_file(file_content: Union[bytes, BinaryIO], filename: str) -> str:
    """
    Main function to extract text from uploaded files
    
    Args:
        file_content: File content as bytes or file-like object
        filename: Original filename with extension
        
    Returns:
        str: Extracted text content
        
    Raises:
        FileProcessingError: If file processing fails
    """
    try:
        # Handle file-like objects
        if hasattr(file_content, 'read'):
            file_content = file_content.read()
        
        if not isinstance(file_content, bytes):
            raise FileProcessingError("Invalid file content type")
        
        # Validate file
        validation_result = FileValidator.validate_file(file_content, filename)
        
        if not validation_result['valid']:
            error_msg = "; ".join(validation_result['errors'])
            raise FileProcessingError(f"File validation failed: {error_msg}")
        
        # Log warnings
        for warning in validation_result['warnings']:
            logger.warning(f"File processing warning: {warning}")
        
        # Determine file type and extract text
        file_ext = Path(filename).suffix.lower()
        
        if file_ext == '.pdf':
            text = TextExtractor.extract_from_pdf(file_content)
        elif file_ext == '.docx':
            text = TextExtractor.extract_from_docx(file_content)
        elif file_ext == '.doc':
            text = TextExtractor.extract_from_doc(file_content)
        elif file_ext == '.txt':
            text = TextExtractor.extract_from_txt(file_content)
        elif file_ext == '.rtf':
            text = TextExtractor.extract_from_rtf(file_content)
        elif file_ext == '.odt':
            raise FileProcessingError("ODT format not yet supported. Please convert to DOCX or PDF.")
        else:
            raise FileProcessingError(f"Unsupported file format: {file_ext}")
        
        # Clean and validate extracted text
        text = clean_extracted_text(text)
        
        if len(text.strip()) < 50:
            raise FileProcessingError("Extracted text is too short (minimum 50 characters required)")
        
        logger.info(f"Successfully extracted {len(text)} characters from {filename}")
        
        return text
        
    except FileProcessingError:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing file {filename}: {e}")
        raise FileProcessingError(f"Failed to process file: {str(e)}")


def clean_extracted_text(text: str) -> str:
    """
    Clean and normalize extracted text
    
    Args:
        text: Raw extracted text
        
    Returns:
        str: Cleaned text
    """
    try:
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove control characters but keep newlines and tabs
        cleaned_chars = []
        for char in text:
            if char.isprintable() or char in ['\n', '\t']:
                cleaned_chars.append(char)
            else:
                cleaned_chars.append(' ')
        
        text = ''.join(cleaned_chars)
        
        # Normalize line breaks
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove excessive newlines
        lines = text.split('\n')
        cleaned_lines = []
        prev_empty = False
        
        for line in lines:
            line = line.strip()
            if line:
                cleaned_lines.append(line)
                prev_empty = False
            elif not prev_empty:
                cleaned_lines.append('')
                prev_empty = True
        
        # Join lines back
        text = '\n'.join(cleaned_lines).strip()
        
        return text
        
    except Exception as e:
        logger.warning(f"Error cleaning text: {e}")
        return text  # Return original text if cleaning fails


def generate_file_hash(file_content: bytes) -> str:
    """
    Generate SHA-256 hash of file content
    
    Args:
        file_content: File content as bytes
        
    Returns:
        str: SHA-256 hash
    """
    return hashlib.sha256(file_content).hexdigest()


def get_file_info(file_content: bytes, filename: str) -> dict:
    """
    Get comprehensive file information
    
    Args:
        file_content: File content as bytes
        filename: Original filename
        
    Returns:
        dict: File information
    """
    try:
        file_info = {
            'filename': filename,
            'size': len(file_content),
            'extension': Path(filename).suffix.lower(),
            'sha256': generate_file_hash(file_content)
        }
        
        # Try to detect MIME type
        try:
            file_info['mime_type'] = magic.from_buffer(file_content, mime=True)
        except:
            file_info['mime_type'] = mimetypes.guess_type(filename)[0]
        
        # Get human-readable size
        size = len(file_content)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                file_info['size_human'] = f"{size:.1f} {unit}"
                break
            size /= 1024
        
        return file_info
        
    except Exception as e:
        logger.error(f"Error getting file info: {e}")
        return {
            'filename': filename,
            'size': len(file_content),
            'extension': Path(filename).suffix.lower(),
            'error': str(e)
        }


def save_uploaded_file(file_content: bytes, filename: str, upload_dir: str = "uploads") -> str:
    """
    Save uploaded file to disk (for debugging or backup purposes)
    
    Args:
        file_content: File content as bytes
        filename: Original filename
        upload_dir: Directory to save file
        
    Returns:
        str: Path to saved file
    """
    try:
        # Create upload directory if it doesn't exist
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename to avoid conflicts
        file_hash = generate_file_hash(file_content)[:8]
        safe_filename = f"{file_hash}_{filename}"
        file_path = os.path.join(upload_dir, safe_filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        logger.info(f"Saved uploaded file: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Error saving uploaded file: {e}")
        raise FileProcessingError(f"Failed to save file: {str(e)}")


# Example usage and testing
if __name__ == "__main__":
    # Test file processing with a sample text file
    sample_text = "This is a sample resume text for testing."
    sample_bytes = sample_text.encode('utf-8')
    
    try:
        extracted_text = extract_text_from_file(sample_bytes, "sample.txt")
        print(f"Extracted text: {extracted_text}")
        
        file_info = get_file_info(sample_bytes, "sample.txt")
        print(f"File info: {file_info}")
        
    except FileProcessingError as e:
        print(f"File processing error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
