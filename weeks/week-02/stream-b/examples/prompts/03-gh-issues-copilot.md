# Prompt 03: labels and issues with Copilot CLI (Track 1)

**Tool:** GitHub Copilot CLI (`copilot`), started inside a clone of your **practice** repo.
**Data sent to the cloud:** only `findings.md` and `labels.tsv`: finding titles, labels and note IDs. **No quotes and no interview notes.**

Copy `findings.md` and `labels.tsv` from the course examples into the practice repo first.
Start the CLI in that folder:

```bash
copilot
```

Paste this prompt (replace OWNER/REPO):

```text
Read @labels.tsv and @findings.md.
Using the gh command line tool (not the GitHub MCP server), for the repository OWNER/REPO:
1. Create every label in labels.tsv with gh label create, using --force.
2. Create one issue per finding with gh issue create, with the title, labels and body given.
Show me each gh command and wait for my approval before you run it.
Do not run any other command. Do not push, delete or edit anything else.
At the end, list the issue URLs you created.
```

**Approve one command at a time.** When Copilot asks to run a command, read it, then choose **Yes** (once).
Never choose the option that approves the tool for the rest of the session.
Never start Copilot with `--allow-all-tools`, `--allow-all` or `--yolo`.

**Explain-back prompt** (after the run):

```text
Explain, in plain English, what each gh command you ran did, and what would happen if I ran them all again.
```

Then compare with the dry run of the course script:

```bash
bash bootstrap_issues.sh --repo OWNER/REPO --dry-run
```

Are the agent's commands the same? Which flags differ? Which version is safer to run twice? Why?
