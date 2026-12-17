# Problem canvas (sample, filled)

> **Fictional example.** Nodipar City Corporation and every person here are invented for teaching. This is a filled copy of the course [problem canvas template](../../../../templates/problem-canvas.md). Your team writes its own in `docs/problem-canvas.md`.

[← Examples](README.md)

**Version:** 1
**Date:** 2027-01-14

## 1. The problem in one sentence

Shop owners in Nodipar lose one to two working days, and sometimes pay an agent, to renew a trade licence each year. This happens because requirements and fees are unclear, and the payment and licence steps are separate, manual and limited to office hours.

## 2. Who is affected

| Stakeholder | How the problem affects them | How we know (evidence) |
|---|---|---|
| Shop owners (S1) | Close the shop for up to two days; extra trips; agent fees | Interview 01: S1-01, S1-02, S1-05 |
| Licence section staff (O1) | Three times the normal files in June–July; manual checking | Interview 02: O1-01, O1-02 |
| Bank booth clerk (A1) | Long queue; turns people away without a demand note | Interview 03: A1-03, A1-06 |
| Signing officer | Not yet known; files wait for signature | Interview 02: O1-07 (we have not met them) |
| Agents ("the man outside") | Earn fees because the process is hard | S1-05, O1-05, A1-06 |

## 3. How it is done today

1. The shop owner gets a paper from the ward office.
2. The ward office sends files to the licence section by hand, twice a week.
3. At the licence section, staff check the file and write a demand note.
4. The shop owner pays cash at the bank booth before 1 PM.
5. The bank sends a daily list to the licence section the next morning.
6. Staff match the receipt to the list and prepare the file.
7. The file waits for the signing officer.
8. The shop owner comes back to collect the renewed licence.

(In Week 4 this becomes the as-is BPMN model.)

## 4. Pain points

| Pain point | Who feels it | How often / how bad | Evidence |
|---|---|---|---|
| Three or four visits to different desks | Shop owners | Every renewal; one to two days lost | S1-01, S1-02, A1-03 |
| Cash only, booth closes at 1 PM | Shop owners, bank clerk | Daily; forces a return trip | S1-03, A1-01, A1-02 |
| Required documents not known in advance | Shop owners, staff | About half of files incomplete (O1's estimate) | S1-07, O1-03 |
| Fee not shown to the public | Shop owners | When fees change | S1-06, O1-06 |
| Paper hand-offs with a one-day gap | Staff, shop owners | Every file | O1-02, O1-04, A1-05 |
| Peak load in June–July | Staff, bank clerk | Every year | O1-01, A1-06 |

## 5. Root cause

**5 Whys (first chain)**

1. Why do shop owners lose two days? Because they must visit three or four desks, often twice.
2. Why twice? Because files are incomplete, or they reach the bank after 1 PM.
3. Why are files incomplete? Because the list of required documents is not published anywhere the citizen can see.
4. Why is it not published? Because changes arrive as internal circulars that go on an inside notice board.
5. Why? Because no one is responsible for telling citizens about the service. (**Guess. Check with the mentor.**)

**Second chain (payment):** cash only → bank booth is the only channel → payment and licence systems are separate → reconciliation is by hand the next day.

## 6. What success looks like

- A shop owner can renew with **at most one** office visit (today: three or four).
- Incomplete files drop from about 50% to under 15%.
- Time from application to licence drops from about 7 days to 2 in July.

## 7. Constraints

- The renewal date (30 June) may be set by a by-law. Not yet confirmed.
- The bank booth is run by the bank under an agreement; its hours are a bank rule.
- The signing officer's approval is a legal requirement.
- Many shop owners use basic phones; not all use smartphones.

## 8. Assumptions we still need to test

| Assumption | How we will test it | By when |
|---|---|---|
| Most delays happen before payment, not at signature | Interview the signing officer; count files waiting | Week 3 |
| Agents are used by more than a few shop owners | Interview 3 more shop owners in two markets | Week 3 |
| The bank offers an online channel for other city fees | Ask the accounts section | Week 3 |

## 9. Open questions for the client or mentor

- Who decides the renewal date, and can it be spread across the year?
- Is the list of required documents fixed by law, or by local practice?
- Can we observe the licence section for one hour in a busy week?

All open questions are tracked as `question` issues on the team board.
