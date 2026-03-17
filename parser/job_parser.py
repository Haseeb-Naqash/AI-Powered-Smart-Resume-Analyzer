"""
Job Description Parser Module
Extracts requirements and qualifications from job descriptions
"""

import re
import spacy
from typing import Dict, List, Optional

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Please download spaCy model: python -m spacy download en_core_web_sm")
    raise


# Skills database (same as resume parser for consistency)
SKILLS_DATABASE = [
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust', 'swift',
    'sql', 'nosql', 'mongodb', 'postgresql', 'mysql', 'oracle', 'redis',
    'react', 'angular', 'vue', 'django', 'flask', 'fastapi', 'spring', 'express',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'ci/cd',
    'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
    'data analysis', 'pandas', 'numpy', 'matplotlib', 'seaborn', 'tableau',
    'html', 'css', 'sass', 'bootstrap', 'tailwind', 'responsive design',
    'node.js', 'django rest framework', 'graphql', 'rest api', 'microservices',
    'agile', 'scrum', 'project management', 'leadership', 'communication',
    'linux', 'unix', 'windows', 'bash', 'shell scripting',
    'testing', 'pytest', 'unittest', 'selenium', 'tdd',
    'excel', 'power bi', 'statistics', 'r', 'sas',
    'blockchain', 'solidity', 'web3', 'smart contracts',
    'mobile development', 'ios', 'android', 'react native', 'flutter',
    'ui/ux', 'figma', 'adobe xd', 'sketch',
    'devops', 'terraform', 'ansible', 'prometheus', 'grafana',
    'nlp', 'computer vision', 'opencv', 'transformers', 'bert',
    'cloud computing', 'serverless', 'lambda', 'functions',
    'security', 'cybersecurity', 'encryption', 'authentication',
    'big data', 'spark', 'hadoop', 'kafka', 'elastic search'
]

# Job level indicators
JOB_LEVELS = {
    'entry': ['entry', 'junior', 'associate', 'trainee', 'intern', 'fresher', '0-2 years'],
    'mid': ['mid', 'middle', 'senior', 'experienced', '3-5 years', '5+ years'],
    'senior': ['senior', 'lead', 'principal', 'staff', '8+ years', '10+ years'],
    'executive': ['director', 'vp', 'vice president', 'chief', 'cto', 'ceo', 'cfo', 'head of']
}

# Education requirements
EDUCATION_REQUIREMENTS = {
    'high_school': ['high school', 'secondary school', 'diploma', 'ged'],
    'bachelor': ['bachelor', 'bs', 'ba', 'b.tech', 'b.e', 'undergraduate'],
    'master': ['master', 'ms', 'ma', 'm.tech', 'mba', 'postgraduate'],
    'phd': ['phd', 'doctorate', 'ph.d', 'doctor']
}


def extract_job_title(text: str) -> str:
    """Extract job title from job description"""
    # Look for common title patterns
    title_patterns = [
        r'^(?:we are (?:looking for|hiring|seeking)\s+(?:a|an)\s+)?([A-Za-z\s]+(?:Engineer|Developer|Manager|Analyst|Designer|Architect|Consultant|Director|Lead|Specialist|Coordinator|Administrator|Scientist|Researcher))',
        r'(?:position|role|title)[:\s]+([A-Za-z\s]+(?:Engineer|Developer|Manager|Analyst|Designer|Architect|Consultant|Director|Lead|Specialist|Coordinator|Administrator|Scientist|Researcher))',
        r'^([A-Za-z\s]+(?:Engineer|Developer|Manager|Analyst|Designer|Architect|Consultant|Director|Lead|Specialist|Coordinator|Administrator|Scientist|Researcher))'
    ]
    
    for pattern in title_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1).strip()
    
    # If no pattern matched, try first sentence
    sentences = text.split('.')
    if sentences:
        first_sentence = sentences[0].strip()
        if len(first_sentence) < 100:
            return first_sentence
    
    return "Position"


