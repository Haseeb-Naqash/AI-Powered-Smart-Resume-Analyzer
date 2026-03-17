"""
Resume Parser Module
Extracts key information from resumes in PDF or DOCX format
"""

import pdfplumber
import docx
import re
import spacy
from typing import Dict, List, Optional
from datetime import datetime

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Please download spaCy model: python -m spacy download en_core_web_sm")
    raise


# Common skills database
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

# Education patterns
EDUCATION_PATTERNS = {
    'bachelor': r'(?:bachelor|b\.?|bs?|ba|b\.?sc|b\.?a|b\.?tech|b\.?e|b\.?des)',
    'master': r'(?:master|m\.?|ms?|ma|m\.?sc|m\.?a|m\.?tech|m\.?ba|m\.?des|mba)',
    'phd': r'(?:ph\.?d|doctorate|doctor of philosophy)',
    'diploma': r'(?:diploma|certificate|certification)'
}

DEGREES = [
    'computer science', 'software engineering', 'information technology',
    'data science', 'artificial intelligence', 'machine learning',
    'electrical engineering', 'mechanical engineering', 'civil engineering',
    'business administration', 'finance', 'marketing', 'economics',
    'mathematics', 'statistics', 'physics', 'chemistry',
    'information systems', 'cybersecurity', 'networking'
]


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    doc = docx.Document(file_path)
    text = "\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])
    return text


def extract_text(file_path: str) -> str:
    """Extract text from resume file (PDF or DOCX)"""
    if file_path.lower().endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    elif file_path.lower().endswith('.docx'):
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format. Please upload PDF or DOCX files.")


def extract_skills(text: str) -> List[str]:
    """Extract skills from resume text"""
    text_lower = text.lower()
    found_skills = []
    
    for skill in SKILLS_DATABASE:
        # Use word boundaries for more accurate matching
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
    
    # Also extract skills using NLP (proper nouns and technical terms)
    doc = nlp(text)
    for token in doc:
        if token.pos_ in ('NOUN', 'PROPN') and token.is_title:
            potential_skill = token.text.lower()
            if len(potential_skill) > 2 and potential_skill not in found_skills:
                # Check if it's a known skill variant
                for skill in SKILLS_DATABASE:
                    if skill in potential_skill or potential_skill in skill:
                        if skill not in found_skills:
                            found_skills.append(skill)
    
    return list(set(found_skills))


def extract_experience(text: str) -> List[Dict]:
    """Extract work experience from resume"""
    experiences = []
    doc = nlp(text)
    
    # Look for date patterns
    date_pattern = r'(\d{1,2}/\d{1,2}/\d{2,4}|\w+ \d{4}|\d{4}-\d{4}|present|current)'
    
    # Split by common section headers
    sections = re.split(r'\n(?=.*(?:experience|work|employment|professional))', text, flags=re.IGNORECASE)
    
    if len(sections) > 1:
        experience_section = sections[1] if len(sections) > 1 else sections[0]
    else:
        experience_section = text
    
    # Find company names and positions using NLP
    sentences = experience_section.split('\n')
    current_exp = {}
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        # Check for dates
        dates = re.findall(date_pattern, sentence, re.IGNORECASE)
        
        # Check for common job title indicators
        if any(indicator in sentence.lower() for indicator in 
               ['engineer', 'developer', 'manager', 'analyst', 'director', 'lead', 
                'senior', 'junior', 'intern', 'consultant', 'architect', 'designer']):
            if current_exp and 'position' in current_exp:
                experiences.append(current_exp)
            current_exp = {'position': sentence, 'dates': dates[0] if dates else '', 'details': []}
        elif current_exp:
            current_exp['details'].append(sentence)
    
    if current_exp and 'position' in current_exp:
        experiences.append(current_exp)
    
    # If no structured experience found, try to extract years of experience
    years_match = re.search(r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)', text, re.IGNORECASE)
    if years_match and not experiences:
        experiences.append({
            'position': 'Experience mentioned',
            'dates': f"{years_match.group(1)} years",
            'details': []
        })
    
    return experiences if experiences else [{'position': 'Not specified', 'dates': '', 'details': []}]


