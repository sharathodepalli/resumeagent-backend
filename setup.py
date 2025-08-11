#!/usr/bin/env python3
"""
Setup and test script for SmartResume Agent System
"""
import os
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")


def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)


def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("📝 Creating .env file from template...")
        env_file.write_text(env_example.read_text())
        print("✅ .env file created. Please update with your API keys.")
        return False
    elif not env_file.exists():
        print("⚠️  No .env file found. Please create one with your API keys.")
        return False
    return True


def test_imports():
    """Test if all imports work correctly"""
    print("🧪 Testing imports...")
    try:
        # Add current directory to Python path
        sys.path.insert(0, str(Path.cwd()))
        
        from src.config import settings
        from src.models.schemas import ParsedResume
        from src.agents.resume_parser import ResumeParserAgent
        from src.utils.document_processor import DocumentProcessor
        
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False


def test_resume_parser():
    """Test the resume parser with sample data"""
    print("🧪 Testing ResumeParser agent...")
    try:
        sys.path.insert(0, str(Path.cwd()))
        from src.agents.resume_parser import ResumeParserAgent
        
        # Sample resume text
        sample_resume = """
        Jane Smith
        Data Scientist
        jane.smith@email.com
        (555) 987-6543
        San Francisco, CA
        
        SUMMARY
        Experienced data scientist with expertise in machine learning and statistical analysis.
        
        EXPERIENCE
        Senior Data Scientist | DataCorp | 2020 - Present
        - Developed predictive models improving accuracy by 25%
        - Led data science initiatives for customer segmentation
        
        EDUCATION
        Master of Science in Data Science | Stanford University | 2018 - 2020
        
        SKILLS
        Programming: Python, R, SQL
        ML Libraries: scikit-learn, TensorFlow, PyTorch
        """
        
        parser = ResumeParserAgent()
        result = parser.execute({"resume_text": sample_resume})
        
        if result["status"] == "success":
            print("✅ ResumeParser test successful")
            print(f"   Parsing confidence: {result['parsing_confidence']:.2f}")
            parsed = result["parsed_resume"]
            print(f"   Extracted name: {parsed.contact_info.name}")
            print(f"   Extracted email: {parsed.contact_info.email}")
            print(f"   Experience entries: {len(parsed.experience)}")
            print(f"   Education entries: {len(parsed.education)}")
            return True
        else:
            print(f"❌ ResumeParser test failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ ResumeParser test error: {e}")
        return False


def main():
    """Main setup function"""
    print("🚀 SmartResume Agent System - Setup & Test")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Create .env file
    env_created = create_env_file()
    
    # Test imports
    if not test_imports():
        print("\n❌ Setup incomplete. Please check the errors above.")
        sys.exit(1)
    
    # Test resume parser (only if we have API keys)
    if env_created:
        if not test_resume_parser():
            print("\n⚠️  ResumeParser test failed. Please check your API keys in .env file.")
    else:
        print("\n⚠️  Skipping ResumeParser test. Please update .env file with API keys and run again.")
    
    print("\n" + "=" * 50)
    print("🎉 Phase 1 setup complete!")
    print("\nNext steps:")
    print("1. Update .env file with your API keys")
    print("2. Run: python -m src.main to start the development server")
    print("3. Visit: http://localhost:8000/docs for API documentation")
    print("4. Test with: http://localhost:8000/test-resume-parser")


if __name__ == "__main__":
    main()
