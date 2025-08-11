#!/usr/bin/env python3
"""
SmartResume Database Setup Guide
Interactive setup script to help configure Supabase integration
"""
import os
import sys
from typing import Dict, Any

def print_banner():
    """Print setup banner"""
    print("=" * 60)
    print("🚀 SmartResume Agent System - Database Setup")
    print("=" * 60)
    print()

def print_step(step_num: int, title: str):
    """Print step header"""
    print(f"\n📋 Step {step_num}: {title}")
    print("-" * 40)

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_file = ".env"
    
    if not os.path.exists(env_file):
        print("❌ .env file not found!")
        print("Creating .env file from template...")
        
        if os.path.exists(".env.template"):
            import shutil
            shutil.copy(".env.template", ".env")
            print("✅ Created .env file from template")
        else:
            print("❌ .env.template not found!")
            return False
    
    # Read current .env file
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Check for required Supabase variables
    required_vars = [
        'SUPABASE_URL',
        'SUPABASE_ANON_KEY', 
        'SUPABASE_SERVICE_ROLE_KEY'
    ]
    
    missing_vars = []
    placeholder_vars = []
    
    for var in required_vars:
        if var not in content:
            missing_vars.append(var)
        elif f"{var}=your-" in content or f"{var}=https://your-project" in content:
            placeholder_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing variables in .env: {', '.join(missing_vars)}")
        return False
    
    if placeholder_vars:
        print(f"⚠️  Placeholder values found for: {', '.join(placeholder_vars)}")
        return False
    
    print("✅ .env file configured")
    return True

def print_supabase_setup_instructions():
    """Print detailed Supabase setup instructions"""
    print_step(1, "Create Supabase Project")
    
    print("""
1. Go to https://supabase.com
2. Sign up or log in to your account
3. Click "New Project"
4. Fill in project details:
   • Name: smartresume-agents (or your choice)
   • Database Password: Choose a strong password
   • Region: Select closest to your location
5. Click "Create new project"
6. Wait for project to be ready (2-3 minutes)
""")

    print_step(2, "Get Your Project Credentials")
    
    print("""
1. In your Supabase dashboard, go to Settings → API
2. Copy these THREE values:
   
   📋 Project URL:
   • Found under "Project URL"
   • Format: https://your-project-id.supabase.co
   
   📋 Anon Key:
   • Found under "Project API keys" → "anon public"
   • This key is safe to use in client-side code
   
   📋 Service Role Key:
   • Found under "Project API keys" → "service_role" 
   • ⚠️  Keep this secret! Don't share or commit to git
""")

    print_step(3, "Update Your .env File")
    
    print("""
Open the .env file and update these lines:

SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your-anon-key-here
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key-here

Replace the placeholder values with your actual Supabase credentials.
""")

def print_next_steps():
    """Print next steps after setup"""
    print_step(4, "Deploy Database Schema")
    
    print("""
After updating your .env file with Supabase credentials, run:

python database_deploy.py

This will:
• Validate your configuration
• Connect to your Supabase database
• Create all required tables and indexes
• Set up Row Level Security policies
• Run integration tests
""")

    print_step(5, "Start the Application")
    
    print("""
Once database deployment is complete, start the application:

python src/production_main.py

Your SmartResume API will be available at:
• http://localhost:8000
• API Documentation: http://localhost:8000/docs
• Health Check: http://localhost:8000/health
""")

def print_troubleshooting():
    """Print troubleshooting tips"""
    print("\n🔧 Troubleshooting Tips")
    print("-" * 40)
    
    print("""
Common Issues:

1. ❌ Connection Timeout:
   • Check your internet connection
   • Verify Supabase project is active
   • Ensure correct SUPABASE_URL format

2. ❌ Authentication Failed:
   • Double-check SUPABASE_ANON_KEY
   • Verify SUPABASE_SERVICE_ROLE_KEY
   • Make sure keys are copied completely

3. ❌ Import Errors:
   • Install dependencies: pip install -r requirements.txt
   • Check Python version (3.8+ required)

4. ❌ Database Schema Issues:
   • Check Supabase project permissions
   • Verify service role key has admin access
   • Try recreating the project if needed

5. ❌ API Startup Issues:
   • Check if port 8000 is available
   • Verify all environment variables are set
   • Check logs for specific error messages

Need help? Check the documentation or create an issue on GitHub.
""")

def check_dependencies():
    """Check if required dependencies are installed"""
    print_step(0, "Checking Dependencies")
    
    required_packages = [
        'supabase',
        'fastapi', 
        'asyncpg',
        'pydantic',
        'uvicorn'
    ]
    
    missing = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (missing)")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed")
    return True

def main():
    """Main setup function"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies first!")
        sys.exit(1)
    
    # Check .env configuration
    env_configured = check_env_file()
    
    if env_configured:
        print("\n🎉 Configuration looks good!")
        print("\nYou can now run:")
        print("python database_deploy.py")
    else:
        print("\n📝 Please follow these steps to set up Supabase:")
        print_supabase_setup_instructions()
        print_next_steps()
        print_troubleshooting()
    
    print("\n" + "=" * 60)
    print("🎯 Ready to build amazing resumes with AI!")
    print("=" * 60)

if __name__ == "__main__":
    main()
