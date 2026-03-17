# AI-Powered Smart Resume Analyzer

An intelligent system that automatically analyzes resumes, compares them against job descriptions, and provides scoring and feedback to help candidates improve their applications.

## Features

- **Resume Parsing**: Extract skills, education, experience, and certifications from PDF/DOCX files
- **Job Description Matching**: Compare resumes with job requirements using NLP
- **Scoring & Feedback**: Generate match scores and highlight missing skills
- **Dashboard**: Interactive web interface with visualizations
- **Enhanced CV Generation**: Get suggestions to improve your resume
- **Storage**: Store resumes with scores for future reference

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

2. Run the application:
```bash
streamlit run app.py
```

## Usage

1. Upload a resume (PDF or DOCX format)
2. Enter or paste a job description
3. Click "Analyze Resume"
4. View the match score, feedback, and skill gaps
5. Generate an enhanced CV with recommendations

## Project Structure

```
AI-Powered Smart Resume Analyzer/
├── app.py                  # Main Streamlit application
├── parser/
│   ├── __init__.py
│   ├── resume_parser.py    # Resume parsing logic
│   └── job_parser.py       # Job description parsing
├── analyzer/
│   ├── __init__.py
│   ├── matcher.py          # NLP matching and scoring
│   └── feedback.py         # Feedback generation
├── database/
│   ├── __init__.py
│   └── db_manager.py       # Database operations
├── utils/
│   ├── __init__.py
│   └── cv_enhancer.py      # Enhanced CV generation
├── database.db             # SQLite database (auto-created)
├── requirements.txt
└── README.md
```

## Technology Stack

- **Backend**: Python
- **NLP**: spaCy, scikit-learn
- **Web Interface**: Streamlit
- **Database**: SQLite
- **Parsing**: pdfplumber, python-docx
