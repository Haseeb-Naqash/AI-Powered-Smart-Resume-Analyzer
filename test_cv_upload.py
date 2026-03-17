"""
Test Script: Upload CV and Analyze Against Job Description
This script demonstrates the complete workflow of the Resume Analyzer
"""

import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parser.resume_parser import parse_resume
from parser.job_parser import parse_job_description
from analyzer.matcher import match_resume_to_job
from analyzer.feedback import generate_feedback
from utils.cv_enhancer import generate_enhanced_cv
from database.db_manager import get_db_manager


def create_test_resume_pdf():
    """Create a simple test resume PDF"""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    
    resume_content = """
    SARAH JOHNSON
    San Francisco, CA | (555) 987-6543 | sarah.johnson@email.com
    LinkedIn: linkedin.com/in/sarahjohnson | GitHub: github.com/sarahjohnson
    
    PROFESSIONAL SUMMARY
    Full-Stack Developer with 4+ years of experience building scalable web applications.
    Proficient in Python, JavaScript, React, and cloud technologies.
    
    TECHNICAL SKILLS
    Programming: Python, JavaScript, TypeScript, Java, SQL
    Frontend: React, HTML, CSS, Bootstrap, Redux
    Backend: Django, Flask, Node.js, REST API, GraphQL
    Database: PostgreSQL, MySQL, MongoDB, Redis
    Cloud/DevOps: AWS (EC2, S3, Lambda), Docker, Git, CI/CD
    Tools: Linux, Agile, Scrum, Testing, pytest
    
    PROFESSIONAL EXPERIENCE
    
    Full-Stack Developer | TechStart Inc. | 2022 - Present
    - Developed responsive web applications using React and Django
    - Built RESTful APIs serving 50,000+ daily requests
    - Implemented automated testing reducing bugs by 40%
    - Deployed applications on AWS using Docker containers
    - Collaborated with cross-functional teams in Agile environment
    
    Junior Developer | Digital Solutions | 2020 - 2022
    - Created frontend components using React and TypeScript
    - Developed backend services with Python and Flask
    - Optimized database queries improving performance by 35%
    - Participated in code reviews and mentored interns
    
    EDUCATION
    
    Bachelor of Science in Computer Science
    San Francisco State University | 2016 - 2020
    GPA: 3.7/4.0
    
    CERTIFICATIONS
    - AWS Certified Developer Associate (2023)
    - Professional Scrum Master I (2022)
    
    PROJECTS
    - E-commerce Platform: Built full-stack e-commerce site with React and Django
    - Weather App: Created weather dashboard using React and OpenWeather API
    """
    
    # Create PDF
    doc = SimpleDocTemplate("test_resume_sarah.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=12,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=6,
        spaceBefore=12
    )
    
    normal_style = styles['Normal']
    
    # Build content
    content = []
    
    for line in resume_content.strip().split('\n'):
        line = line.strip()
        if line:
            if line == line.upper() and len(line) < 30:
                content.append(Paragraph(line, heading_style))
            else:
                content.append(Paragraph(line, normal_style))
            content.append(Spacer(1, 3))
    
    doc.build(content)
    print("[OK] Created test resume PDF: test_resume_sarah.pdf")
    return "test_resume_sarah.pdf"


