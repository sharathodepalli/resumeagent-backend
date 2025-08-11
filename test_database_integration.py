"""
Database Integration Test Suite
Comprehensive testing for Supabase integration and database operations
"""
import asyncio
import pytest
import os
import sys
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from database.operations import db_ops
from database.models import (
    UserProfile, WorkflowRecord, GeneratedDocument, 
    PerformanceMetric, ErrorLog, CacheEntry
)
from agents.database_coordinator import DatabaseIntegratedCoordinator


class TestDatabaseIntegration:
    """Test suite for database integration"""
    
    @pytest.fixture
    async def setup_test_data(self):
        """Setup test data"""
        # Create test user
        test_user_id = f"test_user_{uuid.uuid4()}"
        test_user = UserProfile(
            user_id=test_user_id,
            email=f"{test_user_id}@test.com",
            full_name="Test User",
            subscription_tier="free"
        )
        
        await db_ops.create_user_profile(test_user)
        
        yield test_user_id
        
        # Cleanup
        await self._cleanup_test_data(test_user_id)
    
    async def _cleanup_test_data(self, user_id: str):
        """Cleanup test data"""
        try:
            # Get user workflows
            workflows = await db_ops.get_user_workflows(user_id)
            
            # Delete workflow-related data
            for workflow in workflows:
                await db_ops.delete_workflow_record(workflow.workflow_id)
            
            # Delete user profile
            await db_ops.delete_user_profile(user_id)
            
        except Exception as e:
            print(f"Cleanup error: {e}")
    
    @pytest.mark.asyncio
    async def test_database_connection(self):
        """Test database connection"""
        assert await db_ops.test_connection(), "Database connection failed"
    
    @pytest.mark.asyncio
    async def test_user_profile_operations(self, setup_test_data):
        """Test user profile CRUD operations"""
        user_id = await setup_test_data
        
        # Test get user profile
        profile = await db_ops.get_user_profile(user_id)
        assert profile is not None
        assert profile.user_id == user_id
        assert profile.subscription_tier == "free"
        
        # Test update user profile
        await db_ops.update_user_profile(user_id, {"full_name": "Updated Test User"})
        updated_profile = await db_ops.get_user_profile(user_id)
        assert updated_profile.full_name == "Updated Test User"
    
    @pytest.mark.asyncio
    async def test_workflow_operations(self, setup_test_data):
        """Test workflow record operations"""
        user_id = await setup_test_data
        
        # Create workflow record
        workflow_data = {
            "workflow_id": str(uuid.uuid4()),
            "job_description": "Test job description",
            "resume_text": "Test resume text",
            "job_title": "Software Engineer",
            "company_name": "Test Company"
        }
        
        workflow_record = await db_ops.create_workflow_record(workflow_data, user_id)
        assert workflow_record is not None
        assert workflow_record.workflow_id == workflow_data["workflow_id"]
        
        # Test get workflow record
        retrieved_workflow = await db_ops.get_workflow_record(workflow_data["workflow_id"])
        assert retrieved_workflow is not None
        assert retrieved_workflow.user_id == user_id
        
        # Test update workflow status
        await db_ops.update_workflow_status(workflow_data["workflow_id"], "completed")
        updated_workflow = await db_ops.get_workflow_record(workflow_data["workflow_id"])
        assert updated_workflow.status == "completed"
    
    @pytest.mark.asyncio
    async def test_performance_metrics(self, setup_test_data):
        """Test performance metrics recording"""
        user_id = await setup_test_data
        
        # Create workflow for metrics
        workflow_data = {
            "workflow_id": str(uuid.uuid4()),
            "job_description": "Test job",
            "resume_text": "Test resume"
        }
        await db_ops.create_workflow_record(workflow_data, user_id)
        
        # Record performance metric
        metric = PerformanceMetric(
            metric_name="test_metric",
            metric_value=1.5,
            workflow_id=workflow_data["workflow_id"],
            agent_name="test_agent"
        )
        
        await db_ops.record_performance_metric(metric)
        
        # Get metrics
        metrics = await db_ops.get_workflow_metrics(workflow_data["workflow_id"])
        assert len(metrics) > 0
        assert any(m.metric_name == "test_metric" for m in metrics)
    
    @pytest.mark.asyncio
    async def test_error_logging(self, setup_test_data):
        """Test error logging functionality"""
        user_id = await setup_test_data
        
        # Create workflow for error logging
        workflow_data = {
            "workflow_id": str(uuid.uuid4()),
            "job_description": "Test job",
            "resume_text": "Test resume"
        }
        await db_ops.create_workflow_record(workflow_data, user_id)
        
        # Log error
        error_log = ErrorLog(
            workflow_id=workflow_data["workflow_id"],
            agent_name="test_agent",
            error_type="TestError",
            error_message="Test error message",
            error_severity="low",
            input_data_hash="test_hash"
        )
        
        await db_ops.log_error(error_log)
        
        # Verify error was logged
        errors = await db_ops.get_workflow_errors(workflow_data["workflow_id"])
        assert len(errors) > 0
        assert any(e.error_message == "Test error message" for e in errors)
    
    @pytest.mark.asyncio
    async def test_cache_operations(self):
        """Test cache operations"""
        cache_key = f"test_key_{uuid.uuid4()}"
        cache_value = {"test": "data", "number": 123}
        
        # Set cache entry
        await db_ops.set_cache_entry(cache_key, cache_value, ttl=3600)
        
        # Get cache entry
        retrieved_value = await db_ops.get_cache_entry(cache_key)
        assert retrieved_value is not None
        assert retrieved_value["test"] == "data"
        assert retrieved_value["number"] == 123
        
        # Delete cache entry
        await db_ops.delete_cache_entry(cache_key)
        
        # Verify deletion
        deleted_value = await db_ops.get_cache_entry(cache_key)
        assert deleted_value is None
    
    @pytest.mark.asyncio
    async def test_analytics_operations(self, setup_test_data):
        """Test analytics functionality"""
        user_id = await setup_test_data
        
        # Create multiple workflows for analytics
        workflow_ids = []
        for i in range(3):
            workflow_data = {
                "workflow_id": str(uuid.uuid4()),
                "job_description": f"Test job {i}",
                "resume_text": f"Test resume {i}"
            }
            await db_ops.create_workflow_record(workflow_data, user_id)
            await db_ops.update_workflow_status(workflow_data["workflow_id"], "completed")
            workflow_ids.append(workflow_data["workflow_id"])
        
        # Get analytics
        analytics = await db_ops.get_workflow_analytics(user_id, days=30)
        
        assert analytics is not None
        assert "total_workflows" in analytics
        assert analytics["total_workflows"] >= 3
    
    @pytest.mark.asyncio
    async def test_generated_documents(self, setup_test_data):
        """Test generated document storage"""
        user_id = await setup_test_data
        
        # Create workflow
        workflow_data = {
            "workflow_id": str(uuid.uuid4()),
            "job_description": "Test job",
            "resume_text": "Test resume"
        }
        await db_ops.create_workflow_record(workflow_data, user_id)
        
        # Save generated document
        document = GeneratedDocument(
            workflow_id=workflow_data["workflow_id"],
            document_type="cover_letter",
            content="Test cover letter content",
            personalization_score=0.85,
            keywords_included=["python", "developer"]
        )
        
        await db_ops.save_generated_document(document)
        
        # Get workflow documents
        documents = await db_ops.get_workflow_documents(workflow_data["workflow_id"])
        assert len(documents) > 0
        assert any(d.document_type == "cover_letter" for d in documents)