def extract_required_skills(text: str) -> List[Dict]:
    """Extract required skills from job description with priority"""
    text_lower = text.lower()
    required_skills = []
    
    # Define sections that indicate required skills
    required_sections = [
        r'(?:required|must have|essential|mandatory|key|core).*?(?:skills|qualifications|requirements)',
        r'(?:skills|qualifications|requirements).*?(?:required|must have|essential)',
        r'(?:you should|you must|candidate must|requires?|looking for)'
    ]
    
    # Find required section
    required_text = ""
    for section_pattern in required_sections:
        match = re.search(section_pattern + r'.*?(?=\n\n|\Z)', text, re.IGNORECASE | re.DOTALL)
        if match:
            required_text = match.group(0)
            break
    
    if not required_text:
        required_text = text
    
    # Extract skills with priority
    for skill in SKILLS_DATABASE:
        pattern = r'\b' + re.escape(skill) + r'\b'
        
        # Check if it's in required section (higher priority)
        if re.search(pattern, required_text.lower()):
            # Check for experience level with skill
            exp_pattern = r'(\d+\+?\s*(?:years?|yrs?))\s*(?:of\s*)?' + re.escape(skill)
            exp_match = re.search(exp_pattern, text_lower)
            
            required_skills.append({
                'skill': skill,
                'priority': 'required',
                'experience': exp_match.group(1) if exp_match else None
            })
        # Check if mentioned elsewhere (nice to have)
        elif re.search(pattern, text_lower):
            required_skills.append({
                'skill': skill,
                'priority': 'preferred',
                'experience': None
            })
    
    return required_skills


def extract_experience_requirements(text: str) -> Dict:
    """Extract experience requirements from job description"""
    text_lower = text.lower()
    
    experience = {
        'min_years': 0,
        'max_years': None,
        'required': False,
        'details': []
    }
    
    # Look for year patterns
    year_patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)',
        r'(?:experience|exp)[\s:]+(\d+)\+?\s*(?:years?|yrs?)',
        r'(\d+)\s*-\s*(\d+)\s*(?:years?|yrs?)',
        r'minimum\s+(\d+)\s*(?:years?|yrs?)',
        r'at least\s+(\d+)\s*(?:years?|yrs?)'
    ]
    
    for pattern in year_patterns:
        matches = re.findall(pattern, text_lower)
        if matches:
            if isinstance(matches[0], tuple):
                # Range pattern
                experience['min_years'] = int(matches[0][0])
                if matches[0][1]:
                    experience['max_years'] = int(matches[0][1])
            else:
                experience['min_years'] = max(experience['min_years'], int(matches[0]))
            experience['required'] = True
            break
    
    # Extract experience details
    exp_section = re.search(
        r'(?:experience|qualifications|requirements).*?(?=\n\n|\Z)',
        text, re.IGNORECASE | re.DOTALL
    )
    if exp_section:
        sentences = exp_section.group(0).split('\n')
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and len(sentence) > 10:
                experience['details'].append(sentence)
    
    return experience


def extract_education_requirements(text: str) -> List[Dict]:
    """Extract education requirements from job description"""
    text_lower = text.lower()
    education_requirements = []
    
    for edu_level, keywords in EDUCATION_REQUIREMENTS.items():
        for keyword in keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text_lower):
                # Try to find field of study
                field_pattern = r'(?:in|field of|discipline of|major in)\s+([a-zA-Z\s]+?)(?:\.|,|from|$)'
                field_match = re.search(field_pattern, text[max(0, text_lower.find(keyword)-50):text_lower.find(keyword)+100], re.IGNORECASE)
                
                education_requirements.append({
                    'level': edu_level,
                    'field': field_match.group(1).strip() if field_match else 'Any field',
                    'required': 'preferred' not in text_lower[max(0, text_lower.find(keyword)-50):text_lower.find(keyword)+50]
                })
                break
    
    if not education_requirements:
        # Check for generic education mention
        if any(kw in text_lower for kw in ['degree', 'education', 'qualification', 'university', 'college']):
            education_requirements.append({
                'level': 'bachelor',
                'field': 'Relevant field',
                'required': True
            })
    
    return education_requirements if education_requirements else [{'level': 'not specified', 'field': 'Any', 'required': False}]


