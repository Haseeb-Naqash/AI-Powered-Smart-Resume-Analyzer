"""
Dashboard Module - Database Preview and Analytics
Displays all stored data from database with detailed views
"""

import streamlit as st
import json
from datetime import datetime
from database.db_manager import get_db_manager


def render_dashboard():
    """Render the main dashboard with statistics and data preview"""
    st.markdown("""
        <style>
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin: 10px 0;
        }
        .stat-number {
            font-size: 2.5rem;
            font-weight: bold;
        }
        .stat-label {
            font-size: 0.9rem;
            opacity: 0.9;
        }
        .data-card {
            background-color: #f8f9fa;
            border-left: 4px solid #1E88E5;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
        }
        .score-badge {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9rem;
        }
        .score-excellent { background-color: #4CAF50; color: white; }
        .score-good { background-color: #2196F3; color: white; }
        .score-moderate { background-color: #FF9800; color: white; }
        .score-low { background-color: #f44336; color: white; }
        </style>
    """, unsafe_allow_html=True)
    
    st.header("📊 Dashboard - Database Overview")
    
    db = get_db_manager()
    
    # Get statistics
    stats = db.get_statistics()
    
    # Top statistics cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_resumes']}</div>
            <div class="stat-label">Total Resumes</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_analyses']}</div>
            <div class="stat-label">Total Analyses</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['average_score']:.1f}%</div>
            <div class="stat-label">Average Score</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_enhanced_cvs']}</div>
            <div class="stat-label">Enhanced CVs</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Tabs for different data views
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📄 All Resumes",
        "💼 Job Descriptions",
        "📈 Analysis History",
        "📝 Enhanced CVs",
        "⭐ Interview Candidates"
    ])
    
    with tab1:
        render_resumes_tab(db)
    
    with tab2:
        render_jobs_tab(db)
    
    with tab3:
        render_analysis_tab(db)
    
    with tab4:
        render_enhanced_cvs_tab(db)
    
    with tab5:
        render_interview_candidates_tab(db)
    
    db.close()


def get_score_badge_class(score):
    """Get CSS class based on score"""
    if score >= 80:
        return "score-excellent"
    elif score >= 60:
        return "score-good"
    elif score >= 40:
        return "score-moderate"
    else:
        return "score-low"


def render_resumes_tab(db):
    """Render resumes tab content"""
    st.subheader("📄 Stored Resumes")

    resumes = db.get_all_resumes()

    if not resumes:
        st.info("No resumes stored in database yet.")
        return

    st.write(f"Total: {len(resumes)} resumes")

    for resume in resumes:
        resume_id = resume.get('id')
        with st.expander(f"📄 {resume.get('candidate_name', 'Unknown')} - {resume.get('file_name', 'N/A')}"):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### Contact Information")
                contact = resume.get('contact_email', 'N/A')
                st.write(f"**Email:** {contact}")
                st.write(f"**Phone:** {resume.get('contact_phone', 'N/A')}")

            with col2:
                st.markdown("### Metadata")
                st.write(f"**File:** {resume.get('file_name', 'N/A')}")
                st.write(f"**Uploaded:** {resume.get('created_at', 'N/A')}")

            st.markdown("### Skills")
            skills = json.loads(resume.get('skills', '[]'))
            if skills:
                skills_html = " ".join([f'<span class="skill-tag">{s}</span>' for s in skills[:15]])
                st.markdown(skills_html, unsafe_allow_html=True)
                if len(skills) > 15:
                    st.write(f"... and {len(skills) - 15} more")
            else:
                st.write("No skills extracted")

            st.markdown("### Education")
            education = json.loads(resume.get('education', '[]'))
            for edu in education:
                st.write(f"- {edu.get('degree', 'N/A')} in {edu.get('field', 'N/A')}")
                st.write(f"  Institution: {edu.get('institution', 'N/A')}")

            st.markdown("### Certifications")
            certs = json.loads(resume.get('certifications', '[]'))
            if certs and certs != ['None mentioned']:
                for cert in certs:
                    st.write(f"- {cert}")
            else:
                st.write("No certifications mentioned")

            # Show analysis history for this resume
            st.markdown("### Analysis History")
            analyses = db.get_analysis_history(resume.get('id'))
            if analyses:
                for analysis in analyses[:3]:
                    score = analysis.get('overall_score', 0)
                    badge_class = get_score_badge_class(score)
                    analysis_id = analysis.get('id')
                    
                    col_a, col_b = st.columns([3, 1])
                    with col_a:
                        st.markdown(f"""
                        <div class="data-card">
                            <strong>Job:</strong> {analysis.get('job_title', 'N/A')}<br>
                            <strong>Score:</strong> <span class="score-badge {badge_class}">{score:.1f}%</span><br>
                            <strong>Date:</strong> {analysis.get('created_at', 'N/A')}
                        </div>
                        """, unsafe_allow_html=True)
                    with col_b:
                        # Interview selection button
                        interview_status = analysis.get('interview_status')
                        if interview_status:
                            st.success(f"✓ Interview: {interview_status.title()}")
                        else:
                            if st.button("⭐ Select for Interview", key=f"interview_{analysis_id}"):
                                db.mark_for_interview(resume_id, analysis.get('job_id'), "pending")
                                st.rerun()
                        
                        # Delete button
                        if st.button("🗑️ Delete", key=f"delete_analysis_{analysis_id}", type="secondary"):
                            db.delete_analysis(analysis_id)
                            st.rerun()
            else:
                st.write("No analyses performed")
            
            # Delete resume option
            st.markdown("---")
            col_del1, col_del2 = st.columns([4, 1])
            with col_del2:
                if st.button("🗑️ Delete Entire Resume", key=f"delete_resume_{resume_id}", type="secondary"):
                    db.delete_resume(resume_id)
                    st.rerun()


