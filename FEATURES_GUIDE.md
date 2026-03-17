# Dashboard Features Guide

## New Features Added

### 1. 🗑️ Delete Options

You can now delete data from the dashboard:

#### Delete Individual Analysis
- Go to **Dashboard** → **All Resumes** tab
- Expand a resume
- Find the analysis you want to delete
- Click **🗑️ Delete** button next to the analysis

#### Delete Entire Resume
- Go to **Dashboard** → **All Resumes** tab
- Expand a resume
- Scroll to bottom
- Click **🗑️ Delete Entire Resume** button
- This deletes the resume and all related analyses

#### Delete Enhanced CV
- Go to **Dashboard** → **Enhanced CVs** tab
- Expand the CV you want to delete
- Click the delete button (coming soon)

---

### 2. ⭐ Select for Interview

Mark candidates for interview process:

#### How to Select a Candidate
1. Go to **Dashboard** → **All Resumes** tab
2. Expand a resume with good analysis results
3. Find an analysis with good score
4. Click **⭐ Select for Interview** button
5. Candidate is now marked as "Pending" interview

#### Interview Candidates Tab
New **5th tab** in dashboard shows all selected candidates:
- Ranked by match score (highest first)
- Shows complete candidate details
- Shows contact information
- Shows score breakdown

#### Interview Status Options
Update candidate status through the interview process:
- **Pending** - Initially selected, waiting for action
- **Scheduled** - Interview scheduled
- **Completed** - Interview completed
- **Offered** - Job offer extended
- **Rejected** - Not moving forward

#### Interview Notes
- Add notes for each candidate
- Notes are saved when you update status
- View notes anytime in Interview Candidates tab

#### Actions for Interview Candidates
- **Update Status** - Change interview status
- **View Feedback** - See AI-generated feedback
- **Download Enhanced CV** - Get optimized CV
- **Remove from Interview** - Remove from list

---

## Dashboard Tabs Overview

### Tab 1: 📄 All Resumes
- View all uploaded resumes
- See contact information
- View skills, education, certifications
- See analysis history
- **Select for interview**
- **Delete analyses or entire resumes**

### Tab 2: 💼 Job Descriptions
- View all stored job descriptions
- See how many analyses per job
- View candidate comparisons

### Tab 3: 📈 Analysis History
- Complete analysis history
- Filter by minimum score
- Detailed score breakdowns
- Skills analysis (matched/missing)
- Feedback summary
- **Select for interview from here too**

### Tab 4: 📝 Enhanced CVs
- All generated enhanced CVs
- View improvements made
- Preview CV content
- Download enhanced CVs

### Tab 5: ⭐ Interview Candidates (NEW!)
- Ranked list of selected candidates
- Complete candidate profiles
- Interview status management
- Interview notes
- Download enhanced CVs
- Remove from interview list

---

## Workflow Example

### Complete Hiring Workflow

1. **Upload & Analyze**
   - Upload resumes in Tab 1
   - Analyze against job descriptions
   - Review scores in Tab 2

2. **Review Feedback**
   - Check Tab 3 for detailed analysis
   - Review AI feedback and recommendations

3. **Select Top Candidates**
   - Click "⭐ Select for Interview" for scores > 70%
   - Select 3-5 top candidates

4. **Manage Interviews**
   - Go to Tab 5 "Interview Candidates"
   - See ranked list of candidates
   - Update status to "Scheduled"
   - Add interview notes

5. **Post-Interview**
   - Update status to "Completed"
   - Add interview feedback in notes
   - Update to "Offered" or "Rejected"

6. **Clean Up**
   - Delete unwanted analyses
   - Keep database organized

---

## Database Statistics

View real-time statistics in sidebar:
- Total Resumes
- Total Analyses
- Average Score
- Enhanced CVs Count

---

## Tips

- **Best Practice**: Select candidates with score ≥ 70%
- **Organize**: Delete test/unused analyses regularly
- **Notes**: Always add interview notes for reference
- **Download**: Save enhanced CVs before removing candidates
- **Ranking**: Interview tab auto-sorts by score (highest first)

---

## Keyboard Shortcuts

- **Tab Navigation**: Click tabs or use arrow keys
- **Refresh**: Press F5 to refresh dashboard
- **Search**: Use browser search (Ctrl+F) to find candidates

---

## Support

For issues or questions, check:
- README.md for setup instructions
- preview_database.py for command-line database view
- Database file: database.db
