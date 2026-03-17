"""
Database Manager Module
Handles storage and retrieval of resumes, scores, and analysis results
"""

import sqlite3
import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib


class DatabaseManager:
    """Manage SQLite database for resume storage and retrieval"""
    
    def __init__(self, db_path: str = "database.db"):
        """Initialize database connection and create tables"""
        self.db_path = db_path
        self.conn = None
        self._create_tables()
    
    def _connect(self):
        """Create database connection"""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def _close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def _create_tables(self):
        """Create necessary database tables"""
        conn = self._connect()
        cursor = conn.cursor()

        # Resumes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_hash TEXT UNIQUE NOT NULL,
                candidate_name TEXT,
                contact_email TEXT,
                contact_phone TEXT,
                skills TEXT,
                experience TEXT,
                education TEXT,
                certifications TEXT,
                raw_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Job descriptions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT,
                job_type TEXT,
                required_skills TEXT,
                experience_requirements TEXT,
                education_requirements TEXT,
                responsibilities TEXT,
                raw_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Analysis results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_id INTEGER NOT NULL,
                job_id INTEGER NOT NULL,
                overall_score REAL NOT NULL,
                category TEXT,
                skills_score REAL,
                experience_score REAL,
                education_score REAL,
                similarity_score REAL,
                matched_skills TEXT,
                missing_skills TEXT,
                feedback TEXT,
                interview_status TEXT,
                interview_notes TEXT,
                interview_marked_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resume_id) REFERENCES resumes (id),
                FOREIGN KEY (job_id) REFERENCES job_descriptions (id)
            )
        ''')

        # Enhanced CVs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enhanced_cvs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_id INTEGER NOT NULL,
                job_id INTEGER,
                enhanced_content TEXT NOT NULL,
                improvements_made TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resume_id) REFERENCES resumes (id),
                FOREIGN KEY (job_id) REFERENCES job_descriptions (id)
            )
        ''')

        # Add interview columns to existing database (migration)
        try:
            # Check if interview_status column exists
            cursor.execute("PRAGMA table_info(analysis_results)")
            columns = [col[1] for col in cursor.fetchall()]
            
            if 'interview_status' not in columns:
                cursor.execute('ALTER TABLE analysis_results ADD COLUMN interview_status TEXT')
            if 'interview_notes' not in columns:
                cursor.execute('ALTER TABLE analysis_results ADD COLUMN interview_notes TEXT')
            if 'interview_marked_at' not in columns:
                cursor.execute('ALTER TABLE analysis_results ADD COLUMN interview_marked_at TIMESTAMP')
            
            conn.commit()
        except Exception as e:
            print(f"Migration note: {e}")

        conn.commit()
    
    def _generate_file_hash(self, file_content: str) -> str:
        """Generate hash for file content to detect duplicates"""
        return hashlib.md5(file_content.encode()).hexdigest()
    
    def save_resume(self, file_name: str, file_content: str, 
                    resume_data: Dict) -> int:
        """
        Save resume to database
        
        Returns:
            Resume ID
        """
        conn = self._connect()
        cursor = conn.cursor()
        
        file_hash = self._generate_file_hash(file_content)
        
        # Check if resume already exists
        cursor.execute('SELECT id FROM resumes WHERE file_hash = ?', (file_hash,))
        existing = cursor.fetchone()
        
        if existing:
            return existing['id']
        
        # Insert new resume
        cursor.execute('''
            INSERT INTO resumes (
                file_name, file_hash, candidate_name, contact_email, contact_phone,
                skills, experience, education, certifications, raw_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            file_name,
            file_hash,
            resume_data.get('name', ''),
            resume_data.get('contact', {}).get('email', ''),
            resume_data.get('contact', {}).get('phone', ''),
            json.dumps(resume_data.get('skills', [])),
            json.dumps(resume_data.get('experience', [])),
            json.dumps(resume_data.get('education', [])),
            json.dumps(resume_data.get('certifications', [])),
            resume_data.get('raw_text', '')
        ))
        
        conn.commit()
        return cursor.lastrowid
    
    def save_job_description(self, job_data: Dict) -> int:
        """
        Save job description to database
        
        Returns:
            Job ID
        """
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO job_descriptions (
                title, company, job_type, required_skills, experience_requirements,
                education_requirements, responsibilities, raw_text
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job_data.get('title', ''),
            json.dumps(job_data.get('company', {})),
            job_data.get('job_type', ''),
            json.dumps(job_data.get('required_skills', [])),
            json.dumps(job_data.get('experience', {})),
            json.dumps(job_data.get('education', [])),
            json.dumps(job_data.get('responsibilities', [])),
            job_data.get('raw_text', '')
        ))
        
        conn.commit()
        return cursor.lastrowid
    
    def save_analysis_result(self, resume_id: int, job_id: int, 
                             match_result: Dict, feedback: Dict) -> int:
        """
        Save analysis result to database
        
        Returns:
            Analysis ID
        """
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO analysis_results (
                resume_id, job_id, overall_score, category,
                skills_score, experience_score, education_score, similarity_score,
                matched_skills, missing_skills, feedback
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            resume_id,
            job_id,
            match_result.get('overall_score', 0),
            match_result.get('category', ''),
            match_result.get('breakdown', {}).get('skills_score', 0),
            match_result.get('breakdown', {}).get('experience_score', 0),
            match_result.get('breakdown', {}).get('education_score', 0),
            match_result.get('breakdown', {}).get('similarity_score', 0),
            json.dumps(match_result.get('matched_skills', [])),
            json.dumps(match_result.get('missing_skills', [])),
            json.dumps(feedback)
        ))
        
        conn.commit()
        return cursor.lastrowid
    
    def save_enhanced_cv(self, resume_id: int, job_id: Optional[int],
                         enhanced_content: str, improvements: List[str]) -> int:
        """
        Save enhanced CV to database
        
        Returns:
            Enhanced CV ID
        """
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO enhanced_cvs (
                resume_id, job_id, enhanced_content, improvements_made
            ) VALUES (?, ?, ?, ?)
        ''', (
            resume_id,
            job_id,
            enhanced_content,
            json.dumps(improvements)
        ))
        
        conn.commit()
        return cursor.lastrowid
    
    def get_resume(self, resume_id: int) -> Optional[Dict]:
        """Get resume by ID"""
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM resumes WHERE id = ?', (resume_id,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_all_resumes(self) -> List[Dict]:
        """Get all resumes"""
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM resumes ORDER BY created_at DESC')
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def get_analysis_history(self, resume_id: Optional[int] = None) -> List[Dict]:
        """Get analysis history, optionally filtered by resume ID"""
        conn = self._connect()
        cursor = conn.cursor()
        
        if resume_id:
            cursor.execute('''
                SELECT ar.*, jd.title as job_title, r.candidate_name
                FROM analysis_results ar
                JOIN job_descriptions jd ON ar.job_id = jd.id
                JOIN resumes r ON ar.resume_id = r.id
                WHERE ar.resume_id = ?
                ORDER BY ar.created_at DESC
            ''', (resume_id,))
        else:
            cursor.execute('''
                SELECT ar.*, jd.title as job_title, r.candidate_name
                FROM analysis_results ar
                JOIN job_descriptions jd ON ar.job_id = jd.id
                JOIN resumes r ON ar.resume_id = r.id
                ORDER BY ar.created_at DESC
            ''')
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_enhanced_cvs(self, resume_id: Optional[int] = None) -> List[Dict]:
        """Get enhanced CVs, optionally filtered by resume ID"""
        conn = self._connect()
        cursor = conn.cursor()
        
        if resume_id:
            cursor.execute('''
                SELECT ec.*, r.file_name, r.candidate_name
                FROM enhanced_cvs ec
                JOIN resumes r ON ec.resume_id = r.id
                WHERE ec.resume_id = ?
                ORDER BY ec.created_at DESC
            ''', (resume_id,))
        else:
            cursor.execute('''
                SELECT ec.*, r.file_name, r.candidate_name
                FROM enhanced_cvs ec
                JOIN resumes r ON ec.resume_id = r.id
                ORDER BY ec.created_at DESC
            ''')
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        conn = self._connect()
        cursor = conn.cursor()
        
        stats = {}
        
        # Count resumes
        cursor.execute('SELECT COUNT(*) as count FROM resumes')
        stats['total_resumes'] = cursor.fetchone()['count']
        
        # Count job descriptions
        cursor.execute('SELECT COUNT(*) as count FROM job_descriptions')
        stats['total_jobs'] = cursor.fetchone()['count']
        
        # Count analyses
        cursor.execute('SELECT COUNT(*) as count FROM analysis_results')
        stats['total_analyses'] = cursor.fetchone()['count']
        
        # Average score
        cursor.execute('SELECT AVG(overall_score) as avg_score FROM analysis_results')
        stats['average_score'] = cursor.fetchone()['avg_score'] or 0
        
        # Count enhanced CVs
        cursor.execute('SELECT COUNT(*) as count FROM enhanced_cvs')
        stats['total_enhanced_cvs'] = cursor.fetchone()['count']
        
        return stats
    
    def delete_resume(self, resume_id: int) -> bool:
        """Delete resume and related records"""
        conn = self._connect()
        cursor = conn.cursor()
        
        # Delete related records first
        cursor.execute('DELETE FROM analysis_results WHERE resume_id = ?', (resume_id,))
        cursor.execute('DELETE FROM enhanced_cvs WHERE resume_id = ?', (resume_id,))
        
        # Delete resume
        cursor.execute('DELETE FROM resumes WHERE id = ?', (resume_id,))
        
        conn.commit()
        return cursor.rowcount > 0
    
    def delete_analysis(self, analysis_id: int) -> bool:
        """Delete analysis result by ID"""
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM analysis_results WHERE id = ?', (analysis_id,))
        
        conn.commit()
        return cursor.rowcount > 0
    
    def delete_enhanced_cv(self, cv_id: int) -> bool:
        """Delete enhanced CV by ID"""
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM enhanced_cvs WHERE id = ?', (cv_id,))
        
        conn.commit()
        return cursor.rowcount > 0
    
    def mark_for_interview(self, resume_id: int, job_id: int, 
                          interview_status: str = "pending") -> int:
        """Mark a resume for interview"""
        conn = self._connect()
        cursor = conn.cursor()
        
        # Check if already marked
        cursor.execute('''
            SELECT id FROM analysis_results 
            WHERE resume_id = ? AND job_id = ?
        ''', (resume_id, job_id))
        
        existing = cursor.fetchone()
        
        if existing:
            # Update existing record
            cursor.execute('''
                UPDATE analysis_results 
                SET interview_status = ?, interview_marked_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (interview_status, existing['id']))
            conn.commit()
            return existing['id']
        else:
            return None
    
    def get_interview_candidates(self) -> List[Dict]:
        """Get all resumes marked for interview"""
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ar.*, r.candidate_name, r.contact_email, r.contact_phone,
                   jd.title as job_title, r.file_name
            FROM analysis_results ar
            JOIN resumes r ON ar.resume_id = r.id
            JOIN job_descriptions jd ON ar.job_id = jd.id
            WHERE ar.interview_status IS NOT NULL
            ORDER BY ar.overall_score DESC, ar.created_at DESC
        ''')
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def update_interview_status(self, analysis_id: int, status: str, 
                                notes: str = "") -> bool:
        """Update interview status and notes"""
        conn = self._connect()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE analysis_results 
            SET interview_status = ?, interview_notes = ?, 
                interview_marked_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (status, notes, analysis_id))
        
        conn.commit()
        return cursor.rowcount > 0
    
    def close(self):
        """Close database connection"""
        self._close()


# Global database instance
_db_manager = None


def get_db_manager(db_path: str = "database.db") -> DatabaseManager:
    """Get or create database manager instance"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager(db_path)
    return _db_manager


if __name__ == "__main__":
    print("Database Manager Module")
    print("Please use this module with the main application.")