def render_jobs_tab(db):
    """Render job descriptions tab content"""
    st.subheader("💼 Stored Job Descriptions")
    
    # Get all jobs through analysis results
    analyses = db.get_analysis_history()
    
    jobs_dict = {}
    for analysis in analyses:
        job_id = analysis.get('job_id')
        if job_id and job_id not in jobs_dict:
            jobs_dict[job_id] = analysis
    
    if not jobs_dict:
        st.info("No job descriptions stored in database yet.")
        return
    
    st.write(f"Total: {len(jobs_dict)} job descriptions")
    
    for job_id, analysis in jobs_dict.items():
        job_title = analysis.get('job_title', 'Unknown Position')
        
        with st.expander(f"💼 {job_title[:80]}..."):
            st.markdown("### Job Details")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Title:** {job_title}")
                st.write(f"**Analyses Performed:** {sum(1 for a in analyses if a.get('job_id') == job_id)}")
            
            with col2:
                st.write(f"**Created:** {analysis.get('created_at', 'N/A')}")
            
            # Show analyses for this job
            st.markdown("### Resume Analyses")
            job_analyses = [a for a in analyses if a.get('job_id') == job_id]
            
            if job_analyses:
                # Create a table of analyses
                data = []
                for a in job_analyses:
                    score = a.get('overall_score', 0)
                    data.append({
                        "Candidate": a.get('candidate_name', 'N/A'),
                        "Score": f"{score:.1f}%",
                        "Category": a.get('category', 'N/A'),
                        "Date": a.get('created_at', 'N/A')[:10] if a.get('created_at') else 'N/A'
                    })
                
                st.table(data)


