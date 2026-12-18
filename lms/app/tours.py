"""2.3: first-run guided tours, one per role (student, faculty, admin), shown on that role's home page.

A tour only points at what is on the page: each step names one or more targets (CSS selectors, first match wins) and is
skipped when none is present (a course without teams has no team step). Progress is kept per person and tour in
tour_progress, so a tour finished once is not offered again, "Explore on my own" is remembered, and closing a tour keeps
its place for later. Raise VERSION to offer a changed tour to everyone again. A tour never changes any course record.
"""
from sqlalchemy import select

from .models import TourProgress, now

VERSION = 1
HOME = {'/student': 'student', '/teacher': 'faculty', '/admin': 'admin'}
TITLES = {'student': 'your learning workspace', 'faculty': 'your teaching workspace', 'admin': 'academic operations'}
WELCOME = {
    'student': 'Everything for your semester is here. A short tour shows your next activity, your courses and weeks, team formation, your progress and your notifications.',
    'faculty': 'A short tour shows what needs your attention, your quick actions, team formation, reflections and grading, and individual student analytics.',
    'admin': 'A short tour shows the operational alerts, the institution overview and where users, courses, terms, enrolment, email and the audit log are managed.',
}
STEPS = {
    'student': [
        ('[data-tour=home]', 'Your home', 'This is your personal learning workspace. What needs doing, what is coming up and what changed since your last visit appear here.'),
        ('[data-tour=next], [data-tour=team-card]', 'Your next activity', 'The single most useful next step, with the reason it is shown. Continue it with one click.'),
        ('nav a[href="/materials"]', 'Weekly learning materials', 'Each week organises its materials, activities and required tasks in one place.'),
        ('nav a[href="/student/tasks"]', 'Assignments and quizzes', 'Instructions, deadlines, your submissions and quiz attempts.'),
        ('[data-tour=team-card], nav a[href="/student/team"]', 'Team formation', 'Choose a free place in a team, create a team, or invite classmates. Your team workspace (meetings, tasks, documents) lives here too.'),
        ('nav a[href="/reflections"]', 'Reflections and feedback', 'Write your weekly reflections and read your teacher\'s feedback in the LMS.'),
        ('nav a[href="/student/progress"]', 'My progress', 'Your own learning analytics, one view at a time: progress, results, quizzes, reflections, team responsibilities and upcoming work.'),
        ('nav a[href="/timeline"], [data-tour=soon]', 'Timeline', 'Every deadline and date from all your courses, by day.'),
        ('[data-tour=bell]', 'Notifications', 'Team invitations, answers and reminders. Anything that still needs doing stays marked "Action required".'),
        ('[data-tour=search]', 'Search', 'Find a course page, an activity or an action quickly. Keyboard: Ctrl+K (Cmd+K on a Mac).'),
        ('[data-tour=help]', 'Help', 'Guidance, and this tour again whenever you want it.'),
    ],
    'faculty': [
        ('[data-tour=home]', 'Your teaching workspace', 'Your course at a glance: students, teams, and what needs you.'),
        ('[data-tour=attention]', 'Requires attention', 'Only the exceptions: work to mark, unanswered questions, students without a team, missing reflections. Each says why and links to the fix.'),
        ('[data-tour=week]', 'The next 7 days', 'Deadlines, quiz windows, reflections and the team deadline coming up in this course.'),
        ('[data-tour=quick]', 'Quick actions', 'Create an assignment or quiz, post an announcement, add material, review submissions and reflections.'),
        ('nav a[href="/teacher/students"]', 'Students', 'Enrolment, IDs and each student\'s full record.'),
        ('nav a[href="/teacher/teams"]', 'Team formation', 'Set the team rules once (sizes, deadline, invitations) and let students choose free places themselves; place the rest in one step.'),
        ('nav a[href="/teacher/forms"]', 'Reflections and feedback', 'Weekly reflections, templates and peer feedback: completion and your feedback.'),
        ('nav a[href="/teacher/grading"]', 'Grading', 'Written quiz answers and assignment submissions waiting for marking.'),
        ('[data-tour=student-analytics], nav a[href="/teacher/analysis"]', 'Individual student analytics', 'Open Analytics, choose "Individual student", and pick anyone, in a team or not, to see their progress, results, reflections and outstanding work.'),
        ('nav a[href="/teacher/analysis"]', 'Team and course analytics', 'The same explorer with the scope set to Team, Course or Assessment. One view at a time.'),
        ('nav a[href="/teacher/course"]', 'Course setup', 'Weeks, calendar, features and the course\'s rules.'),
        ('[data-tour=bell], [data-tour=help]', 'Notifications and help', 'Notices land in Notifications; Help replays this tour.'),
    ],
    'admin': [
        ('[data-tour=home]', 'Academic operations', 'The institution\'s current terms and offerings at a glance.'),
        ('[data-tour=attention]', 'Requires attention', 'Operational exceptions: sign-ups to approve, offerings without faculty, drafts in the current term, failed emails or jobs, missing backups.'),
        ('[data-tour=overview]', 'Institution overview', 'Active students, faculty and offerings, and whether email and the local AI are on.'),
        ('nav a[href="/admin/people"]', 'Users and roles', 'Everyone\'s account, roles and access; approve sign-ups; reset passwords.'),
        ('nav a[href="/admin/terms"]', 'Academic terms', 'Term names and dates (the one source for every course\'s dates); archive a finished term.'),
        ('nav a[href="/admin/courses"]', 'Courses and faculty', 'Add, clone and archive offerings, assign faculty and enrol students.'),
        ('nav a[href="/admin/bulk"]', 'Enrolment in bulk', 'Courses, faculty and students from one spreadsheet, with a dry run first.'),
        ('[data-tour=quick]', 'Email and integrations', 'Email delivery and its log, the local AI, system health and backups are one click away here.'),
        ('nav a[href="/admin/audit"]', 'Audit records', 'Every sensitive action, filterable and exportable.'),
        ('[data-tour=help]', 'Help', 'Documentation, and this tour again whenever you want it.'),
    ],
}


