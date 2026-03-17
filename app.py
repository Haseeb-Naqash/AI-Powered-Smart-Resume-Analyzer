"""
AI-Powered Smart Resume Analyzer
Main Streamlit Application
"""

import streamlit as st
import os
import tempfile
import json
from datetime import datetime

# Import project modules
from parser.resume_parser import parse_resume
from parser.job_parser import parse_job_description
from analyzer.matcher import match_resume_to_job
from analyzer.feedback import generate_feedback
from utils.cv_enhancer import generate_enhanced_cv
from database.db_manager import get_db_manager
from dashboard import render_dashboard


# Page configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .score-number {
        font-size: 3rem;
        font-weight: bold;
    }
    .score-category {
        font-size: 1.2rem;
        margin-top: 10px;
    }
    .section-title {
        font-size: 1.3rem;
        font-weight: bold;
        color: #1E88E5;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    .skill-tag {
        display: inline-block;
        background-color: #E3F2FD;
        color: #1976D2;
        padding: 5px 12px;
        border-radius: 15px;
        margin: 3px;
        font-size: 0.9rem;
    }
    .missing-skill {
        background-color: #FFEBEE;
        color: #C62828;
    }
    .success-box {
        background-color: #E8F5E9;
        border-left: 4px solid #4CAF50;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    .warning-box {
        background-color: #FFF3E0;
        border-left: 4px solid #FF9800;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables"""
    if 'resume_data' not in st.session_state:
        st.session_state.resume_data = None
    if 'job_data' not in st.session_state:
        st.session_state.job_data = None
    if 'match_result' not in st.session_state:
        st.session_state.match_result = None
    if 'feedback' not in st.session_state:
        st.session_state.feedback = None
    if 'enhanced_cv' not in st.session_state:
        st.session_state.enhanced_cv = None
    if 'resume_id' not in st.session_state:
        st.session_state.resume_id = None
    if 'job_id' not in st.session_state:
        st.session_state.job_id = None


def reset_analysis():
    """Reset all analysis results"""
    st.session_state.resume_data = None
    st.session_state.job_data = None
    st.session_state.match_result = None
    st.session_state.feedback = None
    st.session_state.enhanced_cv = None
    st.session_state.resume_id = None
    st.session_state.job_id = None


def save_uploaded_file(uploaded_file):
    """Save uploaded file to temporary location"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        return tmp_file.name


def render_score_gauge(score):
    """Render a visual score gauge"""
    if score >= 80:
        color = "🟢"
    elif score >= 60:
        color = "🟡"
    elif score >= 40:
        color = "🟠"
    else:
        color = "🔴"
    
    return f"{color} {score:.1f}%"


def main():
    """Main application function"""
    initialize_session()
    db = get_db_manager()
    
    # Header
    st.markdown('<p class="main-header">📄 AI-Powered Smart Resume Analyzer</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("📊 Database Statistics")
        stats = db.get_statistics()
        st.metric("Total Resumes", stats['total_resumes'])
        st.metric("Total Analyses", stats['total_analyses'])
        st.metric("Average Score", f"{stats['average_score']:.1f}%")
        st.metric("Enhanced CVs", stats['total_enhanced_cvs'])
        
        st.markdown("---")
        
        if st.button("🔄 Reset Analysis", use_container_width=True):
            reset_analysis()
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📚 Quick Tips")
        st.info("""
        - Upload your resume in PDF or DOCX format
        - Paste the complete job description
        - Review the detailed feedback and suggestions
        - Generate an enhanced CV tailored to the job
        """)
    
    # Main content area - Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📤 Upload & Analyze",
        "📊 Analysis Results",
        "💡 Feedback & Recommendations",
        "📝 Enhanced CV",
        "📈 Dashboard"
    ])
    
    # Tab 1: Upload & Analyze
    with tab1:
        st.header("Upload Resume & Job Description")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📄 Upload Your Resume")
            uploaded_file = st.file_uploader(
                "Choose a resume file (PDF or DOCX)",
                type=['pdf', 'docx'],
                help="Upload your resume in PDF or DOCX format"
            )
            
            if uploaded_file:
                st.success(f"✅ Uploaded: {uploaded_file.name}")
                
                if st.button("Parse Resume", type="primary", use_container_width=True):
                    with st.spinner("🔍 Parsing resume..."):
                        try:
                            # Save and parse resume
                            temp_path = save_uploaded_file(uploaded_file)
                            st.session_state.resume_data = parse_resume(temp_path)
                            st.session_state.resume_id = db.save_resume(
                                uploaded_file.name,
                                uploaded_file.getvalue().decode('utf-8', errors='ignore'),
                                st.session_state.resume_data
                            )
                            os.unlink(temp_path)
                            st.success("✅ Resume parsed successfully!")
                            
                            # Show parsed info
                            with st.expander("📋 View Parsed Resume Data"):
                                st.json(st.session_state.resume_data)
                        except Exception as e:
                            st.error(f"❌ Error parsing resume: {str(e)}")
        
        with col2:
            st.subheader("💼 Enter Job Description")
            job_input_method = st.radio(
                "Input method:",
                ["Paste text", "Use sample"],
                horizontal=True
            )
            
            if job_input_method == "Paste text":
                job_text = st.text_area(
                    "Paste the job description here:",
                    height=250,
                    placeholder="Paste the complete job description including requirements, responsibilities, and qualifications...",
                    key="job_description_paste"
                )
            else:
                job_text = st.text_area(
                    "Sample Job Description:",
                    value="""We are seeking a talented Python Developer to join our team.

Requirements:
- 3+ years of experience with Python
- Strong knowledge of Django or Flask
- Experience with SQL databases (PostgreSQL, MySQL)
- Familiarity with AWS cloud services
- Understanding of Docker and CI/CD
- Experience with Git version control
- Knowledge of REST API design
- Bachelor's degree in Computer Science or related field

Responsibilities:
- Develop and maintain web applications
- Write clean, maintainable code
- Collaborate with cross-functional teams
- Participate in code reviews
- Troubleshoot and debug applications""",
                    height=250,
                    key="job_description_sample"
                )
            
            if job_text and st.button("Parse Job Description", type="primary", use_container_width=True):
                with st.spinner("🔍 Parsing job description..."):
                    try:
                        st.session_state.job_data = parse_job_description(job_text)
                        st.session_state.job_id = db.save_job_description(st.session_state.job_data)
                        st.success("✅ Job description parsed successfully!")
                        
                        with st.expander("📋 View Parsed Job Data"):
                            st.json(st.session_state.job_data)
                    except Exception as e:
                        st.error(f"❌ Error parsing job description: {str(e)}")
        
        st.markdown("---")
        
        # Analyze button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(
                "🚀 Analyze Resume Against Job Description",
                type="primary",
                use_container_width=True,
                disabled=(st.session_state.resume_data is None or st.session_state.job_data is None)
            ):
                with st.spinner("🤖 AI is analyzing your resume..."):
                    try:
                        # Perform matching
                        st.session_state.match_result = match_resume_to_job(
                            st.session_state.resume_data,
                            st.session_state.job_data
                        )
                        
                        # Generate feedback
                        st.session_state.feedback = generate_feedback(
                            st.session_state.match_result,
                            st.session_state.resume_data,
                            st.session_state.job_data
                        )
                        
                        # Generate enhanced CV
                        st.session_state.enhanced_cv = generate_enhanced_cv(
                            st.session_state.resume_data,
                            st.session_state.job_data,
                            st.session_state.match_result,
                            st.session_state.feedback
                        )
                        
                        # Save to database
                        if st.session_state.resume_id and st.session_state.job_id:
                            db.save_analysis_result(
                                st.session_state.resume_id,
                                st.session_state.job_id,
                                st.session_state.match_result,
                                st.session_state.feedback
                            )
                            
                            db.save_enhanced_cv(
                                st.session_state.resume_id,
                                st.session_state.job_id,
                                st.session_state.enhanced_cv['formatted_cv'],
                                st.session_state.enhanced_cv['improvements_made']
                            )
                        
                        st.success("✅ Analysis complete! Check the Results and Feedback tabs.")
                        
                    except Exception as e:
                        st.error(f"❌ Error during analysis: {str(e)}")
        
        # Show quick preview if both are parsed
        if st.session_state.resume_data and st.session_state.job_data:
            st.markdown("### 📋 Quick Preview")
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"""
                **Resume:** {st.session_state.resume_data.get('name', 'Unknown')}
                
                **Skills Found:** {len(st.session_state.resume_data.get('skills', []))}
                
                **Experience Entries:** {len(st.session_state.resume_data.get('experience', []))}
                """)
            
            with col2:
                st.info(f"""
                **Job Title:** {st.session_state.job_data.get('title', 'Unknown')}
                
                **Required Skills:** {len(st.session_state.job_data.get('required_skills', []))}
                
                **Experience Required:** {st.session_state.job_data.get('experience', {}).get('min_years', 0)}+ years
                """)
    
    # Tab 2: Analysis Results
    with tab2:
        st.header("📊 Analysis Results")
        
        if st.session_state.match_result:
            # Overall score
            score = st.session_state.match_result.get('overall_score', 0)
            category = st.session_state.match_result.get('category', 'Unknown')
            
            # Score display
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="score-card">
                    <div class="score-number">{render_score_gauge(score)}</div>
                    <div class="score-category">{category}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                breakdown = st.session_state.match_result.get('breakdown', {})
                st.metric("Skills Match", f"{breakdown.get('skills_score', 0):.1f}%")
            
            with col3:
                st.metric("Experience Match", f"{breakdown.get('experience_score', 0):.1f}%")
            
            with col4:
                st.metric("Education Match", f"{breakdown.get('education_score', 0):.1f}%")
            
            st.markdown("---")
            
            # Matched vs Missing Skills
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("✅ Matched Skills")
                matched = st.session_state.match_result.get('matched_skills', [])
                if matched:
                    skills_html = "".join([
                        f'<span class="skill-tag">{skill}</span>' 
                        for skill in matched[:15]
                    ])
                    st.markdown(skills_html, unsafe_allow_html=True)
                    if len(matched) > 15:
                        st.write(f"... and {len(matched) - 15} more")
                else:
                    st.write("No matched skills found")
            
            with col2:
                st.subheader("⚠️ Missing Skills")
                missing = st.session_state.match_result.get('missing_skills', [])
                if missing:
                    skills_html = "".join([
                        f'<span class="skill-tag missing-skill">{skill}</span>' 
                        for skill in missing[:15]
                    ])
                    st.markdown(skills_html, unsafe_allow_html=True)
                    if len(missing) > 15:
                        st.write(f"... and {len(missing) - 15} more")
                else:
                    st.success("🎉 No missing skills detected!")
            
            st.markdown("---")
            
            # Detailed breakdown
            st.subheader("📈 Detailed Score Breakdown")
            
            breakdown = st.session_state.match_result.get('breakdown', {})
            weights = st.session_state.match_result.get('weights', {})
            
            # Progress bars for each category
            for category, score_val in breakdown.items():
                weight = weights.get(category, 0) * 100
                st.write(f"**{category.replace('_', ' ').title()}**: {score_val:.1f}% (weight: {weight:.0f}%)")
                st.progress(score_val / 100)
            
        else:
            st.info("👆 Please upload a resume and job description, then click 'Analyze Resume' in the first tab.")
    
    # Tab 3: Feedback & Recommendations
    with tab3:
        st.header("💡 Feedback & Recommendations")
        
        if st.session_state.feedback:
            feedback = st.session_state.feedback
            
            # Summary
            st.subheader("📝 Summary")
            st.success(feedback.get('summary', 'No summary available'))
            
            st.markdown("---")
            
            # Strengths
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("✅ Strengths")
                strengths = feedback.get('strengths', [])
                if strengths:
                    for strength in strengths:
                        st.markdown(f'<div class="success-box">✓ {strength}</div>', unsafe_allow_html=True)
                else:
                    st.write("No specific strengths identified")
            
            with col2:
                st.subheader("🔧 Areas for Improvement")
                improvements = feedback.get('areas_for_improvement', [])
                if improvements:
                    for improvement in improvements:
                        st.markdown(f'<div class="warning-box">⚠ {improvement}</div>', unsafe_allow_html=True)
                else:
                    st.write("No specific improvements needed")
            
            st.markdown("---")
            
            # Detailed Recommendations
            st.subheader("🎯 Actionable Recommendations")
            recommendations = feedback.get('recommendations', [])
            
            if recommendations:
                for i, rec in enumerate(recommendations, 1):
                    priority = rec.get('priority', 'medium')
                    priority_emoji = "🔴" if priority == 'high' else "🟡" if priority == 'medium' else "🟢"
                    
                    with st.expander(f"{priority_emoji} {i}. {rec.get('skill', rec.get('area', 'Recommendation')).title()}"):
                        st.write(f"**Action:** {rec.get('action', 'N/A')}")
                        st.write(f"**Priority:** {priority.title()}")
            else:
                st.write("No specific recommendations at this time")
            
            st.markdown("---")
            
            # Learning Path
            st.subheader("📚 Suggested Learning Path")
            
            missing_skills = feedback.get('missing_skills', [])
            if missing_skills:
                for skill in missing_skills[:5]:
                    st.write(f"**{skill.title()}**")
                    st.write(f"- Find courses on Coursera, Udemy, or edX")
                    st.write(f"- Build projects using this skill")
                    st.write(f"- Add to your resume once proficient")
                    st.markdown("---")
            else:
                st.success("🎉 Your skills align well with the job requirements!")
            
        else:
            st.info("👆 Please complete the analysis first to see feedback and recommendations.")
    
    # Tab 4: Enhanced CV
    with tab4:
        st.header("📝 Enhanced CV Generator")
        
        if st.session_state.enhanced_cv:
            enhanced_cv = st.session_state.enhanced_cv
            
            # Summary Statement
            st.subheader("✨ Tailored Professional Summary")
            st.info(enhanced_cv.get('summary_statement', 'No summary generated'))
            
            st.markdown("---")
            
            # Improvements Made
            st.subheader("🔧 Improvements Made")
            improvements = enhanced_cv.get('improvements_made', [])
            for imp in improvements:
                st.write(f"✓ {imp}")
            
            st.markdown("---")
            
            # Skills Enhancement
            st.subheader("💪 Enhanced Skills Section")
            enhanced_skills = enhanced_cv.get('enhanced_skills', {})
            
            if enhanced_skills.get('suggested_grouping'):
                for category, skills in enhanced_skills['suggested_grouping'].items():
                    st.write(f"**{category}:**")
                    st.write(", ".join(skills))
            
            if enhanced_skills.get('skills_to_add'):
                st.warning(f"**Skills to Develop:** {', '.join(enhanced_skills['skills_to_add'][:5])}")
            
            st.markdown("---")
            
            # Action Items
            st.subheader("📋 Action Items")
            action_items = enhanced_cv.get('action_items', [])
            
            if action_items:
                for item in action_items:
                    priority = item.get('priority', 'medium')
                    priority_emoji = "🔴" if priority == 'high' else "🟡" if priority == 'medium' else "🟢"
                    st.write(f"{priority_emoji} **{item['action']}** - Timeline: {item.get('timeline', 'N/A')}")
            
            st.markdown("---")
            
            # Full Enhanced CV
            st.subheader("📄 Complete Enhanced CV")
            st.text_area(
                "Enhanced CV Content",
                value=enhanced_cv.get('formatted_cv', ''),
                height=400,
                key="enhanced_cv_content_main"
            )

            # Download button
            st.download_button(
                label="📥 Download Enhanced CV",
                data=enhanced_cv.get('formatted_cv', ''),
                file_name=f"enhanced_cv_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                key="download_enhanced_cv_main"
            )
            
        else:
            st.info("👆 Please complete the analysis first to generate an enhanced CV.")

    # Tab 5: Dashboard
    with tab5:
        render_dashboard()

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666;">
            <p>AI-Powered Smart Resume Analyzer | Built with Python, NLP & Streamlit</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
