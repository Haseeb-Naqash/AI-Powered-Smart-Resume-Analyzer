"""
CV Enhancer Module
Generates enhanced/resume optimization suggestions based on job requirements
"""

from typing import Dict, List, Optional
from datetime import datetime


class CVEnhancer:
    """Generate enhanced CV content based on job requirements and feedback"""
    
    def __init__(self):
        self.action_verbs = [
            'Achieved', 'Accelerated', 'Automated', 'Built', 'Created', 'Designed',
            'Developed', 'Enhanced', 'Implemented', 'Improved', 'Led', 'Managed',
            'Optimized', 'Orchestrated', 'Pioneered', 'Reduced', 'Streamlined',
            'Transformed', 'Spearheaded', 'Delivered', 'Engineered', 'Architected'
        ]
    
    def enhance_skills_section(self, resume_skills: List[str], 
                               missing_skills: List[str],
                               job_skills: List[Dict]) -> Dict:
        """Enhance skills section with recommendations"""
        enhanced = {
            'current_skills': resume_skills,
            'skills_to_add': missing_skills,
            'suggested_grouping': {},
            'learning_resources': []
        }
        
        # Group skills by category
        skill_categories = {
            'Programming Languages': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'swift'],
            'Web Technologies': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'fastapi'],
            'Databases': ['sql', 'mongodb', 'postgresql', 'mysql', 'nosql', 'redis', 'oracle'],
            'Cloud & DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'ci/cd', 'terraform'],
            'Data Science & ML': ['machine learning', 'deep learning', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'scikit-learn'],
            'Tools & Practices': ['git', 'agile', 'scrum', 'testing', 'linux', 'bash', 'microservices']
        }
        
        all_skills = list(set(resume_skills + missing_skills))
        
        for category, skills in skill_categories.items():
            matching = [s for s in all_skills if s in skills]
            if matching:
                enhanced['suggested_grouping'][category] = matching
        
        # Add learning resources for missing skills
        for skill in missing_skills[:5]:
            enhanced['learning_resources'].append({
                'skill': skill,
                'suggestion': f"Complete '{skill}' course on Coursera/Udemy/edX",
                'timeline': '2-4 weeks',
                'priority': 'high' if skill in missing_skills[:3] else 'medium'
            })
        
        return enhanced
    
    def enhance_experience_section(self, resume_experience: List[Dict],
                                   job_responsibilities: List[str],
                                   missing_skills: List[str]) -> List[Dict]:
        """Enhance experience section with better descriptions"""
        enhanced_experience = []
        
        for exp in resume_experience:
            enhanced_exp = exp.copy()
            
            # Enhance position description if missing details
            if not exp.get('details') or len(exp.get('details', [])) < 3:
                # Generate suggested bullet points
                suggestions = self._generate_experience_suggestions(
                    exp.get('position', ''),
                    job_responsibilities,
                    missing_skills
                )
                enhanced_exp['suggested_additions'] = suggestions
            
            # Add action verb suggestions
            enhanced_exp['improvement_tips'] = [
                "Start each bullet point with a strong action verb",
                "Quantify achievements with numbers and percentages",
                "Focus on impact and results, not just responsibilities",
                "Use keywords from the job description"
            ]
            
            enhanced_experience.append(enhanced_exp)
        
        return enhanced_experience
    
    def _generate_experience_suggestions(self, position: str,
                                         job_responsibilities: List[str],
                                         missing_skills: List[str]) -> List[str]:
        """Generate suggested experience bullet points"""
        suggestions = []
        
        position_lower = position.lower()
        
        # Generate based on job responsibilities
        for resp in job_responsibilities[:3]:
            verb = self.action_verbs[len(suggestions) % len(self.action_verbs)]
            suggestion = f"{verb} {resp.lower()}"
            suggestions.append(suggestion)
        
        # Add skill-based suggestions
        for skill in missing_skills[:2]:
            verb = self.action_verbs[len(suggestions) % len(self.action_verbs)]
            suggestion = f"{verb} projects utilizing {skill}"
            suggestions.append(suggestion)
        
        # Generic strong bullet points
        if len(suggestions) < 4:
            suggestions.append(
                f"{self.action_verbs[0]} measurable improvements in system performance and efficiency"
            )
        
        return suggestions
    
    def enhance_education_section(self, resume_education: List[Dict],
                                  job_education: List[Dict],
                                  missing_skills: List[str]) -> Dict:
        """Enhance education section with certification recommendations"""
        enhanced = {
            'current_education': resume_education,
            'recommended_certifications': [],
            'recommended_courses': []
        }
        
        # Recommend certifications based on missing skills
        certification_map = {
            'aws': ['AWS Certified Cloud Practitioner', 'AWS Solutions Architect Associate'],
            'azure': ['Microsoft Azure Fundamentals', 'Azure Administrator Associate'],
            'gcp': ['Google Cloud Digital Leader', 'Cloud Engineer'],
            'python': ['PCAP - Certified Associate in Python Programming'],
            'java': ['Oracle Certified Professional Java Programmer'],
            'machine learning': ['TensorFlow Developer Certificate', 'AWS ML Specialty'],
            'project management': ['PMP - Project Management Professional', 'CAPM'],
            'agile': ['Certified ScrumMaster (CSM)', 'PMI-ACP'],
            'security': ['CompTIA Security+', 'CISSP'],
            'docker': ['Docker Certified Associate']
        }
        
        for skill in missing_skills:
            if skill in certification_map:
                for cert in certification_map[skill]:
                    enhanced['recommended_certifications'].append({
                        'name': cert,
                        'related_skill': skill,
                        'provider': self._get_cert_provider(cert),
                        'difficulty': 'Intermediate'
                    })
        
        # Recommend online courses
        course_platforms = ['Coursera', 'edX', 'Udemy', 'Pluralsight', 'LinkedIn Learning']
        for skill in missing_skills[:3]:
            enhanced['recommended_courses'].append({
                'topic': skill.title(),
                'platform': course_platforms[len(enhanced['recommended_courses']) % len(course_platforms)],
                'duration': '4-6 weeks',
                'level': 'Beginner to Intermediate'
            })
        
        return enhanced
    
    def _get_cert_provider(self, cert_name: str) -> str:
        """Get certification provider from name"""
        if 'AWS' in cert_name:
            return 'Amazon Web Services'
        elif 'Azure' in cert_name or 'Microsoft' in cert_name:
            return 'Microsoft'
        elif 'Google' in cert_name:
            return 'Google Cloud'
        elif 'Oracle' in cert_name:
            return 'Oracle'
        elif 'TensorFlow' in cert_name:
            return 'Google'
        elif 'PMP' in cert_name or 'PMI' in cert_name:
            return 'Project Management Institute'
        elif 'Scrum' in cert_name:
            return 'Scrum Alliance'
        elif 'CompTIA' in cert_name:
            return 'CompTIA'
        else:
            return 'Various Providers'
    
    def generate_summary_statement(self, resume_data: Dict, 
                                   job_data: Dict,
                                   matched_skills: List[str]) -> str:
        """Generate a tailored professional summary statement"""
        name = resume_data.get('name', 'Professional')
        skills = matched_skills[:5] if matched_skills else resume_data.get('skills', [])[:5]
        
        # Determine experience level
        experience = resume_data.get('experience', [])
        years = len(experience) * 2 if experience else 0
        
        if years >= 8:
            level = "Senior"
        elif years >= 4:
            level = "Mid-level"
        else:
            level = "Junior"
        
        # Get job title
        job_title = job_data.get('title', 'Professional')
        
        # Create skills string
        if len(skills) >= 3:
            skills_str = f"{skills[0]}, {skills[1]}, and {skills[2]}"
        elif len(skills) == 2:
            skills_str = f"{skills[0]} and {skills[1]}"
        elif len(skills) == 1:
            skills_str = skills[0]
        else:
            skills_str = "modern technologies"
        
        summary = (
            f"{level} {job_title} with {years}+ years of experience specializing in "
            f"{skills_str}. Proven track record of delivering high-quality solutions "
            f"and driving business value through innovative technology implementations. "
            f"Seeking to leverage expertise in a challenging {job_title} role."
        )
        
        return summary
    
    def generate_enhanced_cv(self, resume_data: Dict, job_data: Dict,
                             match_result: Dict, feedback: Dict) -> Dict:
        """
        Generate complete enhanced CV with all recommendations
        
        Returns:
            Dictionary with enhanced CV content and suggestions
        """
        matched_skills = match_result.get('matched_skills', [])
        missing_skills = match_result.get('missing_skills', [])
        
        # Enhance each section
        enhanced_skills = self.enhance_skills_section(
            resume_data.get('skills', []),
            missing_skills,
            job_data.get('required_skills', [])
        )
        
        enhanced_experience = self.enhance_experience_section(
            resume_data.get('experience', []),
            job_data.get('responsibilities', []),
            missing_skills
        )
        
        enhanced_education = self.enhance_education_section(
            resume_data.get('education', []),
            job_data.get('education', []),
            missing_skills
        )
        
        # Generate summary statement
        summary_statement = self.generate_summary_statement(
            resume_data, job_data, matched_skills
        )
        
        # Compile improvements made
        improvements = []
        
        if missing_skills:
            improvements.append(f"Identified {len(missing_skills)} skills to develop")
        if enhanced_skills['suggested_grouping']:
            improvements.append("Reorganized skills into logical categories")
        if summary_statement:
            improvements.append("Generated tailored professional summary")
        if enhanced_education['recommended_certifications']:
            improvements.append(f"Recommended {len(enhanced_education['recommended_certifications'])} relevant certifications")
        
        # Generate formatted CV content
        formatted_cv = self._format_cv_content(
            resume_data, enhanced_skills, enhanced_experience,
            enhanced_education, summary_statement, job_data
        )
        
        return {
            'summary_statement': summary_statement,
            'enhanced_skills': enhanced_skills,
            'enhanced_experience': enhanced_experience,
            'enhanced_education': enhanced_education,
            'formatted_cv': formatted_cv,
            'improvements_made': improvements,
            'action_items': self._generate_action_items(feedback, missing_skills),
            'generated_at': datetime.now().isoformat()
        }
    
    def _format_cv_content(self, resume_data: Dict, enhanced_skills: Dict,
                           enhanced_experience: List[Dict], enhanced_education: Dict,
                           summary: str, job_data: Dict) -> str:
        """Format enhanced CV as readable text"""
        lines = []
        
        # Header
        name = resume_data.get('name', 'Your Name')
        contact = resume_data.get('contact', {})
        
        lines.append("=" * 60)
        lines.append(f"ENHANCED CV - Tailored for: {job_data.get('title', 'Position')}")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"Name: {name}")
        if contact.get('email'):
            lines.append(f"Email: {contact.get('email')}")
        if contact.get('phone'):
            lines.append(f"Phone: {contact.get('phone')}")
        if contact.get('linkedin'):
            lines.append(f"LinkedIn: {contact.get('linkedin')}")
        lines.append("")
        
        # Summary
        lines.append("-" * 60)
        lines.append("PROFESSIONAL SUMMARY")
        lines.append("-" * 60)
        lines.append(summary)
        lines.append("")
        
        # Skills
        lines.append("-" * 60)
        lines.append("SKILLS (Enhanced)")
        lines.append("-" * 60)
        for category, skills in enhanced_skills.get('suggested_grouping', {}).items():
            lines.append(f"{category}: {', '.join(skills)}")
        lines.append("")
        
        # Skills to Develop
        if enhanced_skills.get('skills_to_add'):
            lines.append("-" * 60)
            lines.append("SKILLS TO DEVELOP")
            lines.append("-" * 60)
            for skill in enhanced_skills['skills_to_add'][:5]:
                lines.append(f"• {skill}")
            lines.append("")
        
        # Experience
        lines.append("-" * 60)
        lines.append("EXPERIENCE (Enhanced)")
        lines.append("-" * 60)
        for exp in enhanced_experience:
            lines.append(f"Position: {exp.get('position', 'Not specified')}")
            if exp.get('dates'):
                lines.append(f"Duration: {exp.get('dates')}")
            if exp.get('suggested_additions'):
                lines.append("Suggested Bullet Points:")
                for suggestion in exp['suggested_additions']:
                    lines.append(f"  • {suggestion}")
            lines.append("")
        
        # Education
        lines.append("-" * 60)
        lines.append("EDUCATION & CERTIFICATIONS")
        lines.append("-" * 60)
        for edu in enhanced_education.get('current_education', []):
            lines.append(f"Degree: {edu.get('degree', 'Not specified')}")
            lines.append(f"Field: {edu.get('field', 'Not specified')}")
            lines.append(f"Institution: {edu.get('institution', 'Not specified')}")
            lines.append("")
        
        # Recommended Certifications
        if enhanced_education.get('recommended_certifications'):
            lines.append("-" * 60)
            lines.append("RECOMMENDED CERTIFICATIONS")
            lines.append("-" * 60)
            for cert in enhanced_education['recommended_certifications'][:5]:
                lines.append(f"• {cert['name']} - {cert['provider']}")
            lines.append("")
        
        lines.append("=" * 60)
        lines.append("Note: This is an enhanced version with suggestions for improvement")
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def _generate_action_items(self, feedback: Dict, missing_skills: List[str]) -> List[Dict]:
        """Generate prioritized action items"""
        action_items = []
        
        # High priority: Missing critical skills
        for skill in missing_skills[:3]:
            action_items.append({
                'action': f"Learn {skill}",
                'priority': 'high',
                'timeline': '2-4 weeks',
                'type': 'skill_development'
            })
        
        # Medium priority: Certifications
        action_items.append({
            'action': "Obtain relevant industry certification",
            'priority': 'medium',
            'timeline': '1-3 months',
            'type': 'certification'
        })
        
        # Medium priority: Projects
        action_items.append({
            'action': "Build portfolio projects showcasing required skills",
            'priority': 'medium',
            'timeline': '2-4 weeks',
            'type': 'portfolio'
        })
        
        # Low priority: Network
        action_items.append({
            'action': "Connect with professionals in the target role",
            'priority': 'low',
            'timeline': 'Ongoing',
            'type': 'networking'
        })
        
        return action_items


def generate_enhanced_cv(resume_data: Dict, job_data: Dict,
                         match_result: Dict, feedback: Dict) -> Dict:
    """
    Main function to generate enhanced CV
    
    Args:
        resume_data: Parsed resume data
        job_data: Parsed job description data
        match_result: Results from resume-job matching
        feedback: Generated feedback
    
    Returns:
        Dictionary with enhanced CV content
    """
    enhancer = CVEnhancer()
    return enhancer.generate_enhanced_cv(resume_data, job_data, match_result, feedback)


if __name__ == "__main__":
    print("CV Enhancer Module")
    print("Please use this module with the main application.")