def eligible(user, tour):
    return {'student': user.is_student, 'faculty': user.is_grader, 'admin': user.has('admin')}.get(tour, False)


def progress(db, user, tour):
    return db.scalar(select(TourProgress).where(TourProgress.user_id == user.id, TourProgress.tour == tour))


def offer(db, user, tour, ask=None):
    """What the home page should do: None, 'welcome' (first visit or a new version), 'resume', or 'start' (asked to replay)."""
    if not eligible(user, tour):
        return None
    if ask == 'start':
        return 'start'
    p = progress(db, user, tour)
    if p is None or p.version < VERSION:
        return 'welcome'
    if p.status == 'started':
        return 'resume'
    return None


def payload(db, user, tour, ask=None):
    o = offer(db, user, tour, ask)
    if not o:
        return None
    p = progress(db, user, tour)
    return {'tour': tour, 'offer': o, 'title': TITLES[tour], 'welcome': WELCOME[tour], 'version': VERSION,
            'step': p.step if (p and o == 'resume') else 0,
            'steps': [{'target': t, 'title': a, 'text': b} for t, a, b in STEPS[tour]]}


def record(db, user, tour, action, step=0):
    """action: start | step | complete | skip | later | reset."""
    p = progress(db, user, tour)
    t = now()
    if action == 'reset':
        if p:
            db.delete(p)
        return None
    if p is None:                       # two quick saves from one page must not both insert: insert-or-keep, then lock the row
        from sqlalchemy.dialects.postgresql import insert
        db.execute(insert(TourProgress).values(user_id=user.id, tour=tour, version=VERSION, step=0, status='started', started_at=t,
                                               updated_at=t).on_conflict_do_nothing(constraint='uq_tour_progress_user_tour'))
        p = db.scalar(select(TourProgress).where(TourProgress.user_id == user.id, TourProgress.tour == tour).with_for_update())
    p.version, p.updated_at = VERSION, t
    p.step = max(0, min(int(step or 0), len(STEPS[tour]) - 1))
    if action == 'complete':
        p.status, p.completed_at = 'completed', t
    elif action == 'skip':
        p.status, p.skipped_at = 'skipped', t
    elif action in ('start', 'step', 'later'):
        p.status = 'started'
    return p
