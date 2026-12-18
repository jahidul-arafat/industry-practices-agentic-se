# Remaining issues and decisions (LMS 2.3.0-rc.1)

Nothing here blocks the release candidate. Items marked **decision** are the owner's to make; the LMS does not decide them.

## Decisions for Jahidul

| # | Decision | Why it is open | What the LMS does now |
|---|---|---|---|
| D1 | **Dark mode** | The brief suggests light/dark/system themes; the standing house style is light ash, academic, orange only on the AI Assessment button. Not built. | Light theme only, high-contrast text and focus outlines. |
| D2 | **Does a pending invitation hold a place?** | Holding places blocks others; not holding means an invitation can lapse when a team fills. | It does **not** hold a place. A team cannot send more invitations than it has free places, and acceptance re-checks capacity; the invitation page explains this. |
| D3 | **Invitation email on the live server** | The live server has no mail allow list (checked 2026-12-18, count only), so after a deploy an invitation emails the classmate's registered address through the course Gmail account, as asked for in LMS-V3-004. A smoke test on the live server must therefore invite only synthetic accounts whose address is the test inbox. | Email states recorded honestly; the invitation works in the LMS even when email is off or fails. |
| D7 | **Reply-To on invitation emails** | The brief asked for Reply-To = the inviter's verified address, and also that students never see a classmate's address. Both cannot hold by default. | Privacy wins by default: no Reply-To. The inviter can tick "Let them reply to my email address" on the confirmation step; then Reply-To is their verified address. |
| D4 | **Show member names on the matrix** | A course setting ("show names") exists, off on course 1. | Occupied places are anonymous except your own team. |
| D5 | **Course 1's team rules, reflection due times, peer questions, commit count, charter evidence** | Open course decisions (not implemented, by instruction). | Unchanged: open self-selection, sizes 1–6, no deadline. |
| D6 | **LMS-019 (quiz time limit) and LMS-042 (grading window)** | Open by instruction. | Unchanged. |

## Known limitations

| # | Limitation | Impact | Next step |
|---|---|---|---|
| L1 | Timeline has a list view only (grouped by day), no month calendar grid. | Low: every date is listed with filters. | A calendar grid if teachers ask for it. |
| L2 | No lecture/tutorial timetable data exists, so "Today's teaching" on the faculty home lists deadlines and windows, not class sessions. | Low. | Add a timetable to Course setup if wanted. |
| L3 | Dashboard layout customisation (reorder, pin, density) not built (optional in the brief). | Low: role defaults need no set-up. | Later, if users ask. |
| L4 | Grounded "assistant" not built (optional). Home's next activity, Coming up, Requires attention and search answer the brief's example questions from LMS data without AI. | None. | — |
| L5 | Delivery confirmation: Gmail SMTP reports only "handed over". The LMS shows "sent", never "delivered". | By design. | — |
| L6 | Automatic email retry: a failed invitation email is retried when the inviter presses "Send the email again" (up to 5 attempts), not on a timer. | Low. | A scheduled retry in the worker if failures are seen in practice. |
| L7 | The guided tours cover each role's home page and navigation; they do not walk across pages. | Low: each step points at the real control. | Mini-tours on complex pages later. |

Remaining defects from the independent QA pass are listed in [acceptance-test-results.md](acceptance-test-results.md).