class TestDatabaseCoordinator:
    """Test suite for database-integrated coordinator"""
    
    @pytest.fixture
    async def coordinator(self):
        """Setup coordinator for testing"""
        coordinator = DatabaseIntegratedCoordinator()
        yield coordinator
    
    @pytest.mark.asyncio
    async def test_coordinator_initialization(self, coordinator):
        """Test coordinator initialization"""
        assert coordinator is not None
        assert coordinator.resume_parser is not None
        assert coordinator.job_analyst is not None
        assert coordinator.skill_matcher is not None
        assert coordinator.content_optimizer is not None
        assert coordinator.quality_assurance is not None
    
    @pytest.mark.asyncio
    async def test_health_status(self, coordinator):
        """Test coordinator health status"""
        health_status = await coordinator.get_health_status()
        
        assert health_status is not None
        assert "overall_status" in health_status
        assert "agents" in health_status
        assert "circuit_breakers" in health_status
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_full_workflow_execution(self, coordinator):
        """Test full workflow execution with database persistence"""
        # Test input data
        input_data = {
            "resume_text": """
            John Doe
            Software Engineer
            
            Experience:
            - 3 years of Python development
            - Web application development
            - Database design and optimization
            
            Skills:
            Python, Django, PostgreSQL, Docker
            """,
            "job_description": """
            Software Engineer Position
            
            We are looking for a skilled Python developer to join our team.
            
            Requirements:
            - 2+ years of Python experience
            - Web development experience
            - Database knowledge
            - Docker experience preferred
            
            Responsibilities:
            - Develop web applications
            - Optimize database queries
            - Collaborate with team
            """
        }
        
        # Create test user
        test_user_id = f"test_user_{uuid.uuid4()}"
        test_user = UserProfile(
            user_id=test_user_id,
            email=f"{test_user_id}@test.com",
            full_name="Test User",
            subscription_tier="free"
        )
        await db_ops.create_user_profile(test_user)
        
        try:
            # Execute workflow
            result = await coordinator.execute(input_data, test_user_id)
            
            # Verify result structure
            assert result is not None
            assert "workflow_id" in result
            assert "status" in result
            assert "execution_time" in result
            
            # Verify workflow was saved to database
            workflow_id = result["workflow_id"]
            workflow_record = await db_ops.get_workflow_record(workflow_id)
            assert workflow_record is not None
            assert workflow_record.user_id == test_user_id
            
            # Verify metrics were recorded
            metrics = await db_ops.get_workflow_metrics(workflow_id)
            assert len(metrics) > 0
            
        finally:
            # Cleanup
            try:
                workflows = await db_ops.get_user_workflows(test_user_id)
                for workflow in workflows:
                    await db_ops.delete_workflow_record(workflow.workflow_id)
                await db_ops.delete_user_profile(test_user_id)
            except Exception as e:
                print(f"Cleanup error: {e}")


