"""
NLP-based Matching and Scoring Module
Compares resumes against job descriptions and generates match scores
"""

import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, List, Tuple
import numpy as np

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Please download spaCy model: python -m spacy download en_core_web_sm")
    raise


class ResumeMatcher:
    """Class to match resumes against job descriptions"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=1000
        )
    
    def calculate_skill_match(self, resume_skills: List[str], 
                              job_skills: List[Dict]) -> Tuple[float, List[str], List[str]]:
        """
        Calculate skill match score between resume and job requirements
        
        Returns:
            Tuple of (score, matched_skills, missing_skills)
        """
        if not resume_skills or not job_skills:
            return 0.0, [], []
        
        # Normalize skills for comparison
        resume_skills_lower = [s.lower().strip() for s in resume_skills]
        required_skills = [s['skill'].lower().strip() for s in job_skills if s.get('priority') == 'required']
        preferred_skills = [s['skill'].lower().strip() for s in job_skills if s.get('priority') == 'preferred']
        
        matched_skills = []
        missing_required = []
        missing_preferred = []
        
        # Check required skills
        for skill in required_skills:
            if skill in resume_skills_lower:
                matched_skills.append(skill)
            else:
                # Check for partial matches
                partial_match = False
                for resume_skill in resume_skills_lower:
                    if skill in resume_skill or resume_skill in skill:
                        matched_skills.append(skill)
                        partial_match = True
                        break
                if not partial_match:
                    missing_required.append(skill)
        
        # Check preferred skills
        for skill in preferred_skills:
            if skill in resume_skills_lower:
                matched_skills.append(skill)
            else:
                missing_preferred.append(skill)
        
        # Calculate score
        if required_skills:
            required_score = len(matched_skills) / len(required_skills) * 100
        else:
            required_score = 0
        
        if preferred_skills:
            preferred_score = len([s for s in matched_skills if s in preferred_skills]) / len(preferred_skills) * 100
        else:
            preferred_score = 100
        
        # Weighted score: 70% required, 30% preferred
        total_score = (required_score * 0.7) + (preferred_score * 0.3)
        
        return total_score, list(set(matched_skills)), list(set(missing_required + missing_preferred))
    
    def calculate_experience_match(self, resume_experience: List[Dict], 
                                   job_experience: Dict) -> float:
        """Calculate experience match score"""
        if not job_experience.get('required') or job_experience.get('min_years', 0) == 0:
            return 100.0  # No experience requirement
        
        required_years = job_experience.get('min_years', 0)
        
        # Try to extract years from resume
        total_years = 0
        for exp in resume_experience:
            if 'dates' in exp and exp['dates']:
                # Try to parse years from dates
                import re
                years_match = re.search(r'(\d+)\s*(?:years?|yrs?)', str(exp['dates']), re.IGNORECASE)
                if years_match:
                    total_years += int(years_match.group(1))
        
        # If no explicit years found, estimate from number of positions
        if total_years == 0 and resume_experience:
            total_years = len(resume_experience) * 2  # Assume 2 years per position
        
        # Calculate score
        if total_years >= required_years:
            return 100.0
        else:
            # Partial score for close matches
            return max(0, (total_years / required_years) * 100)
    
    def calculate_education_match(self, resume_education: List[Dict], 
                                  job_education: List[Dict]) -> float:
        """Calculate education match score"""
        if not job_education or job_education[0].get('level') == 'not specified':
            return 100.0  # No education requirement
        
        # Education level hierarchy
        edu_hierarchy = {
            'high_school': 1,
            'bachelor': 2,
            'master': 3,
            'phd': 4
        }
        
        # Get highest education from resume
        resume_max_level = 0
        for edu in resume_education:
            level = edu.get('degree', '').lower()
            for edu_level in edu_hierarchy.keys():
                if edu_level in level:
                    resume_max_level = max(resume_max_level, edu_hierarchy[edu_level])
        
        # Get required education level
        required_level = 0
        for edu in job_education:
            if edu.get('required', False):
                level = edu.get('level', '').lower()
                if level in edu_hierarchy:
                    required_level = max(required_level, edu_hierarchy[level])
        
        if required_level == 0:
            return 100.0
        
        if resume_max_level >= required_level:
            return 100.0
        else:
            # Partial score for close matches
            return (resume_max_level / required_level) * 80
    
    def calculate_text_similarity(self, resume_text: str, job_text: str) -> float:
        """Calculate overall text similarity using TF-IDF and cosine similarity"""
        try:
            # Clean texts
            texts = [resume_text, job_text]
            
            # Vectorize
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return similarity * 100  # Convert to percentage
        except Exception:
            return 50.0  # Default score if calculation fails
    
    def calculate_semantic_similarity(self, resume_text: str, job_text: str) -> float:
        """Calculate semantic similarity using spaCy"""
        try:
            # Process texts with spaCy
            doc1 = nlp(resume_text[:10000])  # Limit length for performance
            doc2 = nlp(job_text[:10000])
            
            # Calculate similarity
            similarity = doc1.similarity(doc2)
            
            return similarity * 100  # Convert to percentage
        except Exception:
            return 50.0  # Default score if calculation fails
    
    def calculate_overall_score(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        Calculate overall match score between resume and job description
        
        Returns:
            Dictionary with scores and detailed analysis
        """
        # Extract relevant data
        resume_skills = resume_data.get('skills', [])
        job_skills = job_data.get('required_skills', [])
        
        resume_experience = resume_data.get('experience', [])
        job_experience = job_data.get('experience', {})
        
        resume_education = resume_data.get('education', [])
        job_education = job_data.get('education', [])
        
        resume_text = resume_data.get('raw_text', '')
        job_text = job_data.get('raw_text', '')
        
        # Calculate individual scores
        skill_score, matched_skills, missing_skills = self.calculate_skill_match(
            resume_skills, job_skills
        )
        
        experience_score = self.calculate_experience_match(
            resume_experience, job_experience
        )
        
        education_score = self.calculate_education_match(
            resume_education, job_education
        )
        
        text_similarity = self.calculate_text_similarity(resume_text, job_text)
        
        # Calculate weighted overall score
        weights = {
            'skills': 0.40,
            'experience': 0.25,
            'education': 0.15,
            'similarity': 0.20
        }
        
        overall_score = (
            skill_score * weights['skills'] +
            experience_score * weights['experience'] +
            education_score * weights['education'] +
            text_similarity * weights['similarity']
        )
        
        # Determine match category
        if overall_score >= 80:
            category = "Excellent Match"
        elif overall_score >= 60:
            category = "Good Match"
        elif overall_score >= 40:
            category = "Moderate Match"
        else:
            category = "Low Match"
        
        return {
            'overall_score': round(overall_score, 2),
            'category': category,
            'breakdown': {
                'skills_score': round(skill_score, 2),
                'experience_score': round(experience_score, 2),
                'education_score': round(education_score, 2),
                'similarity_score': round(text_similarity, 2)
            },
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'weights': weights
        }


def match_resume_to_job(resume_data: Dict, job_data: Dict) -> Dict:
    """
    Main function to match a resume against a job description
    
    Args:
        resume_data: Parsed resume data
        job_data: Parsed job description data
    
    Returns:
        Dictionary with match scores and analysis
    """
    matcher = ResumeMatcher()
    return matcher.calculate_overall_score(resume_data, job_data)


if __name__ == "__main__":
    print("Resume Matcher Module")
    print("Please use this module with the main application.")
