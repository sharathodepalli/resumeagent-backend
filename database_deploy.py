"""
Complete Database Setup and Deployment Script
Comprehensive Supabase integration with schema creation and validation
"""
import asyncio
import os
import sys
import subprocess
from typing import Dict, Any, Optional
import logging

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from database.operations import get_db_operations
    from database.models import UserProfile
    from config import settings
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure to install dependencies: pip install -r requirements.txt")
    sys.exit(1)

# Global database operations instance
db_ops = None

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseDeployment:
    """Database deployment and setup manager"""
    
    def __init__(self):
        self.config = config
        self.deployment_status = {
            "configuration_valid": False,
            "database_connected": False,
            "schema_created": False,
            "test_user_created": False,
            "integration_tested": False
        }
    
    async def deploy(self) -> bool:
        """Execute complete database deployment"""
        try:
            print("🚀 Starting SmartResume Database Deployment")
            print("=" * 60)
            
            # Initialize database operations
            global db_ops
            db_ops = get_db_operations()
            
            # Step 1: Validate configuration
            if not await self._validate_configuration():
                return False
            
            # Step 2: Test database connection
            if not await self._test_database_connection():
                return False
            
            # Step 3: Create database schema
            if not await self._create_database_schema():
                return False
            
            # Step 4: Create test user
            if not await self._create_test_user():
                return False
            
            # Step 5: Run integration tests
            if not await self._run_integration_tests():
                return False
            
            print("\n🎉 Database deployment completed successfully!")
            print("=" * 60)
            
            await self._print_deployment_summary()
            
            return True
            
        except Exception as e:
            logger.error(f"Deployment failed: {e}")
            print(f"\n❌ Deployment failed: {e}")
            return False
    
    async def _validate_configuration(self) -> bool:
        """Validate environment configuration"""
        print("\n📋 Step 1: Validating Configuration")
        print("-" * 40)
        
        try:
            # Basic configuration validation
            validation = {
                "valid": bool(settings.supabase_url and settings.supabase_anon_key),
                "warnings": []
            }
            
            if not settings.supabase_url:
                validation["warnings"].append("SUPABASE_URL not set")
            if not settings.supabase_anon_key:
                validation["warnings"].append("SUPABASE_ANON_KEY not set")
            if not settings.openai_api_key:
                validation["warnings"].append("OPENAI_API_KEY not set")
            
            if validation["valid"]:
                print("✅ Configuration is valid")
                self.deployment_status["configuration_valid"] = True
                
                if validation["warnings"]:
                    print("\n⚠️  Warnings:")
                    for warning in validation["warnings"]:
                        print(f"   - {warning}")
                
                return True
            else:
                print("❌ Configuration validation failed")
                print("\nErrors:")
                for error in validation["errors"]:
                    print(f"   - {error}")
                
                print("\nPlease fix configuration errors and try again.")
                return False
                
        except Exception as e:
            logger.error(f"Configuration validation error: {e}")
            print(f"❌ Configuration validation error: {e}")
            return False
    
    async def _test_database_connection(self) -> bool:
        """Test database connection"""
        print("\n🔌 Step 2: Testing Database Connection")
        print("-" * 40)
        
        try:
            connected = await db_ops.test_connection()
            
            if connected:
                print("✅ Database connection successful")
                self.deployment_status["database_connected"] = True
                return True
            else:
                print("❌ Database connection failed")
                print("\nTroubleshooting:")
                print("1. Check your SUPABASE_URL and SUPABASE_ANON_KEY")
                print("2. Ensure your Supabase project is active")
                print("3. Verify your internet connection")
                return False
                
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            print(f"❌ Database connection error: {e}")
            return False
    
    async def _create_database_schema(self) -> bool:
        """Create database schema"""
        print("\n🏗️  Step 3: Creating Database Schema")
        print("-" * 40)
        
        try:
            # Read schema file
            schema_path = os.path.join("database", "schema.sql")
            
            if not os.path.exists(schema_path):
                print(f"❌ Schema file not found: {schema_path}")
                return False
            
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
            
            # Execute schema creation
            success = await db_ops.execute_schema(schema_sql)
            
            if success:
                print("✅ Database schema created successfully")
                self.deployment_status["schema_created"] = True
                return True
            else:
                print("❌ Schema creation failed")
                return False
                
        except Exception as e:
            logger.error(f"Schema creation error: {e}")
            print(f"❌ Schema creation error: {e}")
            return False
    
    async def _create_test_user(self) -> bool:
        """Create test user"""
        print("\n👤 Step 4: Creating Test User")
        print("-" * 40)
        
        try:
            test_user = UserProfile(
                user_id="test_user_deployment",
                email="test@smartresume.com",
                full_name="Test User",
                subscription_tier="free"
            )
            
            created_user = await db_ops.create_user_profile(test_user)
            
            if created_user:
                print("✅ Test user created successfully")
                print(f"   User ID: {created_user.user_id}")
                print(f"   Email: {created_user.email}")
                self.deployment_status["test_user_created"] = True
                return True
            else:
                print("❌ Test user creation failed")
                return False
                
        except Exception as e:
            logger.error(f"Test user creation error: {e}")
            print(f"❌ Test user creation error: {e}")
            return False
    
    async def _run_integration_tests(self) -> bool:
        """Run basic integration tests"""
        print("\n🧪 Step 5: Running Integration Tests")
        print("-" * 40)
        
        try:
            # Test workflow creation
            workflow_data = {
                "workflow_id": "test_workflow_deployment",
                "job_description": "Test job description for deployment",
                "resume_text": "Test resume text for deployment",
                "job_title": "Test Engineer",
                "company_name": "Test Company"
            }
            
            workflow = await db_ops.create_workflow_record(workflow_data, "test_user_deployment")
            
            if workflow:
                print("✅ Workflow creation test passed")
                
                # Test workflow retrieval
                retrieved_workflow = await db_ops.get_workflow_record("test_workflow_deployment")
                
                if retrieved_workflow:
                    print("✅ Workflow retrieval test passed")
                    
                    # Test workflow update
                    await db_ops.update_workflow_status("test_workflow_deployment", "completed")
                    updated_workflow = await db_ops.get_workflow_record("test_workflow_deployment")
                    
                    if updated_workflow.status == "completed":
                        print("✅ Workflow update test passed")
                        
                        # Cleanup test data
                        await db_ops.delete_workflow_record("test_workflow_deployment")
                        await db_ops.delete_user_profile("test_user_deployment")
                        print("✅ Test data cleanup completed")
                        
                        self.deployment_status["integration_tested"] = True
                        return True
                    else:
                        print("❌ Workflow update test failed")
                        return False
                else:
                    print("❌ Workflow retrieval test failed")
                    return False
            else:
                print("❌ Workflow creation test failed")
                return False
                
        except Exception as e:
            logger.error(f"Integration test error: {e}")
            print(f"❌ Integration test error: {e}")
            return False
    
    async def _print_deployment_summary(self):
        """Print deployment summary"""
        print("\n📊 Deployment Summary")
        print("-" * 40)
        
        for step, status in self.deployment_status.items():
            status_icon = "✅" if status else "❌"
            step_name = step.replace("_", " ").title()
            print(f"{status_icon} {step_name}")
        
        print("\n🔗 Important URLs:")
        print(f"   Supabase Dashboard: {self.config['supabase']['url'].replace('https://', 'https://app.supabase.com/project/')}")
        print(f"   API Endpoint: http://{self.config['app']['host']}:{self.config['app']['port']}")
        print(f"   API Docs: http://{self.config['app']['host']}:{self.config['app']['port']}/docs")
        
        print("\n🚀 Next Steps:")
        print("1. Start the application: python src/production_main.py")
        print("2. Test the API endpoints")
        print("3. Configure your frontend to use the API")
        print("4. Set up monitoring and alerts")


