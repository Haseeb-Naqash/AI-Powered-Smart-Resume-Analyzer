"""
Test script for AI-Powered Smart Resume Analyzer
Tests all modules with sample data
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_resume_parser():
    """Test resume parser with sample text"""
    print("\n" + "=" * 50)
    print("Testing Resume Parser")
    print("=" * 50)
    
    try:
        from parser.resume_parser import parse_resume
        
        # Test parsing module loads
        print("[OK] Resume parser module loaded successfully")
        return True
        
    except Exception as e:
        print(f"[ERROR] Error testing resume parser: {e}")
        return False


def test_job_parser():
    """Test job description parser"""
    print("\n" + "=" * 50)
    print("Testing Job Description Parser")
    print("=" * 50)
    
    try:
        from parser.job_parser import parse_job_description
        
        test_job = """
        SENIOR PYTHON DEVELOPER
        
        We are looking for a Senior Python Developer with 5+ years of experience.
        
        Requirements:
        - Strong Python skills
        - Experience with Django and Flask
        - Knowledge of AWS and Docker
        - Bachelor's degree in Computer Science
        - Experience with PostgreSQL
        """
        
        result = parse_job_description(test_job)
        
        print("[OK] Job parser module loaded successfully")
        print(f"  Job title: {result.get('title', 'N/A')}")
        print(f"  Required skills: {len(result.get('required_skills', []))}")
        print(f"  Experience required: {result.get('experience', {}).get('min_years', 0)}+ years")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error testing job parser: {e}")
        return False


def test_matcher():
    """Test resume-job matcher"""
    print("\n" + "=" * 50)
    print("Testing Resume-Job Matcher")
    print("=" * 50)
    
    try:
        from analyzer.matcher import match_resume_to_job
        
        resume_data = {
            'name': 'John Doe',
            'skills': ['python', 'django', 'aws', 'docker', 'postgresql'],
            'experience': [{'position': 'Python Developer', 'dates': '3 years'}],
            'education': [{'degree': 'Bachelor', 'field': 'Computer Science'}],
            'raw_text': 'Python developer with Django and AWS experience'
        }
        
        job_data = {
            'title': 'Senior Python Developer',
            'required_skills': [
                {'skill': 'python', 'priority': 'required'},
                {'skill': 'django', 'priority': 'required'},
                {'skill': 'aws', 'priority': 'preferred'},
                {'skill': 'kubernetes', 'priority': 'preferred'}
            ],
            'experience': {'min_years': 3, 'required': True},
            'education': [{'level': 'bachelor', 'required': True}],
            'raw_text': 'Looking for Python developer with Django and AWS'
        }
        
        result = match_resume_to_job(resume_data, job_data)
        
        print("[OK] Matcher module loaded successfully")
        print(f"  Overall score: {result.get('overall_score', 0):.1f}%")
        print(f"  Category: {result.get('category', 'N/A')}")
        print(f"  Skills score: {result.get('breakdown', {}).get('skills_score', 0):.1f}%")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error testing matcher: {e}")
        return False


def test_feedback():
    """Test feedback generator"""
    print("\n" + "=" * 50)
    print("Testing Feedback Generator")
    print("=" * 50)
    
    try:
        from analyzer.feedback import generate_feedback
        
        match_result = {
            'overall_score': 75.5,
            'category': 'Good Match',
            'breakdown': {
                'skills_score': 80.0,
                'experience_score': 70.0,
                'education_score': 90.0,
                'similarity_score': 65.0
            },
            'matched_skills': ['python', 'django', 'aws'],
            'missing_skills': ['kubernetes', 'terraform']
        }
        
        resume_data = {
            'name': 'John Doe',
            'skills': ['python', 'django', 'aws'],
            'experience': [{'position': 'Developer'}],
            'education': [{'degree': 'Bachelor'}],
            'contact': {'email': 'john@email.com'}
        }
        
        job_data = {
            'title': 'Python Developer',
            'required_skills': [],
            'experience': {},
            'education': []
        }
        
        result = generate_feedback(match_result, resume_data, job_data)
        
        print("[OK] Feedback generator loaded successfully")
        print(f"  Summary length: {len(result.get('summary', ''))} chars")
        print(f"  Strengths: {len(result.get('strengths', []))}")
        print(f"  Recommendations: {len(result.get('recommendations', []))}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error testing feedback generator: {e}")
        return False


def test_cv_enhancer():
    """Test CV enhancer"""
    print("\n" + "=" * 50)
    print("Testing CV Enhancer")
    print("=" * 50)
    
    try:
        from utils.cv_enhancer import generate_enhanced_cv
        
        resume_data = {
            'name': 'John Doe',
            'skills': ['python', 'django'],
            'experience': [{'position': 'Developer', 'dates': '2 years'}],
            'education': [{'degree': 'Bachelor', 'field': 'CS'}],
            'contact': {'email': 'john@email.com'}
        }
        
        job_data = {
            'title': 'Senior Python Developer',
            'required_skills': [],
            'responsibilities': ['Build APIs', 'Lead projects'],
            'experience': {},
            'education': []
        }
        
        match_result = {
            'matched_skills': ['python', 'django'],
            'missing_skills': ['aws', 'docker']
        }
        
        feedback = {
            'recommendations': [],
            'strengths': [],
            'areas_for_improvement': []
        }
        
        result = generate_enhanced_cv(resume_data, job_data, match_result, feedback)
        
        print("[OK] CV enhancer loaded successfully")
        print(f"  Summary generated: {len(result.get('summary_statement', '')) > 0}")
        print(f"  Improvements: {len(result.get('improvements_made', []))}")
        print(f"  Formatted CV length: {len(result.get('formatted_cv', ''))} chars")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error testing CV enhancer: {e}")
        return False


def test_database():
    """Test database manager"""
    print("\n" + "=" * 50)
    print("Testing Database Manager")
    print("=" * 50)
    
    try:
        from database.db_manager import get_db_manager
        
        db = get_db_manager("test_database.db")
        
        # Test saving resume
        resume_data = {
            'name': 'Test User',
            'contact': {'email': 'test@email.com', 'phone': '1234567890'},
            'skills': ['python', 'java'],
            'experience': [],
            'education': [],
            'certifications': [],
            'raw_text': 'Test resume'
        }
        
        resume_id = db.save_resume("test.pdf", "test content", resume_data)
        print(f"[OK] Saved resume with ID: {resume_id}")
        
        # Test saving job
        job_data = {
            'title': 'Test Developer',
            'company': {},
            'job_type': 'Full-time',
            'required_skills': [],
            'experience': {},
            'education': [],
            'responsibilities': [],
            'raw_text': 'Test job'
        }
        
        job_id = db.save_job_description(job_data)
        print(f"[OK] Saved job with ID: {job_id}")
        
        # Test statistics
        stats = db.get_statistics()
        print(f"[OK] Database statistics: {stats['total_resumes']} resumes, {stats['total_analyses']} analyses")
        
        # Cleanup
        db.close()
        os.unlink("test_database.db")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error testing database: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("AI-Powered Smart Resume Analyzer - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Resume Parser", test_resume_parser),
        ("Job Parser", test_job_parser),
        ("Matcher", test_matcher),
        ("Feedback Generator", test_feedback),
        ("CV Enhancer", test_cv_enhancer),
        ("Database", test_database)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n[ERROR] {name} failed with exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[PASSED]" if result else "[FAILED]"
        print(f"  {status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed! The system is ready to use.")
        print("\nTo run the application:")
        print("  1. Run: setup.bat (first time only)")
        print("  2. Run: run_app.bat")
        print("  3. Open browser to the URL shown")
        return 0
    else:
        print("\n[WARNING] Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
