"""
Quick Database Preview Script
Shows all data stored in the database with detailed information
"""

import sys
import os
import json

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import get_db_manager


def print_separator(title=""):
    """Print a separator line"""
    print("\n" + "=" * 80)
    if title:
        print(f"  {title}")
        print("=" * 80)


def print_subseparator(title=""):
    """Print a sub-separator line"""
    print("\n" + "-" * 60)
    if title:
        print(f"  {title}")
        print("-" * 60)


def main():
    """Main function to preview all database data"""
    print_separator("AI-POWERED SMART RESUME ANALYZER - DATABASE PREVIEW")
    
    db = get_db_manager()
    
    # Get statistics
    stats = db.get_statistics()
    
    print("\nDATABASE STATISTICS")
    print(f"  Total Resumes:      {stats['total_resumes']}")
    print(f"  Total Jobs:         {stats['total_jobs']}")
    print(f"  Total Analyses:     {stats['total_analyses']}")
    print(f"  Enhanced CVs:       {stats['total_enhanced_cvs']}")
    print(f"  Average Score:      {stats['average_score']:.1f}%")
    
    # Get all resumes
    print_separator("ALL RESUMES")
    resumes = db.get_all_resumes()
    
    if resumes:
        for i, resume in enumerate(resumes, 1):
            print_subseparator(f"Resume #{i}")
            print(f"  ID:             {resume.get('id', 'N/A')}")
            print(f"  Name:           {resume.get('candidate_name', 'N/A')}")
            print(f"  File:           {resume.get('file_name', 'N/A')}")
            print(f"  Email:          {resume.get('contact_email', 'N/A')}")
            print(f"  Phone:          {resume.get('contact_phone', 'N/A')}")
            print(f"  Created:        {resume.get('created_at', 'N/A')}")
            
            skills = json.loads(resume.get('skills', '[]'))
            print(f"  Skills Count:   {len(skills)}")
            if skills:
                print(f"  Top Skills:     {', '.join(skills[:5])}")
            
            education = json.loads(resume.get('education', '[]'))
            print(f"  Education:      {len(education)} entries")
            
            certs = json.loads(resume.get('certifications', '[]'))
            print(f"  Certifications: {len(certs) if certs != ['None mentioned'] else 0}")
    else:
        print("  No resumes found.")
    
    # Get all analyses
    print_separator("ANALYSIS HISTORY")
    analyses = db.get_analysis_history()
    
    if analyses:
        for i, analysis in enumerate(analyses, 1):
            print_subseparator(f"Analysis #{i}")
            print(f"  ID:             {analysis.get('id', 'N/A')}")
            print(f"  Candidate:      {analysis.get('candidate_name', 'N/A')}")
            print(f"  Job Title:      {analysis.get('job_title', 'N/A')}")
            print(f"  Overall Score:  {analysis.get('overall_score', 0):.1f}%")
            print(f"  Category:       {analysis.get('category', 'N/A')}")
            print(f"  Date:           {analysis.get('created_at', 'N/A')}")
            
            print("\n  Score Breakdown:")
            print(f"    - Skills:       {analysis.get('skills_score', 0):.1f}%")
            print(f"    - Experience:   {analysis.get('experience_score', 0):.1f}%")
            print(f"    - Education:    {analysis.get('education_score', 0):.1f}%")
            print(f"    - Similarity:   {analysis.get('similarity_score', 0):.1f}%")
            
            matched = json.loads(analysis.get('matched_skills', '[]'))
            missing = json.loads(analysis.get('missing_skills', '[]'))
            print(f"\n  Matched Skills: {len(matched)}")
            if matched:
                print(f"    {', '.join(matched[:5])}")
                if len(matched) > 5:
                    print(f"    ... and {len(matched) - 5} more")
            
            print(f"  Missing Skills: {len(missing)}")
            if missing:
                print(f"    {', '.join(missing[:5])}")
                if len(missing) > 5:
                    print(f"    ... and {len(missing) - 5} more")
            
            # Feedback summary
            feedback = json.loads(analysis.get('feedback', '{}'))
            if feedback:
                summary = feedback.get('summary', '')
                if summary:
                    print(f"\n  Feedback Summary:")
                    print(f"    {summary[:150]}...")
    else:
        print("  No analyses found.")
    
    # Get all enhanced CVs
    print_separator("ENHANCED CVS")
    enhanced_cvs = db.get_enhanced_cvs()
    
    if enhanced_cvs:
        for i, cv in enumerate(enhanced_cvs, 1):
            print_subseparator(f"Enhanced CV #{i}")
            print(f"  ID:             {cv.get('id', 'N/A')}")
            print(f"  Candidate:      {cv.get('candidate_name', 'N/A')}")
            print(f"  File Name:      {cv.get('file_name', 'N/A')}")
            print(f"  Resume ID:      {cv.get('resume_id', 'N/A')}")
            print(f"  Job ID:         {cv.get('job_id', 'N/A')}")
            print(f"  Created:        {cv.get('created_at', 'N/A')}")
            
            improvements = json.loads(cv.get('improvements_made', '[]'))
            print(f"\n  Improvements Made ({len(improvements)}):")
            for imp in improvements:
                print(f"    + {imp}")
            
            content = cv.get('enhanced_content', '')
            print(f"\n  CV Content Preview:")
            print(f"    Length: {len(content)} characters")
            if content:
                lines = content.split('\n')[:10]
                for line in lines:
                    print(f"    {line}")
                if len(content.split('\n')) > 10:
                    print("    ...")
    else:
        print("  No enhanced CVs found.")
    
    db.close()
    
    print_separator("DATABASE PREVIEW COMPLETE")
    print(f"\nTotal Records:")
    print(f"  - Resumes:      {stats['total_resumes']}")
    print(f"  - Analyses:     {stats['total_analyses']}")
    print(f"  - Enhanced CVs: {stats['total_enhanced_cvs']}")
    print("\n[OK] Database preview completed successfully!")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] Preview failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