def render_analysis_tab(db):
    """Render analysis history tab content"""
    st.subheader("📈 Analysis History")
    
    analyses = db.get_analysis_history()
    
    if not analyses:
        st.info("No analyses performed yet.")
        return
    
    st.write(f"Total: {len(analyses)} analyses")
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        min_score = st.slider("Minimum Score", 0, 100, 0)
    
    # Filter analyses
    filtered = [a for a in analyses if a.get('overall_score', 0) >= min_score]
    st.write(f"Showing: {len(filtered)} analyses")
    
    for analysis in filtered:
        score = analysis.get('overall_score', 0)
        badge_class = get_score_badge_class(score)
        
        with st.expander(f"📊 {analysis.get('candidate_name', 'Unknown')} → {analysis.get('job_title', 'Unknown')} [{score:.1f}%]"):
            # Score display
            st.markdown(f"""
            <div class="stat-card" style="max-width: 300px;">
                <div class="stat-number">{score:.1f}%</div>
                <div class="stat-label">{analysis.get('category', 'N/A')}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Detailed breakdown
            st.markdown("### Score Breakdown")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Skills Score", f"{analysis.get('skills_score', 0):.1f}%")
                st.metric("Experience Score", f"{analysis.get('experience_score', 0):.1f}%")
            
            with col2:
                st.metric("Education Score", f"{analysis.get('education_score', 0):.1f}%")
                st.metric("Similarity Score", f"{analysis.get('similarity_score', 0):.1f}%")
            
            # Skills
            st.markdown("### Skills Analysis")
            matched = json.loads(analysis.get('matched_skills', '[]'))
            missing = json.loads(analysis.get('missing_skills', '[]'))
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Matched Skills ({len(matched)})**")
                for skill in matched[:10]:
                    st.write(f"✓ {skill}")
                if len(matched) > 10:
                    st.write(f"... and {len(matched) - 10} more")
            
            with col2:
                st.markdown(f"**Missing Skills ({len(missing)})**")
                for skill in missing[:10]:
                    st.write(f"✗ {skill}")
                if len(missing) > 10:
                    st.write(f"... and {len(missing) - 10} more")
            
            # Feedback summary
            st.markdown("### Feedback Summary")
            feedback = json.loads(analysis.get('feedback', '{}'))
            st.success(feedback.get('summary', 'No summary available'))
            
            if feedback.get('strengths'):
                st.markdown("**Strengths:**")
                for strength in feedback.get('strengths', [])[:3]:
                    st.write(f"- {strength}")
            
            if feedback.get('recommendations'):
                st.markdown("**Top Recommendations:**")
                for rec in feedback.get('recommendations', [])[:3]:
                    priority = rec.get('priority', 'medium')
                    st.write(f"- [{priority.upper()}] {rec.get('action', 'N/A')}")
            
            # Metadata
            st.markdown("### Metadata")
            st.write(f"**Analysis Date:** {analysis.get('created_at', 'N/A')}")
            st.write(f"**Resume ID:** {analysis.get('resume_id', 'N/A')}")
            st.write(f"**Job ID:** {analysis.get('job_id', 'N/A')}")


def render_enhanced_cvs_tab(db):
    """Render enhanced CVs tab content"""
    st.subheader("📝 Enhanced CVs")
    
    enhanced_cvs = db.get_enhanced_cvs()
    
    if not enhanced_cvs:
        st.info("No enhanced CVs generated yet.")
        return
    
    st.write(f"Total: {len(enhanced_cvs)} enhanced CVs")
    
    for cv in enhanced_cvs:
        with st.expander(f"📝 {cv.get('candidate_name', 'Unknown')} - Enhanced for {cv.get('file_name', 'N/A')}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Candidate:** {cv.get('candidate_name', 'N/A')}")
                st.write(f"**Created:** {cv.get('created_at', 'N/A')}")
            
            with col2:
                st.write(f"**Resume ID:** {cv.get('resume_id', 'N/A')}")
                st.write(f"**Job ID:** {cv.get('job_id', 'N/A')}")
            
            # Improvements made
            st.markdown("### Improvements Made")
            improvements = json.loads(cv.get('improvements_made', '[]'))
            for imp in improvements:
                st.write(f"✓ {imp}")
            
            # Enhanced CV content
            st.markdown("### Enhanced CV Content")
            st.text_area(
                "CV Content",
                value=cv.get('enhanced_content', '')[:2000],
                height=300,
                label_visibility="collapsed",
                key=f"cv_content_{cv.get('id', 'unknown')}"
            )

            # Download button
            st.download_button(
                label="📥 Download Full Enhanced CV",
                data=cv.get('enhanced_content', ''),
                file_name=f"enhanced_cv_{cv.get('id')}.txt",
                mime="text/plain",
                key=f"download_cv_{cv.get('id', 'unknown')}"
            )


def render_interview_candidates_tab(db):
    """Render interview candidates tab content"""
    st.subheader("⭐ Interview Candidates")
    st.markdown("Candidates selected for interview process, ranked by match score.")
    
    candidates = db.get_interview_candidates()
    
    if not candidates:
        st.info("No candidates selected for interview yet. Go to Analysis History or Resumes tab to select candidates.")
        return
    
    st.write(f"Total Interview Candidates: {len(candidates)}")
    
    # Sort by score (already sorted in query)
    # Display as a ranked table
    for i, candidate in enumerate(candidates, 1):
        score = candidate.get('overall_score', 0)
        badge_class = get_score_badge_class(score)
        
        with st.expander(f"#{i} - {candidate.get('candidate_name', 'Unknown')} - {candidate.get('job_title', 'Unknown')} [{score:.1f}%]"):
            # Header with rank and score
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                st.markdown(f"""
                <div class="stat-card" style="max-width: 150px;">
                    <div class="stat-number">#{i}</div>
                    <div class="stat-label">Rank</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("### Candidate Details")
                st.write(f"**Name:** {candidate.get('candidate_name', 'N/A')}")
                st.write(f"**Email:** {candidate.get('contact_email', 'N/A')}")
                st.write(f"**Phone:** {candidate.get('contact_phone', 'N/A')}")
                st.write(f"**File:** {candidate.get('file_name', 'N/A')}")
            
            with col3:
                st.markdown("### Job Details")
                st.write(f"**Position:** {candidate.get('job_title', 'N/A')[:50]}...")
                status = candidate.get('interview_status', 'pending')
                st.write(f"**Status:** {status.title()}")
                st.write(f"**Marked:** {candidate.get('interview_marked_at', 'N/A')}")
            
            st.markdown("---")
            
            # Score breakdown
            st.markdown("### Match Score Breakdown")
            col_s1, col_s2, col_s3, col_s4 = st.columns(4)
            with col_s1:
                st.metric("Skills", f"{candidate.get('skills_score', 0):.1f}%")
            with col_s2:
                st.metric("Experience", f"{candidate.get('experience_score', 0):.1f}%")
            with col_s3:
                st.metric("Education", f"{candidate.get('education_score', 0):.1f}%")
            with col_s4:
                st.metric("Similarity", f"{candidate.get('similarity_score', 0):.1f}%")
            
            # Skills
            st.markdown("### Skills Analysis")
            matched = json.loads(candidate.get('matched_skills', '[]'))
            missing = json.loads(candidate.get('missing_skills', '[]'))
            
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                st.markdown(f"**Matched Skills ({len(matched)})**")
                for skill in matched[:10]:
                    st.write(f"✓ {skill}")
                if len(matched) > 10:
                    st.write(f"... and {len(matched) - 10} more")
            
            with col_m2:
                st.markdown(f"**Missing Skills ({len(missing)})**")
                for skill in missing[:10]:
                    st.write(f"✗ {skill}")
                if len(missing) > 10:
                    st.write(f"... and {len(missing) - 10} more")
            
            st.markdown("---")
            
            # Interview status update
            st.markdown("### Update Interview Status")
            current_status = candidate.get('interview_status', 'pending')
            analysis_id = candidate.get('id')
            
            col_status1, col_status2 = st.columns([2, 1])
            with col_status1:
                new_status = st.selectbox(
                    "Interview Status",
                    options=["pending", "scheduled", "completed", "offered", "rejected"],
                    index=["pending", "scheduled", "completed", "offered", "rejected"].index(current_status) if current_status in ["pending", "scheduled", "completed", "offered", "rejected"] else 0,
                    key=f"status_select_{analysis_id}"
                )
            
            with col_status2:
                if st.button("Update Status", key=f"update_status_{analysis_id}"):
                    notes = st.session_state.get(f"notes_{analysis_id}", "")
                    db.update_interview_status(analysis_id, new_status, notes)
                    st.success(f"Status updated to: {new_status}")
                    st.rerun()
            
            # Notes
            current_notes = candidate.get('interview_notes', '')
            st.text_area(
                "Interview Notes",
                value=current_notes,
                height=100,
                key=f"notes_{analysis_id}",
                placeholder="Add interview notes here..."
            )
            
            # Actions
            st.markdown("---")
            st.markdown("### Actions")
            col_a1, col_a2, col_a3 = st.columns(3)
            
            with col_a1:
                # View feedback
                feedback = json.loads(candidate.get('feedback', '{}'))
                if feedback:
                    with st.expander("📄 View Feedback Summary"):
                        st.write(feedback.get('summary', 'No summary'))
            
            with col_a2:
                # Download CV
                enhanced_cvs = db.get_enhanced_cvs(candidate.get('resume_id'))
                if enhanced_cvs:
                    latest_cv = enhanced_cvs[0]
                    st.download_button(
                        label="📥 Download Enhanced CV",
                        data=latest_cv.get('enhanced_content', ''),
                        file_name=f"enhanced_cv_{candidate.get('candidate_name', 'candidate')}.txt",
                        mime="text/plain",
                        key=f"download_interview_cv_{analysis_id}"
                    )
            
            with col_a3:
                # Remove from interview
                if st.button("❌ Remove from Interview", key=f"remove_interview_{analysis_id}", type="secondary"):
                    db.update_interview_status(analysis_id, None, "")
                    st.rerun()


def main():
    """Main function"""
    render_dashboard()


if __name__ == "__main__":
    main()
