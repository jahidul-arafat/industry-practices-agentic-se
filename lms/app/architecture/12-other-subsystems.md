# LLD: assignments, materials, discussions, AI Assessment and the rest

**Assignments and submissions** (`routes/student.py`, `routes/teacher.py`, `logic.py`; tables `tasks`, `submissions`): a
student submits text and up to 3 files (10 MB each, stored under `/data/uploads`) before the due time or late if the
assignment allows; staff mark with feedback; a teaching assistant's mark is provisional until faculty release it.

**Learning material** (`materials.py`, `routes/materials.py`): the course's week pages and files from the repository content in
the image (`/content`), or per-course week content stored in the course settings (the demo course); weeks open by date.

**Discussions and announcements** (`discussions.py`, `routes/community.py`; tables `threads`, `posts`, `announcements`):
course or team visibility; announcements can target groups.

**AI Assessment** (the orange button; `ai.py`, `batch.py`, `tasks.py`; table `ai_jobs`): the institution's own model (llama.cpp
on the server) marks written answers against the rubric as jobs on the worker; draft mode (the default) keeps the result for the teacher,
final mode only when the teacher sets it for that quiz or assignment; batch marking runs one answer at a time; every AI score is visible and editable.
Draft feedback and AI practice-question drafts use the same model and stay drafts until a teacher publishes them.

**Rollover and archives** (`rollover.py`; table `archives`): at the end of a semester an administrator creates a read-only ZIP of
grades, scripts and submissions (`/data/archives`) and can start the next term from the same course.

**Tours and help** (`tours.py`, `static/tour.js`; table `tour_progress`): a short guided tour per role, offered once.

**Search** (`search.py`, `static/search.js`): Ctrl/Cmd+K across pages, courses and people the user may see.
