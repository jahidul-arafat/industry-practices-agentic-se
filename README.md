# Industry Practices in Agentic Software Engineering

> **Start here → [Course website](https://thinking-automata.github.io/industry-practices-agentic-se/)**  
> Students and instructors should use the course website, not this repository. It has every week, quiz, dataset, slide deck and figure.
> The same website runs offline inside the course Docker image: `docker run -p 8080:8080 jahidularafat/agentic-se-course course-portal`, then open http://localhost:8080.

<!-- figure:start -->
<a href="https://thinking-automata.github.io/industry-practices-agentic-se/interactive/course-map.html"><img src="docs/figures/course-map.svg" alt="Course map: 14 weeks, two streams. Click to open the interactive version." width="100%"></a>

*Click the figure to open the interactive version.*
<!-- figure:end -->

A 14-week, industry-led course for final-year CSE students.
Department of CSE, Mawlana Bhashani Science and Technology University (MBSTU), with Orangebd under the Department–Orangebd MoU.

> **Status:** draft for discussion (v3, November 2026). Weeks 1 and 2 are complete. Weeks 3–14 are outlines and will be filled in week by week.

---

## Why this course

Graduates know the theory but struggle in their first industry job.
They have not worked on real problems, in real teams, to professional standards.
They are also unsure how to use AI tools well.

AI is changing how software is built.
This course is designed for students who graduate in **2028 and later**, when AI agents do most of the hands-on labour of software work.
The skills that matter then are understanding the problem, the process and the people, judging what the agents produce, deciding, and delivering as a team.
This course teaches exactly that.
Students leave thinking like product engineers, working to industry standards, managing their work like professional teams, and directing AI agents responsibly.

## How students learn: agents do the labour, students think

This course is fully agentic from the first class.
It does not teach the traditional way of doing software engineering by hand.
There are no whiteboards, sticky notes, paper exercises or hand-typed boilerplate.
Brainstorming, maps, diagrams, documents, tests and code are all produced by AI assistants and coding agents.

Agents do most of the labour. Students do four things:

| Students… | What it means |
|---|---|
| **Brainstorm** | Explore ideas and options together with the agent |
| **Understand** | Read and make sense of everything the agent produced |
| **Explain** | Say in their own words what was done, why, and what could be wrong |
| **Decide** | Choose, reject or redirect the agent's work, and own the decision |

The students' job is to **direct the AI, check what it produced, explain it, and decide**.
Every task follows five steps: **Ask → Inspect → Explain → Challenge and improve → Log.**
Marks go to understanding and judgement, not typing.
In every review and viva, students must explain any part of their work.

Every required tool is free: GitHub Copilot (free plan, or free Copilot Student for verified students) and a local model run with Ollama and the Aider agent.
Details: [learning method and free toolchain](docs/agentic-toolchain.md).

## Course at a glance

| Item | Detail |
|---|---|
| Placement | Fourth Year First Semester (Level 4, Term 1) |
| Credits | 3.0 (Student Learning Time 120 hours; Credit = SLT/40) |
| Contact hours | 42 face-to-face: Stream A 2 h/week (28 h) + Stream B 1 h/week (14 h) |
| Stream A (major part) | Industry thinking, standards, design thinking, as-is/to-be process, project management and Scrum, team dynamics and conflict management. Non-technical, not tool-driven. Led by Md. Shamim Hossain. |
| Stream B | Hands-on labs and project mentoring by Orangebd subject-matter experts: AI coding agents from Week 1 (GitHub Copilot and a local Ollama model), Git and GitHub, BPMN, prototyping with Lovable, building the product with the agent, run as Scrum sprints. All required tools are free. |
| Teams | 4–5 students per team; 1–2 Orangebd mentors per team |
| Assessment | No written exam. Four project gates plus individual evidence (see [Assessment](#assessment)). |
| Prerequisites | CSE3105 Software Engineering, CSE2203 Database Management Systems, CSE3107 Multimedia and Web Engineering |

## How the two streams connect

Every idea taught in Stream A is applied in Stream B within one or two weeks.

| Step | Stream A: think | Stream B: build |
|---|---|---|
| 1. Understand | Industry view; design thinking: empathise and define | Stakeholder interviews; problem canvas |
| 2. As-is | Map how the work is done today; find pain points | Model the as-is process in BPMN 2.0 |
| 3. To-be | Redesign the process; set standards and measures | Model the to-be process; derive requirements |
| 4. Prototype | Ideate and test ideas with users | Clickable prototype in Lovable; user testing |
| 5. Plan and team | Project management, Scrum, team dynamics, conflict | Sprint planning, stand-ups, reviews, retrospectives |
| 6. Build | Quality, standards and ownership in delivery | Build the product with the AI agent; review, test, release |
| 7. Present | Communicating value to clients and leadership | Demo Day |

## Weekly plan

| Week | Stream A (Shamim Hossain) | Stream B (Orangebd SMEs) | Status |
|---|---|---|---|
| [01](weeks/week-01/) | How industry really works | Team formation, problem pack, tool setup incl. AI agents (GitHub Copilot, local Ollama + Aider) | **Complete** |
| [02](weeks/week-02/) | Thinking before building | Stakeholder interviews, AI-grouped themes (local model), problem canvas, GitHub Issues and Projects via agent | **Complete** |
| [03](weeks/week-03/) | Design thinking I: empathise and define | Personas and journey maps | Outline |
| [04](weeks/week-04/) | As-is analysis | BPMN 2.0 basics; as-is model · *Industry visits: teams 1–3* | Outline |
| [05](weeks/week-05/) | Industry standards | As-is review · **Gate 1 (15%)** | Outline |
| [06](weeks/week-06/) | To-be design | To-be BPMN; user stories | Outline |
| [07](weeks/week-07/) | Design thinking II: ideate, prototype, test | Prototyping with Lovable · *Visits: teams 4–6* | Outline |
| [08](weeks/week-08/) | From process to product | User testing · **Gate 2 (20%)** | Outline |
| [09](weeks/week-09/) | Project management and Scrum (high level) | Sprint 1 planning; agent lab I: spec-driven development | Outline |
| [10](weeks/week-10/) | Team dynamics and conflict management | Sprint 1 review and retrospective; agent lab II · *Visits: teams 7–9* | Outline |
| [11](weeks/week-11/) | Quality and responsible practice | Sprint 2; agent lab III · **Gate 3 (20%)** | Outline |
| [12](weeks/week-12/) | Industry trends | Accessibility and usability fixes; documentation · *Visits: remaining teams* | Outline |
| [13](weeks/week-13/) | Presenting to clients and leadership; careers | Demo rehearsal; individual vivas | Outline |
| [14](weeks/week-14/) | Wrap-up | **Gate 4: Demo Day (25%)** | Outline |

## Course outcomes (OBE)

| CO | On completion, students can… | PO |
|---|---|---|
| CO1 | Explain how software is delivered in industry and apply relevant industry standards | PO1, PO6 |
| CO2 | Apply design thinking to understand users and frame the right problem | PO2, PO4 |
| CO3 | Analyse an as-is process and design an improved to-be process | PO2, PO3 |
| CO4 | Model processes in BPMN 2.0 and prototype a solution with AI tools | PO3, PO5 |
| CO5 | Build and release a working product with an AI coding agent, verifying its output | PO3, PO5, PO8 |
| CO6 | Plan and run a project with Scrum; manage team dynamics and conflict | PO9, PO11 |
| CO7 | Communicate with clients and leadership; reflect on trends, ethics and career | PO8, PO10, PO12 |

## Assessment

There is no written exam. The project is the evidence.

| Component | Weight | Week | Evidence |
|---|---|---|---|
| Gate 1: Problem and as-is | 15% | 5 | Problem statement, user research, personas, journey map, as-is BPMN |
| Gate 2: To-be design and prototype | 20% | 8 | To-be BPMN, KPIs, user stories, Lovable prototype, user-test findings |
| Gate 3: Working product | 20% | 11 | Product built with the AI agent, reviewed and tested; sprint records; industry code review |
| Gate 4: Demo Day | 25% | 14 | Live demo to judges |
| AI usage log | 5% | ongoing | [AI usage log](templates/ai-usage-log.md), kept weekly |
| Participation | 5% | ongoing | Stream A discussions, labs, Scrum events, visit reflection |
| Individual | 10% | 13 | Viva, Git record, peer review |

Group gate marks are adjusted per student by a peer-evaluation factor (0.8–1.1).

## Repository layout

```
README.md                  this page
policies/
  ai-tools-policy.md       rules for using AI tools in the course
templates/                 files every team copies into its own project repo
  team-charter.md
  problem-canvas.md
  ai-usage-log.md
  weekly-reflection.md
docs/
  week-layout.md           how every week folder is organised
  agentic-toolchain.md     learning method and the free AI agent toolchain
weeks/
  week-01/ … week-14/      one folder per week, each with Stream A and Stream B
```

Complete weeks follow the layout in [docs/week-layout.md](docs/week-layout.md): a week overview, a Stream A session plan, a Stream B lab with setup guides for macOS, Windows and Linux, examples, experiments, homework and slides (PDF).

## Tools used in the course

All required tools are free. Facts checked against official pages on 17 December 2026; see [docs/agentic-toolchain.md](docs/agentic-toolchain.md).

| Tool | First used | Purpose | Cost |
|---|---|---|---|
| GitHub Copilot (VS Code agent mode + Copilot CLI) | Week 1 | Main AI coding agent, in the editor and the terminal | Free plan; free Copilot Student for verified students |
| Ollama + Qwen2.5-Coder + Aider | Week 1 | Offline local agent; for sensitive data and when the cloud allowance runs out | Free, open source |
| Git and GitHub | Week 1 | Version control, pull requests, code review, issues, project boards | Free |
| VS Code | Week 1 | Editor | Free |
| Python 3.10+ and Node.js 20+ | Week 1 | Examples and, later, the team product | Free |
| GitHub CLI (`gh`) | Week 2 | Issues and project boards, driven by the agent | Free |
| BPMN modeller (bpmn.io or Camunda Modeler) | Week 4 | Process models, drafted with the agent | Free |
| Lovable | Week 7 | Clickable prototypes from prompts | Free plan (5 build credits a day) |
| Google Antigravity, OpenAI Codex CLI | Optional | Compare agents | Free plans |
| Claude Code | Optional | With free OpenRouter or local Ollama models (unsupported by Anthropic; see toolchain doc), or sponsored seats | Free with limits, or paid |

Students can also use the [GitHub Student Developer Pack](https://education.github.com/pack) for free GitHub Pro and other tools.

## Policies

- [AI tools policy](policies/ai-tools-policy.md)
- Every team keeps a [team charter](templates/team-charter.md) from Week 1 and revisits it in Week 10.

## Reading list (indicative)

- Brown, *Change by Design*, revised ed., Harper Business, 2019
- Norman, *The Design of Everyday Things*, revised ed., Basic Books, 2013
- Dumas, La Rosa, Mendling and Reijers, *Fundamentals of Business Process Management*, 2nd ed., Springer, 2018
- OMG, *Business Process Model and Notation (BPMN) 2.0.2* (online)
- Schwaber and Sutherland, *The Scrum Guide*, 2020 (online, free)
- Project Management Institute, *PMBOK Guide*, 7th ed., 2021
- Lencioni, *The Five Dysfunctions of a Team*, Jossey-Bass, 2002
- Cagan, *Inspired*, 2nd ed., Wiley, 2018
- Winters, Manshreck and Wright, *Software Engineering at Google*, O'Reilly, 2020
- Chacon and Straub, *Pro Git*, 2nd ed., Apress, 2014 (free online)

---

Prepared by Orange Business Development Limited for the Department of CSE, MBSTU.