def extract_education(text: str) -> List[Dict]:
    """Extract education information from resume"""
    education_list = []
    text_lower = text.lower()
    
    # Look for education section
    edu_section_match = re.search(
        r'(?:education|educational|qualification|academic).*?(?=\n\s*\n|\Z)',
        text, re.IGNORECASE | re.DOTALL
    )
    
    edu_section = edu_section_match.group(0) if edu_section_match else text
    
    for degree_type, pattern in EDUCATION_PATTERNS.items():
        if re.search(pattern, text_lower):
            # Try to find the field of study
            field = ""
            for field_name in DEGREES:
                if field_name in text_lower:
                    field = field_name.title()
                    break
            
            # Try to find university/school
            doc = nlp(text)
            university = ""
            for ent in doc.ents:
                if ent.label_ == 'ORG' and len(ent.text.split()) > 1:
                    # Check if near education keywords
                    if any(kw in text[max(0, ent.start_char-100):ent.end_char+100].lower() 
                           for kw in ['university', 'college', 'institute', 'school']):
                        university = ent.text
                        break
            
            education_list.append({
                'degree': degree_type.title(),
                'field': field if field else 'Not specified',
                'institution': university if university else 'Not specified'
            })
    
    if not education_list:
        # Try generic extraction
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == 'ORG' and any(kw in ent.text.lower() 
                                           for kw in ['university', 'college', 'institute']):
                education_list.append({
                    'degree': 'Not specified',
                    'field': 'Not specified',
                    'institution': ent.text
                })
    
    return education_list if education_list else [{'degree': 'Not specified', 'field': 'Not specified', 'institution': 'Not specified'}]


def extract_certifications(text: str) -> List[str]:
    """Extract certifications from resume"""
    certifications = []
    
    # Common certification keywords
    cert_keywords = [
        'certified', 'certification', 'certificate', 'credential',
        'aws certified', 'azure certified', 'google certified',
        'pmp', 'csm', 'csa', 'cissp', 'comptia',
        'oracle certified', 'microsoft certified', 'cisco certified'
    ]
    
    text_lower = text.lower()
    lines = text.split('\n')
    
    for line in lines:
        line_lower = line.lower()
        if any(keyword in line_lower for keyword in cert_keywords):
            cert = line.strip()
            if cert and len(cert) > 5:
                certifications.append(cert)
    
    return certifications if certifications else ['None mentioned']


def extract_contact_info(text: str) -> Dict:
    """Extract contact information from resume"""
    contact = {
        'email': '',
        'phone': '',
        'linkedin': '',
        'github': '',
        'website': ''
    }
    
    # Email pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, text)
    if email_match:
        contact['email'] = email_match.group()
    
    # Phone pattern
    phone_pattern = r'(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'
    phone_match = re.search(phone_pattern, text)
    if phone_match:
        contact['phone'] = phone_match.group()
    
    # LinkedIn
    linkedin_pattern = r'(?:linkedin\.com/in/|linkedin\.com/|linkedin\.com/profile\?)[A-Za-z0-9_-]+'
    linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
    if linkedin_match:
        contact['linkedin'] = linkedin_match.group()
    
    # GitHub
    github_pattern = r'(?:github\.com/|github\.com/)[A-Za-z0-9_-]+'
    github_match = re.search(github_pattern, text, re.IGNORECASE)
    if github_match:
        contact['github'] = github_match.group()
    
    # Website
    website_pattern = r'(?:https?://)?(?:www\.)?[a-zA-Z0-9.-]+\.(?:com|org|net|io|dev)(?:/[^\s]*)?'
    website_matches = re.findall(website_pattern, text, re.IGNORECASE)
    for url in website_matches:
        if 'linkedin' not in url.lower() and 'github' not in url.lower():
            contact['website'] = url
            break
    
    return contact


def extract_name(text: str) -> str:
    """Extract candidate name from resume"""
    doc = nlp(text)
    
    # Look for PERSON entities
    for ent in doc.ents:
        if ent.label_ == 'PERSON':
            return ent.text
    
    # If no PERSON entity found, try first line
    lines = text.strip().split('\n')
    if lines:
        first_line = lines[0].strip()
        if len(first_line) < 50 and first_line.replace(' ', '').isalpha():
            return first_line
    
    return "Not specified"


def parse_resume(file_path: str) -> Dict:
    """
    Main function to parse a resume and extract all information
    
    Args:
        file_path: Path to the resume file (PDF or DOCX)
    
    Returns:
        Dictionary containing all extracted information
    """
    try:
        # Extract text
        text = extract_text(file_path)
        
        # Extract all components
        resume_data = {
            'name': extract_name(text),
            'contact': extract_contact_info(text),
            'skills': extract_skills(text),
            'experience': extract_experience(text),
            'education': extract_education(text),
            'certifications': extract_certifications(text),
            'raw_text': text,
            'parsed_at': datetime.now().isoformat()
        }
        
        return resume_data
    
    except Exception as e:
        return {
            'error': str(e),
            'name': 'Error parsing resume',
            'contact': {},
            'skills': [],
            'experience': [],
            'education': [],
            'certifications': [],
            'raw_text': '',
            'parsed_at': datetime.now().isoformat()
        }


if __name__ == "__main__":
    # Test the parser
    print("Resume Parser Module")
    print("Please use this module with the main application.")
