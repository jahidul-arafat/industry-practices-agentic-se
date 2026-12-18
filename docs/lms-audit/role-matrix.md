# Role and permission matrix (LMS 2.1)

Roles are per course, except admin, which is global. One account can hold different roles in different courses: for example, faculty in one course and a student in another. Every rule below is enforced on the server. The pages only show or hide what the server allows.

| What | Student | TA | Faculty | Admin | Where it is enforced |
|---|---|---|---|---|---|
| Join a course with a student code | Yes (not a course they teach) | Only as a student of another course | Only as a student of another course | No (manages enrolments) | `courses.join_blocked` (page and POST) |
| See own courses (My courses) | Yes | Yes | Yes | Yes (plus every course in Admin › Courses) | `courses.my_courses` |
| Read Learning materials | Open weeks | All weeks and teacher notes | All weeks and teacher notes | All weeks and teacher notes | `materials.visible` |
| Take quizzes, submit assignments | Yes | No¹ | No¹ (preview only) | No¹ (read-only "view as") | `require_student`, view-as guard |
| Form and leave own team | Yes, while formation is open | No | No | No | `teams._need_open` |
| Create, assign and move teams; set team rules | No | Read only | Yes | Yes | `require_staff` |
| Ask questions and reply in Discussions | Yes | Yes | Yes | Yes, if in the course | `community.require_member` |
| Moderate Discussions (pin, close, hide, answered) | No | Yes | Yes | Yes | `discussions.moderate` |
| See team-only threads | Own team only | All | All | All | `discussions.visible_filter` |
| Mark quiz scripts and grade submissions | No | Yes (not their own work) | Yes (not their own work) | Yes | `GRADING_POSTS`, self-marking check |
| Void an attempt and undo a void | No | Only if the course allows it | Yes | Yes | `logic.may_void`, course rule `ta_may_void` |
| Release results, lock or unlock, reseal, extra attempts | No | No | Yes | Yes | `require_staff` + `enter_course(need='staff')` |
| Reset a student's password, change name or email | No | No | Only student-only accounts whose every course they teach | Yes | `teacher.account_control` |
| Remove a student from the course (reversible) | No | No | Yes | Yes | membership `active` |
| Deactivate a whole account | No | No | No | Yes | Admin › People |
| Approve a sign-up | No | No | Only sign-ups of their own course | Yes | membership check |
| Edit course identity (code, title, term, staff) | No | No | No | Yes | Admin › Courses |
| Edit weeks, course information, defaults, void rules | No | No | Yes | Yes | Course setup |
| Institution settings, AI model, terms, bulk setup | No | No | No | Yes | `require_admin` |
| Change anything in a past or archived course | No | No | No | No (read-only for everyone) | `read_only_guard`, re-checked after a course switch |

¹ Staff take a quiz as a student only through their own staff-preview student record, which is left out of every statistic.

**Course isolation.** Any object opened by ID is checked against its own course; the session course is not used for this. The objects covered are attempts, quizzes, tasks, submissions, files, figures, threads and team invitations. A teacher of course A gets 403 or 404 on objects from course B. Someone who is faculty in A and only a TA in B has TA powers in B. Tests: `test_v20::test_course_isolation_403_by_any_url`, `test_v21::test_faculty_in_a_and_ta_in_b_has_no_faculty_powers_in_b`, `test_v21::test_discussions_are_per_course`, `test_v21::test_cannot_invite_someone_from_another_course`.