async def check_dependencies():
    """Check required dependencies"""
    print("🔍 Checking Dependencies")
    print("-" * 40)
    
    required_packages = [
        "supabase",
        "fastapi",
        "uvicorn",
        "pydantic",
        "python-dotenv",
        "asyncpg",
        "sqlalchemy"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (missing)")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies are installed")
    return True


async def create_env_file():
    """Create .env file from template if it doesn't exist"""
    env_file = ".env"
    template_file = ".env.template"
    
    if not os.path.exists(env_file) and os.path.exists(template_file):
        print("📝 Creating .env file from template...")
        
        with open(template_file, 'r') as template:
            template_content = template.read()
        
        with open(env_file, 'w') as env:
            env.write(template_content)
        
        print("✅ .env file created")
        print("⚠️  Please edit .env file with your actual configuration values")
        return False  # Stop deployment until user configures
    
    return True


async def main():
    """Main deployment function"""
    print("🎯 SmartResume Database Deployment Script")
    print("=" * 60)
    
    # Check dependencies
    if not await check_dependencies():
        return False
    
    # Create .env file if needed
    if not await create_env_file():
        return False
    
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ Environment variables loaded")
    except ImportError:
        print("⚠️  python-dotenv not available, using system environment")
    except Exception as e:
        print(f"⚠️  Error loading .env file: {e}")
    
    # Run deployment
    deployment = DatabaseDeployment()
    success = await deployment.deploy()
    
    if success:
        print("\n🎉 SmartResume database is ready for production!")
        return True
    else:
        print("\n💥 Deployment failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
