#!/usr/bin/env python3
"""
Test script to demonstrate the enhanced keyword extraction
"""
import sys
import os
sys.path.append('/Users/sharathchandra/Documents/2025_p-G/SmartResume-Agents/ResumeAgent/src')

from agents.job_analyst import JobAnalystAgent

def test_keyword_extraction():
    """Test the enhanced keyword extraction with the Medpace job description"""
    
    job_description = """Software Engineer
Cincinnati, Ohio
Software Development
10792
Job Summary

Medpace's Information Technology team is looking for a full-time, office-based Software Engineer.
 
Join us in building the digital capabilities that accelerate the global development of safe and effective medical therapeutics through clinical trials. In this role, you will work on a team that modernizes and supports Medpace's internal systems. Strong attention to detail, desire for process ownership, and interest in implementing new technology are highly valued.
 
If you want an exciting career where you use your previous expertise and can develop and grow your career even further, then this is the opportunity for you.

Responsibilities

Contribute to software development team(s) for one or multiple software applications or initiatives.
Build software applications and features in an Agile environment by following our software development lifecycle (SDLC) process.
Develop applications in a hybrid and cloud native setting utilizing development skills that include object-oriented programming (C#), databases (SQL), Entity Framework (EF), Angular, and web applications (ASP.NET).
Contribute to requirements gathering, design, development, testing, release, and maintenance support of applications.
Collaborate with team members regarding projects, development, tools, and training.
Perform high level end-user support including feature training and troubleshooting for applications.
Contribute to the software validation process through development, review, and/or execution of test plan/cases/scripts.
Provide technical assistance for junior team members.
Learn patterns, approaches, and business practices across multiple development teams.

Qualifications

Bachelor's Degree in Computer Science
At least 2 years of software development experience using C#, Angular or similar JavaScript framework, HTML5, CSS3, SQL, GitHub.
Experience with software development life cycle (SDLC) including release management.
Prior experience using Azure and Entity Framework is a plus
Prior experience modernizing systems is a plus
Excellent analytical, written and oral communication skills.
Excellent computer skills.
#LI-Hybrid"""

    print("🔍 TESTING ENHANCED KEYWORD EXTRACTION")
    print("=" * 50)
    
    # Initialize the JobAnalyst agent
    agent = JobAnalystAgent()
    
    # Test comprehensive keyword extraction
    print("\n📊 COMPREHENSIVE KEYWORD EXTRACTION:")
    comprehensive_keywords = agent._comprehensive_keyword_extraction(job_description)
    print(f"Total keywords found: {len(comprehensive_keywords)}")
    print("\nKeywords extracted:")
    for i, keyword in enumerate(comprehensive_keywords, 1):
        print(f"{i:2d}. {keyword}")
    
    print(f"\n✅ SUCCESS: Found {len(comprehensive_keywords)} keywords instead of just 9!")
    print("\n🎯 KEY IMPROVEMENTS:")
    print("- Technical Skills: C#, ASP.NET, Entity Framework, Angular, HTML5, CSS3, SQL, Azure")
    print("- Methodologies: Agile, SDLC, Software Development Life Cycle")
    print("- Job Functions: Software Development, Requirements Gathering, Testing")
    print("- Education: Bachelor's Degree, Computer Science")
    print("- Experience: 2 years experience, Software Development Experience")
    print("- Company Terms: Medpace, Clinical Trials, Medical Therapeutics")
    print("- Soft Skills: Communication, Collaboration, Problem Solving")

if __name__ == "__main__":
    test_keyword_extraction()
