"""Database tables. Content (questions) comes from the repo; the database keeps people, lock state,
attempts, grades, tasks, submissions, feedback and the audit log."""
from datetime import datetime, timezone

from sqlalchemy import (JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, Index, BigInteger, or_)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def now():
    return datetime.now(timezone.utc)


ROLES = ('admin', 'faculty', 'ta', 'student')


class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(200), unique=True)
    email: Mapped[str | None] = mapped_column(String(200), unique=True)
    full_name: Mapped[str] = mapped_column(String(200))
    student_id: Mapped[str | None] = mapped_column(String(40), unique=True)
    role: Mapped[str] = mapped_column(String(10), default='student')      # primary role (shown first)
    roles: Mapped[list[str]] = mapped_column(ARRAY(String(10)), default=lambda: ['student'])   # every role the user holds
    is_preview: Mapped[bool] = mapped_column(Boolean, default=False)   # staff member's own student record: left out of all class statistics
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    approval: Mapped[str] = mapped_column(String(10), default='approved')   # approved | pending (self sign-up waiting for a teacher)
    team: Mapped[str | None] = mapped_column(String(60))
    section: Mapped[str | None] = mapped_column(String(60))
    password_hash: Mapped[str] = mapped_column(String(200))
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=True)
    session_version: Mapped[int] = mapped_column(Integer, default=1)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    def has(self, role):
        return role in (self.roles or [self.role])

    @property
    def is_staff(self):
        return self.has('admin') or self.has('faculty')

    @property
    def is_grader(self):
        """Can open the teacher portal: faculty, admins and TAs (TAs read and mark only)."""
        return self.is_staff or self.has('ta')

    @property
    def is_student(self):
        return self.has('student')

    @classmethod
    def with_role(cls, role):
        return cls.roles.any(role)

    @classmethod
    def staff_expr(cls):
        return or_(cls.roles.any('admin'), cls.roles.any('faculty'))

    @classmethod
    def class_member(cls):
        """Students who count in class statistics, grade books and digests (not staff preview records)."""
        return cls.roles.any('student') & cls.is_preview.is_(False)


