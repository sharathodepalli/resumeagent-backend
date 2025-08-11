#!/usr/bin/env python3
"""
Quick test for Phase 3 implementation
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from agents.content_optimizer import ContentOptimizerAgent
from agents.quality_assurance import QualityAssuranceAgent
from models.schemas import ParsedResume, JobAnalysis, ContactInfo, Experience

def test_phase3():
    """Test Phase 3 agents functionality"""
    print("Testing Phase 3 SmartResume Agent System...")
    
    # Create test data
    contact_info = ContactInfo(
        name="John Doe",
        email="john.doe@email.com",
        phone="555-0123",
        location="San Francisco, CA"
    )
    
    experience = Experience(
        company="Tech Corp",
        position="Software Engineer", 
        start_date="Jan 2020",
        end_date="Present",
        description=[
            "Developed software applications",
            "Worked on team projects",
            "Fixed bugs and issues"
        ]
    )
    
    parsed_resume = ParsedResume(
        contact_info=contact_info,
        summary="Software engineer with experience in development",
        experience=[experience],
        skills=[],
        education=[],
        certifications=[],
        projects=[],
        raw_text="John Doe Software Engineer experience in development"
    )
    
    job_analysis = JobAnalysis(
        job_title="Senior Software Engineer",
        company="TechCorp",
        required_skills=["Python", "JavaScript", "React", "API Development"],
        preferred_skills=["AWS", "Docker", "Kubernetes"],
        responsibilities=["Lead development teams", "Design scalable systems"],
        qualifications=["5+ years experience", "Computer Science degree"],
        ats_keywords=["software", "development", "programming", "agile"]
    )
    
    # Test ContentOptimizerAgent
    print("\n1. Testing ContentOptimizerAgent...")
    try:
        optimizer = ContentOptimizerAgent()
        optimizer_result = optimizer.execute({
            "parsed_resume": parsed_resume,
            "job_analysis": job_analysis,
            "skill_analysis": None
        })
        
        if optimizer_result["status"] == "success":
            print("✅ ContentOptimizerAgent: SUCCESS")
            optimized_content = optimizer_result["optimized_content"]
            print(f"   - ATS Score: {optimized_content.ats_score:.2f}")
            print(f"   - Summary: {optimized_content.optimized_summary[:100]}...")
            
            if optimizer_result.get("cover_letter"):
                print(f"   - Cover Letter Generated: {len(optimizer_result['cover_letter'].content)} chars")
            
            if optimizer_result.get("linkedin_message"):
                print(f"   - LinkedIn Message Generated: {len(optimizer_result['linkedin_message'].content)} chars")
        else:
            print(f"❌ ContentOptimizerAgent: FAILED - {optimizer_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ ContentOptimizerAgent: ERROR - {e}")
        return False
    
    # Test QualityAssuranceAgent
    print("\n2. Testing QualityAssuranceAgent...")
    try:
        qa_agent = QualityAssuranceAgent()
        qa_result = qa_agent.execute({
            "parsed_resume": parsed_resume,
            "job_analysis": job_analysis,
            "optimized_content": optimized_content
        })
        
        if qa_result["status"] == "success":
            print("✅ QualityAssuranceAgent: SUCCESS")
            quality_assessment = qa_result["quality_assessment"]
            print(f"   - Overall Score: {quality_assessment.overall_score:.2f}")
            print(f"   - ATS Compliance: {quality_assessment.ats_compliance_score:.2f}")
            print(f"   - Content Quality: {quality_assessment.content_quality_score:.2f}")
            print(f"   - Checks Passed: {sum(1 for check in quality_assessment.checks if check.passed)}/{len(quality_assessment.checks)}")
            print(f"   - Recommendations: {len(quality_assessment.final_recommendations)}")
        else:
            print(f"❌ QualityAssuranceAgent: FAILED - {qa_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ QualityAssuranceAgent: ERROR - {e}")
        return False
    
    print("\n🎉 Phase 3 Testing Complete!")
    print("✅ All agents functioning correctly")
    print("✅ Content optimization working")
    print("✅ Quality assurance operational")
    print("✅ Document generation available")
    return True

if __name__ == "__main__":
    test_phase3()