def main():
    """Run complete CV upload and analysis test"""
    print("=" * 70)
    print("CV UPLOAD AND JOB DESCRIPTION ANALYSIS TEST")
    print("=" * 70)
    
    # Job Description
    job_description = """
    SENIOR PYTHON DEVELOPER
    
    TechCorp Innovation Labs is seeking a talented Senior Python Developer 
    to join our growing engineering team.
    
    RESPONSIBILITIES
    - Design and implement robust, scalable backend services and APIs
    - Write clean, maintainable, and well-tested code
    - Collaborate with frontend developers and product managers
    - Participate in code reviews and mentor junior developers
    - Optimize application performance and troubleshoot issues
    
    REQUIRED QUALIFICATIONS
    - Bachelor's degree in Computer Science or related field
    - 3+ years of professional software development experience
    - Strong proficiency in Python and modern Python frameworks (Django, Flask)
    - Experience with SQL databases (PostgreSQL, MySQL)
    - Solid understanding of REST API design principles
    - Proficiency with Git version control
    - Experience with unit testing and test-driven development
    
    PREFERRED QUALIFICATIONS
    - Experience with cloud platforms (AWS, GCP, or Azure)
    - Knowledge of containerization (Docker, Kubernetes)
    - Familiarity with frontend technologies (React, Vue.js)
    - Experience with CI/CD pipelines
    - Understanding of microservices architecture
    
    TECHNICAL SKILLS REQUIRED
    - Python (expert level)
    - Django or Flask
    - PostgreSQL or MySQL
    - Git
    - REST APIs
    - Unit testing (pytest, unittest)
    
    NICE TO HAVE
    - AWS services (EC2, S3, Lambda)
    - Docker and Kubernetes
    - React or Vue.js
    - GraphQL
    """
    
    print("\n[STEP 1] Creating test resume PDF...")
    try:
        resume_path = create_test_resume_pdf()
    except ImportError:
        print("[INFO] reportlab not installed, using text resume instead")
        resume_path = "sample_resume.txt"
    
    print("\n[STEP 2] Parsing Resume...")
    resume_data = parse_resume(resume_path)
    print(f"  Name: {resume_data.get('name', 'N/A')}")
    print(f"  Skills Found: {len(resume_data.get('skills', []))}")
    print(f"  Experience Entries: {len(resume_data.get('experience', []))}")
    print(f"  Education Entries: {len(resume_data.get('education', []))}")
    print(f"  Contact Email: {resume_data.get('contact', {}).get('email', 'N/A')}")
    
    print("\n[STEP 3] Parsing Job Description...")
    job_data = parse_job_description(job_description)
    print(f"  Job Title: {job_data.get('title', 'N/A')}")
    print(f"  Required Skills: {len(job_data.get('required_skills', []))}")
    print(f"  Experience Required: {job_data.get('experience', {}).get('min_years', 0)}+ years")
    print(f"  Responsibilities: {len(job_data.get('responsibilities', []))}")
    
    print("\n[STEP 4] Matching Resume to Job...")
    match_result = match_resume_to_job(resume_data, job_data)
    print(f"  Overall Score: {match_result.get('overall_score', 0):.1f}%")
    print(f"  Category: {match_result.get('category', 'N/A')}")
    print(f"\n  Score Breakdown:")
    breakdown = match_result.get('breakdown', {})
    for key, value in breakdown.items():
        print(f"    - {key.replace('_', ' ').title()}: {value:.1f}%")
    
    print(f"\n  Matched Skills ({len(match_result.get('matched_skills', []))}):")
    for skill in match_result.get('matched_skills', [])[:10]:
        print(f"    [MATCH] {skill}")
    
    print(f"\n  Missing Skills ({len(match_result.get('missing_skills', []))}):")
    for skill in match_result.get('missing_skills', [])[:10]:
        print(f"    [MISSING] {skill}")
    
    print("\n[STEP 5] Generating Feedback...")
    feedback = generate_feedback(match_result, resume_data, job_data)
    print(f"  Summary: {feedback.get('summary', '')[:150]}...")
    print(f"  Strengths: {len(feedback.get('strengths', []))}")
    print(f"  Areas for Improvement: {len(feedback.get('areas_for_improvement', []))}")
    print(f"  Recommendations: {len(feedback.get('recommendations', []))}")
    
    print("\n[STEP 6] Generating Enhanced CV...")
    enhanced_cv = generate_enhanced_cv(resume_data, job_data, match_result, feedback)
    print(f"  Summary Statement Generated: {len(enhanced_cv.get('summary_statement', '')) > 0}")
    print(f"  Improvements Made: {len(enhanced_cv.get('improvements_made', []))}")
    print(f"  Action Items: {len(enhanced_cv.get('action_items', []))}")
    
    print("\n[STEP 7] Saving to Database...")
    db = get_db_manager()
    
    resume_id = db.save_resume(
        resume_path,
        "test resume content",
        resume_data
    )
    print(f"  Resume saved with ID: {resume_id}")
    
    job_id = db.save_job_description(job_data)
    print(f"  Job saved with ID: {job_id}")
    
    analysis_id = db.save_analysis_result(resume_id, job_id, match_result, feedback)
    print(f"  Analysis saved with ID: {analysis_id}")
    
    enhanced_id = db.save_enhanced_cv(
        resume_id, 
        job_id, 
        enhanced_cv['formatted_cv'],
        enhanced_cv['improvements_made']
    )
    print(f"  Enhanced CV saved with ID: {enhanced_id}")
    
    # Get statistics
    stats = db.get_statistics()
    print(f"\n[DATABASE STATISTICS]")
    print(f"  Total Resumes: {stats['total_resumes']}")
    print(f"  Total Jobs: {stats['total_jobs']}")
    print(f"  Total Analyses: {stats['total_analyses']}")
    print(f"  Enhanced CVs: {stats['total_enhanced_cvs']}")
    print(f"  Average Score: {stats['average_score']:.1f}%")
    
    db.close()
    
    print("\n" + "=" * 70)
    print("TEST COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    print("\nKey Results:")
    print(f"  - Candidate: {resume_data.get('name', 'N/A')}")
    print(f"  - Position: {job_data.get('title', 'N/A')}")
    print(f"  - Match Score: {match_result.get('overall_score', 0):.1f}% ({match_result.get('category', 'N/A')})")
    print(f"  - Matched Skills: {len(match_result.get('matched_skills', []))}")
    print(f"  - Missing Skills: {len(match_result.get('missing_skills', []))}")
    print(f"  - Recommendations: {len(feedback.get('recommendations', []))}")
    
    # Save enhanced CV to file
    with open("enhanced_cv_output.txt", "w", encoding='utf-8') as f:
        f.write(enhanced_cv.get('formatted_cv', ''))
    print("\n[OK] Enhanced CV saved to: enhanced_cv_output.txt")
    
    return True


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