class Quiz(Base):
    """One graded quiz or one practice set, imported from the repo by `sync`."""
    __tablename__ = 'quizzes'
    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(40), unique=True)          # week-01/graded, week-01/practice-1
    week: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(10))                      # graded | practice
    set_no: Mapped[int] = mapped_column(Integer, default=0)
    title: Mapped[str] = mapped_column(String(300))
    content: Mapped[dict] = mapped_column(JSON)                        # the full file, answer key included
    content_hash: Mapped[str] = mapped_column(String(64))
    source_path: Mapped[str] = mapped_column(String(300))
    is_sample: Mapped[bool] = mapped_column(Boolean, default=False)
    present: Mapped[bool] = mapped_column(Boolean, default=True)       # false when the file left the repo
    locked: Mapped[bool] = mapped_column(Boolean, default=True)
    opens_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closes_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    max_attempts: Mapped[int] = mapped_column(Integer, default=1)
    show_results: Mapped[str] = mapped_column(String(15), default='after_release')   # graded: after_release (default) | immediate
    results_released: Mapped[bool] = mapped_column(Boolean, default=False)
    release_level: Mapped[str] = mapped_column(String(6), default='full')    # score (score only) | full (score + answers + explanations)
    release_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   # scheduled release
    notify_on_release: Mapped[bool] = mapped_column(Boolean, default=False)
    release_notified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ai_enabled: Mapped[bool] = mapped_column(Boolean, default=False)       # AI assessment of written answers
    ai_mode: Mapped[str] = mapped_column(String(6), default='draft')
    synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class AttemptGrant(Base):
    """Extra attempts on one quiz for one student."""
    __tablename__ = 'attempt_grants'
    __table_args__ = (UniqueConstraint('quiz_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey('quizzes.id', ondelete='CASCADE'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    extra: Mapped[int] = mapped_column(Integer, default=1)
    granted_by: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Attempt(Base):
    __tablename__ = 'attempts'
    __table_args__ = (Index('ix_attempts_quiz_user', 'quiz_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey('quizzes.id', ondelete='CASCADE'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(12), default='in_progress')   # in_progress | submitted | voided
    snapshot: Mapped[dict] = mapped_column(JSON)                  # the quiz content as it was when the attempt started
    seed: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    over_time: Mapped[bool] = mapped_column(Boolean, default=False)
    auto_points: Mapped[float] = mapped_column(Float, default=0)
    score: Mapped[float] = mapped_column(Float, default=0)
    max_score: Mapped[float] = mapped_column(Float, default=0)
    needs_grading: Mapped[bool] = mapped_column(Boolean, default=False)
    graded_by: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    graded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    feedback: Mapped[str | None] = mapped_column(Text)
    void_reason: Mapped[str | None] = mapped_column(Text)
    ai_summary: Mapped[str | None] = mapped_column(Text)          # AI draft of the overall feedback (teacher reviews it)
    ai_summary_model: Mapped[str | None] = mapped_column(String(120))

    quiz: Mapped[Quiz] = relationship(foreign_keys=[quiz_id])
    user: Mapped[User] = relationship(foreign_keys=[user_id])
    answers: Mapped[list['Answer']] = relationship(back_populates='attempt', cascade='all, delete-orphan', order_by='Answer.position')

    @property
    def percent(self):
        return round(100 * self.score / self.max_score) if self.max_score else 0


class Answer(Base):
    __tablename__ = 'answers'
    __table_args__ = (UniqueConstraint('attempt_id', 'question_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey('attempts.id', ondelete='CASCADE'))
    question_id: Mapped[str] = mapped_column(String(40))
    position: Mapped[int] = mapped_column(Integer, default=0)
    response: Mapped[object] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(10))               # correct | partial | wrong | blank | manual | graded
    auto_points: Mapped[float] = mapped_column(Float, default=0)
    manual_points: Mapped[float | None] = mapped_column(Float)    # teacher's mark; overrides auto_points when set
    max_points: Mapped[float] = mapped_column(Float, default=1)
    feedback: Mapped[str | None] = mapped_column(Text)
    ai_points: Mapped[float | None] = mapped_column(Float)
    ai_feedback: Mapped[str | None] = mapped_column(Text)
    ai_model: Mapped[str | None] = mapped_column(String(120))
    ai_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    attempt: Mapped[Attempt] = relationship(back_populates='answers')

    @property
    def points(self):
        return self.manual_points if self.manual_points is not None else self.auto_points


class Task(Base):
    __tablename__ = 'tasks'
    id: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[str] = mapped_column(String(30), default='other')     # a key of the course weighting
    rubric: Mapped[str | None] = mapped_column(Text)
    ai_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_mode: Mapped[str] = mapped_column(String(6), default='draft')       # draft (teacher confirms) | final
    title: Mapped[str] = mapped_column(String(300))
    description: Mapped[str] = mapped_column(Text, default='')
    week: Mapped[int | None] = mapped_column(Integer)
    target: Mapped[str] = mapped_column(String(10), default='all')        # all | team | student
    target_team: Mapped[str | None] = mapped_column(String(60))
    target_user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    late_policy: Mapped[str] = mapped_column(String(10), default='allow')  # allow | penalty | block
    late_penalty: Mapped[int] = mapped_column(Integer, default=0)          # percent off when late_policy = penalty
    max_points: Mapped[float] = mapped_column(Float, default=10)
    allow_files: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    target_user: Mapped[User | None] = relationship(foreign_keys=[target_user_id])


class Submission(Base):
    __tablename__ = 'submissions'
    __table_args__ = (UniqueConstraint('task_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey('tasks.id', ondelete='CASCADE'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    text: Mapped[str] = mapped_column(Text, default='')
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    is_late: Mapped[bool] = mapped_column(Boolean, default=False)
    grade: Mapped[float | None] = mapped_column(Float)
    feedback: Mapped[str | None] = mapped_column(Text)
    graded_by: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    graded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ai_score: Mapped[float | None] = mapped_column(Float)
    ai_feedback: Mapped[str | None] = mapped_column(Text)
    ai_model: Mapped[str | None] = mapped_column(String(120))
    ai_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    embedding: Mapped[list | None] = mapped_column(JSON)                   # for the similarity check
    embedding_model: Mapped[str | None] = mapped_column(String(120))
    task: Mapped[Task] = relationship()
    user: Mapped[User] = relationship(foreign_keys=[user_id])
    files: Mapped[list['SubmissionFile']] = relationship(back_populates='submission', cascade='all, delete-orphan', order_by='SubmissionFile.id')


class SubmissionFile(Base):
    __tablename__ = 'submission_files'
    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey('submissions.id', ondelete='CASCADE'))
    original_name: Mapped[str] = mapped_column(String(255))
    stored_name: Mapped[str] = mapped_column(String(255))
    size: Mapped[int] = mapped_column(BigInteger)
    sha256: Mapped[str] = mapped_column(String(64))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    submission: Mapped[Submission] = relationship(back_populates='files')


class Feedback(Base):
    """A note from a teacher to one student (not tied to a submission)."""
    __tablename__ = 'feedback'
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    author_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    week: Mapped[int | None] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    author: Mapped[User | None] = relationship(foreign_keys=[author_id])


class AuditLog(Base):
    __tablename__ = 'audit_log'
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    action: Mapped[str] = mapped_column(String(60))
    target: Mapped[str | None] = mapped_column(String(120))
    detail: Mapped[dict | None] = mapped_column(JSON)
    ip: Mapped[str | None] = mapped_column(String(64))
    actor: Mapped[User | None] = relationship()


class LoginFailure(Base):
    __tablename__ = 'login_failures'
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    username: Mapped[str] = mapped_column(String(200), index=True)
    ip: Mapped[str] = mapped_column(String(64), index=True)


class EmailToken(Base):
    """One-time links for email verification and password reset (only a hash of the token is stored)."""
    __tablename__ = 'email_tokens'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    purpose: Mapped[str] = mapped_column(String(10))          # verify | reset
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    payload: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    user: Mapped[User] = relationship()


class Setting(Base):
    __tablename__ = 'settings'
    key: Mapped[str] = mapped_column(String(60), primary_key=True)
    value: Mapped[object] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_by: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))


class Announcement(Base):
    __tablename__ = 'announcements'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    target: Mapped[str] = mapped_column(String(10), default='all')        # all | team
    target_team: Mapped[str | None] = mapped_column(String(60))
    send_email: Mapped[bool] = mapped_column(Boolean, default=False)
    emailed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    author: Mapped[User | None] = relationship()


class AIJob(Base):
    """Every AI request: what was asked, which model answered, and the result. Advisory unless a teacher says otherwise."""
    __tablename__ = 'ai_jobs'
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(30))       # assess_answer, assess_submission, explain, draft_feedback, questions, digest, at_risk, similarity
    target: Mapped[str | None] = mapped_column(String(60))
    status: Mapped[str] = mapped_column(String(10), default='queued')   # queued | running | done | failed
    requested_by: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    model: Mapped[str | None] = mapped_column(String(120))
    params: Mapped[dict | None] = mapped_column(JSON)
    result: Mapped[dict | None] = mapped_column(JSON)
    error: Mapped[str | None] = mapped_column(Text)


class EmailLog(Base):
    """Every email the portal tried to send: who, what, result. Never the body (it may hold links)."""
    __tablename__ = 'email_log'
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    to: Mapped[str] = mapped_column(String(200))
    subject: Mapped[str] = mapped_column(String(300))
    template: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(10))           # sent | skipped | failed
    error: Mapped[str | None] = mapped_column(String(500))


class Archive(Base):
    """A finished semester: a read-only ZIP of every grade, script and submission, made by the rollover."""
    __tablename__ = 'archives'
    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    created_by: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    path: Mapped[str] = mapped_column(String(300))
    size: Mapped[int] = mapped_column(BigInteger, default=0)
    counts: Mapped[dict | None] = mapped_column(JSON)