def extract_job_type(text: str) -> str:
    """Extract job type (full-time, part-time, contract, etc.)"""
    text_lower = text.lower()
    
    job_types = {
        'Full-time': ['full-time', 'full time', 'fulltime', 'permanent'],
        'Part-time': ['part-time', 'part time', 'parttime'],
        'Contract': ['contract', 'contractual', 'freelance', 'consulting'],
        'Internship': ['internship', 'intern', 'trainee'],
        'Remote': ['remote', 'work from home', 'wfh', 'distributed'],
        'Hybrid': ['hybrid', 'flexible']
    }
    
    found_types = []
    for job_type, keywords in job_types.items():
        if any(keyword in text_lower for keyword in keywords):
            found_types.append(job_type)
    
    return ', '.join(found_types) if found_types else 'Not specified'


def extract_responsibilities(text: str) -> List[str]:
    """Extract job responsibilities from description"""
    responsibilities = []
    
    # Look for responsibilities section
    resp_patterns = [
        r'(?:responsibilities|duties|what you\'ll do|key responsibilities).*?(?=\n\n|\Z)',
        r'(?:you will|you\'ll|your role).*?(?=\n\n|\Z)'
    ]
    
    resp_section = ""
    for pattern in resp_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            resp_section = match.group(0)
            break
    
    if resp_section:
        # Split by bullet points or newlines
        lines = re.split(r'[•\-\*]|\n', resp_section)
        for line in lines:
            line = line.strip()
            if line and len(line) > 10 and not any(kw in line.lower() 
                for kw in ['responsibilities', 'duties', 'what you']):
                responsibilities.append(line)
    
    return responsibilities if responsibilities else ['Responsibilities not specified']


def extract_company_info(text: str) -> Dict:
    """Extract company information from job description"""
    company_info = {
        'name': '',
        'location': '',
        'industry': '',
        'size': ''
    }
    
    # Company name patterns
    company_patterns = [
        r'(?:at|from|company[:\s]+)\s*([A-Z][A-Za-z\s]+(?:Inc|Ltd|LLC|Corp|Company|Technologies|Solutions|Systems))',
        r'([A-Z][A-Za-z\s]+(?:Inc|Ltd|LLC|Corp|Company|Technologies|Solutions|Systems))'
    ]
    
    for pattern in company_patterns:
        match = re.search(pattern, text)
        if match:
            company_info['name'] = match.group(1).strip()
            break
    
    # Location patterns
    location_patterns = [
        r'(?:location|based|office)[:\s]+([A-Za-z\s,]+?)(?:\.|\n|$)',
        r'(?:remote|hybrid)\s*(?:with\s+travel\s+to\s+)?([A-Za-z\s,]+)?'
    ]
    
    for pattern in location_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match and match.group(1):
            company_info['location'] = match.group(1).strip()
            break
    
    # Industry
    industry_keywords = ['technology', 'healthcare', 'finance', 'retail', 'manufacturing', 
                         'education', 'consulting', 'software', 'saas', 'fintech', 'healthtech']
    text_lower = text.lower()
    for industry in industry_keywords:
        if industry in text_lower:
            company_info['industry'] = industry.title()
            break
    
    # Company size
    size_patterns = [
        r'(\d+\+?)\s*(?:employees|staff|team members)',
        r'(?:startup|small|medium|large|enterprise)\s*(?:company|organization|team)'
    ]
    
    for pattern in size_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            company_info['size'] = match.group(0)
            break
    
    return company_info


def parse_job_description(text: str) -> Dict:
    """
    Main function to parse a job description
    
    Args:
        text: Job description text
    
    Returns:
        Dictionary containing all extracted information
    """
    try:
        job_data = {
            'title': extract_job_title(text),
            'company': extract_company_info(text),
            'job_type': extract_job_type(text),
            'required_skills': extract_required_skills(text),
            'experience': extract_experience_requirements(text),
            'education': extract_education_requirements(text),
            'responsibilities': extract_responsibilities(text),
            'raw_text': text
        }
        
        return job_data
    
    except Exception as e:
        return {
            'error': str(e),
            'title': 'Error parsing job description',
            'company': {},
            'job_type': 'Not specified',
            'required_skills': [],
            'experience': {'min_years': 0, 'required': False, 'details': []},
            'education': [],
            'responsibilities': [],
            'raw_text': text
        }


if __name__ == "__main__":
    print("Job Description Parser Module")
    print("Please use this module with the main application.")
