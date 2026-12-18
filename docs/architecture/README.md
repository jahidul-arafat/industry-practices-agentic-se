# Solution architecture (HLD and LLDs)

The same content as **Admin › Architecture** in the LMS (which also lists facts read from the running system: version,
migration, tables and routes). Diagram: [hld.svg](hld.svg).

1. [High-level design](00-hld.md)
2. [Authentication, roles and course scope](01-auth-roles.md)
3. [Courses, terms and settings](02-courses-terms.md)
4. [Quizzes, attempts and voiding](03-quizzes.md)
5. [Teams, the matrix and invitations](04-teams.md)
6. [Reflections, documents and peer feedback](05-reflections-peer.md)
7. [Analytics](06-analytics.md)
8. [The LMS assistant](07-assistant.md)
9. [The demonstration environment](08-demo.md)
10. [Notifications, e-mail, reminders and the digest](09-notifications-mail.md)
11. [Release, deploy, backup and telemetry](10-deploy-backup.md)
12. [The AI orchestrator: how a free model is chosen](ai-orchestrator.md)
13. [Assignments, materials, discussions, AI Assessment and the rest](12-other-subsystems.md)

The source of these files is `lms/app/architecture/` (shipped in the image); copy them here when they change.
