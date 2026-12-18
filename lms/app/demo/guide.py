"""The presenter's guided walkthrough: each step switches to a persona and opens a real page (no slides)."""
STEPS = [  # persona key, path, title, what to show
    ('ava', '/student', 'Student sign-in and onboarding', 'Ava signs in for the first time: the welcome dialog offers the guided tour.'),
    ('alex', '/student', 'Personalised student home', 'Alex sees the next activity, what is coming up and what changed since the last visit.'),
    ('alex', '/student/week/6', 'Course week and learning', 'Week 6: objectives, materials, the week\'s quiz and what is still to do.'),
    ('sofia', '/student/team#matrix', 'Team selection matrix', 'Sofia has no team: free, taken and locked places; choose one and confirm.'),
    ('noah', '/student/team#invite', 'Team creation and invitation', 'Noah created Team 02 and invited Olivia; invite another classmate.'),
    ('olivia', '/notifications', 'Accept the invitation', 'Olivia has the invitation in Notifications and in the demo inbox; review and accept it.'),
    ('alex', '/team/meetings', 'Team workspace and meetings', 'Meetings with minutes, action items and the next sprint review.'),
    ('alex', '/reflections', 'Reflection submission', 'Alex has a draft Week 6 reflection: finish and submit it.'),
    ('emma', '/student/tasks', 'Assignment submission', 'Submit Assignment 03 early, or open a graded one with feedback.'),
    ('ethan', '/student/week/6', 'Quiz attempt', 'Ethan\'s Quiz 03 attempt is submitted; the teacher can void it and he can try again.'),
    ('ta1', '/teacher/grading', 'Teaching assistant review', 'Sarah sees her tutorial group\'s submissions and saves provisional marks.'),
    ('coord', '/teacher/grading', 'Faculty grading and feedback', 'Dr Rahman reviews the provisional marks and releases them.'),
    ('coord', '/teacher/analysis?scope=student', 'Individual student analytics', 'Choose any student, with or without a team.'),
    ('coord', '/teacher/analysis?scope=team&view=teams', 'Team analytics', 'Team formation and progress per team.'),
    ('coord', '/teacher/analysis?scope=course', 'Course analytics', 'The whole class, one view at a time.'),
    ('admin', '/demo/admin', 'Administrator operations', 'Enrolments, staff, tutorial groups and course information (synthetic data).'),
    ('alex', '/assistant/summary', 'Summarise my day (built-in)', 'Priorities, deadlines, estimates and reasons, calculated by the LMS without any AI.'),
    ('alex', '/assistant', 'Assistant chat', 'Ask "What should I do first?" or in Bengali; connect a personal AI (optional) in AI settings.'),
    ('coord', '/assistant/summary', 'Faculty summary', 'Marking queue, approvals, reflections without feedback, team exceptions, quizzes opening.'),
]

SCENARIOS = [  # label, persona key, path
    ('New student onboarding', 'ava', '/student'), ('Student without a team', 'sofia', '/student/team#matrix'),
    ('Student receiving an invitation', 'olivia', '/student'), ('Student needing support', 'liam', '/student'),
    ('Faculty grading submissions', 'coord', '/teacher/grading'), ('Teaching assistant reviewing work', 'ta1', '/teacher/grading'),
    ('Individual student analytics', 'coord', '/teacher/analysis?scope=student'), ('Team formation matrix', 'noah', '/student/team#allteams'),
    ('Quiz attempt management', 'coord', '/teacher/analysis?scope=student'), ('Reflection and feedback', 'alex', '/reflections'),
    ('AI: student summary', 'alex', '/assistant/summary'), ('AI: faculty summary', 'coord', '/assistant/summary'),
    ('AI: grading suggestion', 'coord', '/teacher/grading'), ('AI: analytics explanation', 'coord', '/teacher/analysis?scope=student'),
    ('AI: without any provider', 'emma', '/assistant/settings'),
]
