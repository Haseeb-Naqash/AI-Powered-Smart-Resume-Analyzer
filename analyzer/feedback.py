"""
Feedback Generation Module
Generates actionable feedback and recommendations for resume improvement
"""

from typing import Dict, List, Optional
from datetime import datetime


class FeedbackGenerator:
    """Generate detailed feedback based on resume-job match analysis"""
    
    def __init__(self):
        self.skill_recommendations = {
            'python': 'Consider taking advanced Python courses or working on Python projects',
            'java': 'Build Java projects or contribute to open-source Java repositories',
            'javascript': 'Practice modern JavaScript (ES6+) and build interactive web applications',
            'typescript': 'Learn TypeScript to improve code quality in large projects',
            'sql': 'Practice SQL queries and database design on platforms like LeetCode or HackerRank',
            'aws': 'Consider AWS certifications (Cloud Practitioner, Solutions Architect)',
            'docker': 'Build containerized applications and learn Docker Compose',
            'kubernetes': 'Learn container orchestration with Kubernetes fundamentals',
            'machine learning': 'Work on ML projects using real datasets and deploy models',
            'react': 'Build React applications with hooks and state management',
            'node.js': 'Create REST APIs and learn Express.js framework',
            'git': 'Practice Git workflows and contribute to collaborative projects',
            'ci/cd': 'Learn Jenkins, GitHub Actions, or GitLab CI/CD pipelines',
            'agile': 'Consider Agile/Scrum certification or participate in Agile projects'
        }
    
    def generate_skill_feedback(self, matched_skills: List[str], 
                                missing_skills: List[str],
                                resume_skills: List[str]) -> Dict:
        """Generate feedback for skills section"""
        feedback = {
            'strengths': [],
            'improvements': [],
            'recommendations': []
        }
        
        # Strengths
        if matched_skills:
            feedback['strengths'].append(
                f"You have {len(matched_skills)} skills that match the job requirements: " +
                ", ".join(matched_skills[:5]) + ("..." if len(matched_skills) > 5 else "")
            )
        
        # Areas for improvement
        if missing_skills:
            feedback['improvements'].append(
                f"Missing {len(missing_skills)} required/preferred skills: " +
                ", ".join(missing_skills[:5]) + ("..." if len(missing_skills) > 5 else "")
            )
            
            # Add specific recommendations
            for skill in missing_skills[:5]:
                if skill in self.skill_recommendations:
                    feedback['recommendations'].append({
                        'skill': skill,
                        'action': self.skill_recommendations[skill],
                        'priority': 'high' if skill in missing_skills[:3] else 'medium'
                    })
                else:
                    feedback['recommendations'].append({
                        'skill': skill,
                        'action': f'Learn {skill} through online courses or hands-on projects',
                        'priority': 'high' if skill in missing_skills[:3] else 'medium'
                    })
        
        # Skill diversity check
        skill_categories = {
            'Programming': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#'],
            'Web Development': ['react', 'angular', 'vue', 'html', 'css', 'node.js'],
            'Database': ['sql', 'mongodb', 'postgresql', 'mysql', 'nosql'],
            'Cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes'],
            'ML/AI': ['machine learning', 'deep learning', 'tensorflow', 'pytorch'],
            'Tools': ['git', 'jenkins', 'ci/cd', 'linux', 'bash']
        }
        
        covered_categories = []
        for category, skills in skill_categories.items():
            if any(skill in resume_skills for skill in skills):
                covered_categories.append(category)
        
        if len(covered_categories) >= 4:
            feedback['strengths'].append(
                f"Good skill diversity across {len(covered_categories)} categories: " +
                ", ".join(covered_categories)
            )
        elif len(covered_categories) >= 2:
            feedback['improvements'].append(
                f"Consider expanding skills into additional categories. Currently strong in: " +
                ", ".join(covered_categories)
            )
        else:
            feedback['recommendations'].append({
                'skill': 'skill diversification',
                'action': 'Broaden your skill set across multiple technology categories',
                'priority': 'medium'
            })
        
        return feedback
    
    def generate_experience_feedback(self, resume_experience: List[Dict],
                                     job_experience: Dict,
                                     experience_score: float) -> Dict:
        """Generate feedback for experience section"""
        feedback = {
            'strengths': [],
            'improvements': [],
            'recommendations': []
        }
        
        if experience_score >= 80:
            feedback['strengths'].append(
                "Your experience level aligns well with the job requirements"
            )
        elif experience_score >= 50:
            feedback['improvements'].append(
                "Your experience is close to requirements but could be strengthened"
            )
            feedback['recommendations'].append({
                'area': 'experience',
                'action': 'Highlight transferable skills and relevant projects to compensate for experience gap',
                'priority': 'high'
            })
        else:
            feedback['improvements'].append(
                "Consider applying to positions with lower experience requirements or build more relevant experience"
            )
            feedback['recommendations'].append({
                'area': 'experience',
                'action': 'Gain experience through internships, freelance projects, or contributing to open-source',
                'priority': 'high'
            })
        
        # Check experience description quality
        if resume_experience:
            has_details = any(exp.get('details') for exp in resume_experience)
            if has_details:
                feedback['strengths'].append(
                    "Your experience entries include detailed descriptions"
                )
            else:
                feedback['recommendations'].append({
                    'area': 'experience details',
                    'action': 'Add specific achievements and responsibilities for each role using action verbs and quantifiable results',
                    'priority': 'medium'
                })
        
        return feedback
    
    def generate_education_feedback(self, resume_education: List[Dict],
                                    job_education: List[Dict],
                                    education_score: float) -> Dict:
        """Generate feedback for education section"""
        feedback = {
            'strengths': [],
            'improvements': [],
            'recommendations': []
        }
        
        if education_score >= 80:
            feedback['strengths'].append(
                "Your educational background meets the job requirements"
            )
        elif education_score >= 50:
            feedback['improvements'].append(
                "Consider pursuing additional certifications or courses to strengthen your educational profile"
            )
        else:
            feedback['recommendations'].append({
                'area': 'education',
                'action': 'Consider relevant certifications or online courses to demonstrate knowledge in the field',
                'priority': 'medium'
            })
        
        # Check for certifications
        has_certifications = any(
            'cert' in str(edu).lower() or 'certification' in str(edu).lower()
            for edu in resume_education
        )
        
        if not has_certifications:
            feedback['recommendations'].append({
                'area': 'certifications',
                'action': 'Add industry-recognized certifications relevant to the job (AWS, Google, Microsoft, etc.)',
                'priority': 'medium'
            })
        
        return feedback
    
    def generate_format_feedback(self, resume_data: Dict) -> Dict:
        """Generate feedback on resume format and presentation"""
        feedback = {
            'strengths': [],
            'improvements': [],
            'recommendations': []
        }
        
        # Check contact information
        contact = resume_data.get('contact', {})
        if contact.get('email'):
            feedback['strengths'].append("Contact email is included")
        else:
            feedback['improvements'].append("Add a professional email address")
        
        if contact.get('phone'):
            feedback['strengths'].append("Phone number is included")
        else:
            feedback['recommendations'].append({
                'area': 'contact',
                'action': 'Add a phone number for easier recruiter contact',
                'priority': 'low'
            })
        
        if contact.get('linkedin'):
            feedback['strengths'].append("LinkedIn profile is included")
        else:
            feedback['recommendations'].append({
                'area': 'linkedin',
                'action': 'Add your LinkedIn profile URL',
                'priority': 'medium'
            })
        
        if contact.get('github'):
            feedback['strengths'].append("GitHub profile is included (great for technical roles)")
        else:
            feedback['recommendations'].append({
                'area': 'portfolio',
                'action': 'Consider adding GitHub or portfolio link to showcase projects',
                'priority': 'low'
            })
        
        # Check resume length (approximate)
        raw_text = resume_data.get('raw_text', '')
        word_count = len(raw_text.split())
        
        if 400 <= word_count <= 800:
            feedback['strengths'].append("Resume length is appropriate (400-800 words)")
        elif word_count < 400:
            feedback['improvements'].append("Resume may be too brief. Consider adding more details about achievements and responsibilities")
        else:
            feedback['improvements'].append("Resume may be too long. Consider condensing to 1-2 pages")
        
        return feedback
    
    def generate_overall_feedback(self, match_result: Dict, 
                                  resume_data: Dict,
                                  job_data: Dict) -> Dict:
        """
        Generate comprehensive feedback based on all analysis
        
        Returns:
            Dictionary with complete feedback and recommendations
        """
        overall_score = match_result.get('overall_score', 0)
        category = match_result.get('category', 'Unknown')
        
        # Generate feedback for each section
        skill_feedback = self.generate_skill_feedback(
            match_result.get('matched_skills', []),
            match_result.get('missing_skills', []),
            resume_data.get('skills', [])
        )
        
        experience_feedback = self.generate_experience_feedback(
            resume_data.get('experience', []),
            job_data.get('experience', {}),
            match_result.get('breakdown', {}).get('experience_score', 0)
        )
        
        education_feedback = self.generate_education_feedback(
            resume_data.get('education', []),
            job_data.get('education', []),
            match_result.get('breakdown', {}).get('education_score', 0)
        )
        
        format_feedback = self.generate_format_feedback(resume_data)
        
        # Generate summary
        summary = self._generate_summary(overall_score, category, match_result)
        
        # Prioritize recommendations
        all_recommendations = (
            skill_feedback.get('recommendations', []) +
            experience_feedback.get('recommendations', []) +
            education_feedback.get('recommendations', []) +
            format_feedback.get('recommendations', [])
        )
        
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        all_recommendations.sort(key=lambda x: priority_order.get(x.get('priority', 'low'), 2))
        
        return {
            'summary': summary,
            'overall_score': overall_score,
            'category': category,
            'score_breakdown': match_result.get('breakdown', {}),
            'strengths': (
                skill_feedback.get('strengths', []) +
                experience_feedback.get('strengths', []) +
                education_feedback.get('strengths', []) +
                format_feedback.get('strengths', [])
            ),
            'areas_for_improvement': (
                skill_feedback.get('improvements', []) +
                experience_feedback.get('improvements', []) +
                education_feedback.get('improvements', []) +
                format_feedback.get('improvements', [])
            ),
            'recommendations': all_recommendations,
            'matched_skills': match_result.get('matched_skills', []),
            'missing_skills': match_result.get('missing_skills', []),
            'generated_at': datetime.now().isoformat()
        }
    
    def _generate_summary(self, score: float, category: str, 
                          match_result: Dict) -> str:
        """Generate a summary message based on the overall score"""
        missing_count = len(match_result.get('missing_skills', []))
        matched_count = len(match_result.get('matched_skills', []))
        
        if score >= 80:
            return (
                f"Excellent! Your resume is a strong match for this position ({score:.1f}%). "
                f"You have {matched_count} matching skills. "
                f"Consider addressing the {missing_count} missing skills to further strengthen your application."
            )
        elif score >= 60:
            return (
                f"Good match! Your resume aligns well with the job requirements ({score:.1f}%). "
                f"You have {matched_count} matching skills, but there are {missing_count} skills to develop. "
                f"Focus on the high-priority recommendations to improve your chances."
            )
        elif score >= 40:
            return (
                f"Moderate match ({score:.1f}%). Your profile shows potential but needs improvement. "
                f"Focus on acquiring the missing skills and highlighting relevant experience. "
                f"Review the detailed recommendations below."
            )
        else:
            return (
                f"Low match ({score:.1f}%). This position may require additional qualifications. "
                f"Consider building more relevant skills and experience, or look for positions "
                f"that better align with your current background."
            )


def generate_feedback(match_result: Dict, resume_data: Dict, 
                      job_data: Dict) -> Dict:
    """
    Main function to generate comprehensive feedback
    
    Args:
        match_result: Results from resume-job matching
        resume_data: Parsed resume data
        job_data: Parsed job description data
    
    Returns:
        Dictionary with complete feedback and recommendations
    """
    generator = FeedbackGenerator()
    return generator.generate_overall_feedback(match_result, resume_data, job_data)


if __name__ == "__main__":
    print("Feedback Generator Module")
    print("Please use this module with the main application.")