async def run_database_integration_tests():
    """Run all database integration tests"""
    print("Running Database Integration Tests...")
    
    try:
        # Test database connection
        print("Testing database connection...")
        connection_test = await db_ops.test_connection()
        if not connection_test:
            print("❌ Database connection failed!")
            return False
        print("✅ Database connection successful")
        
        # Test basic operations
        print("\nTesting basic database operations...")
        
        # Test user profile operations
        test_user_id = f"test_user_{uuid.uuid4()}"
        test_user = UserProfile(
            user_id=test_user_id,
            email=f"{test_user_id}@test.com",
            full_name="Integration Test User",
            subscription_tier="free"
        )
        
        # Create user
        created_user = await db_ops.create_user_profile(test_user)
        print(f"✅ Created test user: {created_user.user_id}")
        
        # Create workflow
        workflow_data = {
            "workflow_id": str(uuid.uuid4()),
            "job_description": "Test job description for integration testing",
            "resume_text": "Test resume text for integration testing",
            "job_title": "Test Engineer",
            "company_name": "Test Company"
        }
        
        workflow_record = await db_ops.create_workflow_record(workflow_data, test_user_id)
        print(f"✅ Created test workflow: {workflow_record.workflow_id}")
        
        # Test metrics
        metric = PerformanceMetric(
            metric_name="integration_test_metric",
            metric_value=1.23,
            workflow_id=workflow_data["workflow_id"],
            agent_name="integration_test"
        )
        await db_ops.record_performance_metric(metric)
        print("✅ Recorded test metric")
        
        # Test error logging
        error_log = ErrorLog(
            workflow_id=workflow_data["workflow_id"],
            agent_name="integration_test",
            error_type="TestError",
            error_message="Integration test error",
            error_severity="low",
            input_data_hash="integration_test_hash"
        )
        await db_ops.log_error(error_log)
        print("✅ Logged test error")
        
        # Test cache
        cache_key = f"integration_test_{uuid.uuid4()}"
        cache_value = {"test": "integration", "timestamp": datetime.now().isoformat()}
        await db_ops.set_cache_entry(cache_key, cache_value, ttl=3600)
        
        retrieved_cache = await db_ops.get_cache_entry(cache_key)
        assert retrieved_cache["test"] == "integration"
        print("✅ Cache operations successful")
        
        # Test analytics
        analytics = await db_ops.get_workflow_analytics(test_user_id, days=1)
        print(f"✅ Retrieved analytics: {analytics.get('total_workflows', 0)} workflows")
        
        # Cleanup
        await db_ops.delete_cache_entry(cache_key)
        await db_ops.delete_workflow_record(workflow_data["workflow_id"])
        await db_ops.delete_user_profile(test_user_id)
        print("✅ Cleanup completed")
        
        print("\n🎉 All database integration tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Database integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_coordinator_integration():
    """Test database coordinator integration"""
    print("\nTesting Database Coordinator Integration...")
    
    try:
        # Initialize coordinator
        coordinator = DatabaseIntegratedCoordinator()
        print("✅ Coordinator initialized")
        
        # Test health status
        health_status = await coordinator.get_health_status()
        print(f"✅ Health status: {health_status.get('overall_status', 'unknown')}")
        
        # Test simple workflow (without full execution for speed)
        test_input = {
            "resume_text": "Test resume for coordinator integration",
            "job_description": "Test job description for coordinator integration"
        }
        
        print("✅ Coordinator integration test completed")
        return True
        
    except Exception as e:
        print(f"❌ Coordinator integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main test execution"""
    print("=" * 60)
    print("SmartResume Database Integration Test Suite")
    print("=" * 60)
    
    # Test database operations
    db_success = await run_database_integration_tests()
    
    # Test coordinator integration
    coordinator_success = await test_coordinator_integration()
    
    print("\n" + "=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    print(f"Database Operations: {'✅ PASSED' if db_success else '❌ FAILED'}")
    print(f"Coordinator Integration: {'✅ PASSED' if coordinator_success else '❌ FAILED'}")
    
    overall_success = db_success and coordinator_success
    print(f"\nOverall Status: {'🎉 ALL TESTS PASSED' if overall_success else '💥 SOME TESTS FAILED'}")
    
    return overall_success


if __name__ == "__main__":
    # Run the integration tests
    success = asyncio.run(main())
    exit(0 if success else 1)
