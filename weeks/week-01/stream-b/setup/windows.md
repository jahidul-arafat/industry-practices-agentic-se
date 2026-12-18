# Setup guide: Windows

[← Stream B lab](../README.md) · [macOS](macos.md) · [Linux](linux.md)

**Start with Path A, the course image.** It is the easiest way: one download gives you every tool. Path B (native install) is the alternative.

For Path B, follow the steps in order. This guide uses **winget**, the Windows package manager.
winget comes with Windows 11 and modern Windows 10 (version 1809 or later), as part of **App Installer**.

Run the commands in **PowerShell** or **Windows Terminal**.
You do not need administrator rights for most steps. If winget asks for permission, click **Yes**.

By the end of either path you will have:

| Tool | Minimum version | Why |
|---|---|---|
| GitHub account | - | Where your team's work lives |
| Git (with Git Credential Manager) | 2.28 | Version control |
| VS Code | recent | Editor |
| Python | 3.10 | Small examples; later, the product |
| Node.js (with npm) | 20 (LTS) | Small examples; later, the product |
| GitHub Copilot (VS Code agent mode + Copilot CLI) | - | Track 1: the main AI agent (free) |
| Ollama + `qwen2.5-coder` + Aider | - | Track 2: the local, offline AI agent (free) |

The commands were checked against the official pages linked in each step (December 2026).
If a page shows a newer command, follow the page.

---

## Choose your path

| Path | What you install on this computer | Best for |
|---|---|---|
| **Path A: the course image (easiest, recommended)** | Docker Desktop (with WSL 2) and Ollama (or nothing, with Codespaces) | Everyone. Every student gets the same, ready-made toolchain. |
| Path B: native install (Steps 1 to 10) | Git, Python, Node.js, VS Code, Copilot CLI, Aider, Ollama, one by one | Students who cannot run Docker, or want to learn each tool |

In both paths, **agents do the labour**: you set up the agents once, and from then on they write, explain and fix.
Your job is to brainstorm with them, understand what they produced, explain it, and decide what to keep.

---

## Path A: use the course image

The course image (`jahidularafat/agentic-se-course`) already contains Git, the GitHub CLI, Python, Node.js, Copilot CLI, Aider, Claude Code and a `course-check` command.
The whole course, including every exercise file and dataset, is inside it at `/course`.
Full details: [course image guide](../../../../docker/README.md).

### A1. GitHub account

Do [Step 1](#step-1-create-a-github-account-and-apply-for-the-student-developer-pack) below: a GitHub account and the Student Developer Pack.

### A2. Install Docker

Install **Docker Desktop for Windows** with the WSL 2 backend: <https://docs.docker.com/desktop/setup/install/windows-install/>.
Restart when asked, open Docker Desktop once, and wait until it says it is running. Check in PowerShell: `docker --version`.
For speed, keep your team repository inside WSL 2 (see the [course image guide](../../../../docker/details.md#troubleshooting)).

### A3. Start the course environment (pick one)

1. **GitHub Codespaces (nothing to install).** Copy [`.devcontainer/devcontainer.json`](../../../../.devcontainer/devcontainer.json) into your team repository's `.devcontainer/` folder and commit it. On GitHub, click **Code → Codespaces → Create codespace on main**. The local model is not available in Codespaces, so use Copilot there.
2. **VS Code + Dev Containers (recommended on a laptop).** Install VS Code ([Step 6](#step-6-install-vs-code)) and the **Dev Containers** extension (`ms-vscode-remote.remote-containers`). Put the same `devcontainer.json` in your team repository, open the folder, and choose **Reopen in Container**. Copilot is preinstalled there.
3. **Plain Docker in a terminal.** From your team repository folder. No team repository yet? Any empty folder works for now:

```powershell
docker run -it --rm `
  --add-host=host.docker.internal:host-gateway `
  -v "${PWD}:/workspace" `
  -v agentic-se-home:/home/student `
  jahidularafat/agentic-se-course:latest
```

The first start downloads about 1 to 2 GB. After that it starts in seconds.

### A4. Sign in, inside the container

```bash
course-check
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
gh auth login
copilot
```

`gh auth login` signs Git and the GitHub CLI in to GitHub. Choose HTTPS and answer yes to authenticating Git.
In `copilot`, type `/login` and follow the steps. In VS Code, sign in to Copilot as in [Track 1, step 2](#82-copilot-in-vs-code-agent-mode).

### A5. The local model runs on your computer, not in the container

Install Ollama on **this computer** and pull a model: do [Track 2](#step-9-track-2-a-local-model-with-ollama-and-aider-offline-agent) steps 1 to 3 below.
Skip step 4: Aider is already in the image. The container reaches Ollama at `host.docker.internal:11434`.

### A6. Run the setup check inside the container

```bash
bash /course/weeks/week-01/stream-b/scripts/check-setup.sh
```

The last line must say `RESULT: PASS`. Inside the container, `ollama` shows `on host`, and `code` shows `WARN`. Both are fine.
Path A is now complete. Go to the [experiments](../experiments.md).

---

## Path B: native install

## Step 1. Create a GitHub account and apply for the Student Developer Pack

1. Go to <https://github.com/signup> and create a free account.
   Choose a professional username. You will use it for years, for example `rahim-hasan`.
2. Turn on two-factor authentication: **Settings → Password and authentication**.
3. Apply for the GitHub Student Developer Pack at <https://education.github.com/pack>.
   - You need proof that you are a student: a student ID card with a current date, or an enrolment letter.
   - Add your university email to your GitHub account if you have one. It can make approval faster.
   - Approval can take a few days. You can do all the other steps while you wait.

Official help: [Apply to GitHub Education as a student](https://docs.github.com/en/education/explore-the-benefits-of-teaching-and-learning-with-github-education/github-education-for-students/apply-to-github-education-as-a-student).

## Step 2. Check that winget works

```powershell
winget --version
```

You should see a version such as `v1.9.x` or newer.
If you see "not recognized", install **App Installer** from the Microsoft Store (<https://apps.microsoft.com/detail/9nblggh4nns1>), then open a new PowerShell window.

Official page: [Use WinGet to install and manage applications](https://learn.microsoft.com/en-us/windows/package-manager/winget/).

## Step 3. Install Git

```powershell
winget install --id Git.Git -e --source winget
```

Git for Windows includes **Git Bash** and **Git Credential Manager**.
Accept the default options if an installer window appears.

Close PowerShell and open a new window. Then check:

```powershell
git --version
```

You should see `git version 2.x` (2.28 or newer).

Note: the Git website says the winget package is not maintained by the Git for Windows project.
If winget fails, download the installer from <https://git-scm.com/install/windows> instead.

## Step 4. Install Python and Node.js

```powershell
winget install -e --id Python.Python.3.13
winget install -e --id OpenJS.NodeJS.LTS
```

Close PowerShell and open a new window. Then check:

```powershell
python --version
py --version
node --version
npm --version
```

You should see Python 3.10 or newer, and Node.js 20 or newer.

Notes:
- On Windows the command is `python` or `py`, not `python3`.
- If `python` opens the Microsoft Store, turn off the store shortcut: **Settings → Apps → Advanced app settings → App execution aliases**, and switch off `python.exe` and `python3.exe`. Then open a new window.
- If `npm` gives an error about running scripts, see Troubleshooting below.

Official pages: [Python on Windows](https://docs.python.org/3/using/windows.html), [Python for beginners on Windows](https://learn.microsoft.com/en-us/windows/python/beginners), [Node.js downloads](https://nodejs.org/en/download).

## Step 5. Configure Git

Use your real name and the email address on your GitHub account.

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global core.autocrlf true
```

Check:

```powershell
git config --global --list
```

Notes:
- `init.defaultBranch main` makes new repositories start on `main`.
- `core.autocrlf true` converts line endings for you. Windows uses CRLF and macOS/Linux use LF. This setting keeps your commits clean for teammates on other systems.
- If you want to keep your email private, use the `noreply` address shown in GitHub **Settings → Emails**.

Official pages: [First-time Git setup](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup), [Git configuration: core.autocrlf](https://git-scm.com/book/en/v2/Customizing-Git-Git-Configuration) and [Line endings](https://docs.github.com/en/get-started/git-basics/configuring-git-to-handle-line-endings).

## Step 6. Install VS Code

```powershell
winget install -e --id Microsoft.VisualStudioCode
```

Or download the **User Installer** from <https://code.visualstudio.com/download>.
The installer adds `code` to your PATH. Close and reopen PowerShell, then check:

```powershell
code --version
```

Install these extensions (or open the team repository and accept the recommended ones):

```powershell
code --install-extension ms-python.python
code --install-extension dbaeumer.vscode-eslint
code --install-extension esbenp.prettier-vscode
code --install-extension eamodio.gitlens
code --install-extension davidanson.vscode-markdownlint
code --install-extension github.vscode-pull-request-github
```

Official page: [VS Code on Windows](https://code.visualstudio.com/docs/setup/windows).

## Step 7. Sign in to GitHub from Git

Choose **one** option. Option A is easier.

### Option A: HTTPS with Git Credential Manager (recommended)

Git Credential Manager came with Git in Step 3. There is nothing else to install.
The first time you `git clone` a private repository or `git push`, a window opens.
Sign in to GitHub in the browser and allow access. Git remembers you after that.

Official page: [Caching your GitHub credentials in Git](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git).

### Option B: SSH key

1. Open **Git Bash** and create a key. Use your GitHub email. Press Enter to accept the default file, then type a passphrase.

   ```bash
   ssh-keygen -t ecdsa -b 384 -C "you@example.com"
   ```

2. Start the Windows SSH agent. Open PowerShell **as Administrator** and run:

   ```powershell
   Get-Service -Name ssh-agent | Set-Service -StartupType Manual
   Start-Service ssh-agent
   ```

   Then, in a normal PowerShell window:

   ```powershell
   ssh-add $env:USERPROFILE\.ssh\id_ecdsa
   git config --global core.sshCommand "C:/Windows/System32/OpenSSH/ssh.exe"
   ```

   The last line makes Git use the same SSH program as the agent.

3. Copy the public key and add it on GitHub: **Settings → SSH and GPG keys → New SSH key**.

   ```powershell
   Get-Content $env:USERPROFILE\.ssh\id_ecdsa.pub | Set-Clipboard
   ```

4. Test the connection:

   ```powershell
   ssh -T git@github.com
   ```

   The first time, check the fingerprint and type `yes`.
   You should see: `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`

Official pages: [Generating a new SSH key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent) and [Testing your SSH connection](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection).
GitHub's page may show a different key type in future. Follow the page.

## Step 8. Track 1: GitHub Copilot (cloud agent)

GitHub Copilot is the main AI agent in this course. It works in VS Code (agent mode) and in the terminal (Copilot CLI).
It is free. Copilot Free needs no credit card. Verified students get **Copilot Student** free through GitHub Education.

### 8.1 Turn on Copilot for your GitHub account

1. If your GitHub Education application from Step 1 is approved, activate Copilot Student:
   - Go to <https://github.com/settings/education/benefits>.
   - Under **Free GitHub developer resources for students and teachers**, click **Learn more**.
   - Follow the prompts to activate Copilot Student.
2. If you are not approved yet, use **Copilot Free** for now. You get it when you first sign in from VS Code (next step).
   Copilot Free has monthly limits (for example 2,000 code completions a month). Switch to Copilot Student when you are approved.
3. Never pay for Copilot in this course. If GitHub shows a checkout page, stop and tell your mentor.

Official pages: [Copilot for students](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students) and [Copilot plans](https://docs.github.com/en/copilot/about-github-copilot/plans-for-github-copilot).

### 8.2 Copilot in VS Code (agent mode)

1. Open VS Code. Click **Sign In** in the title bar, or the **Accounts** icon at the bottom left, and choose **Sign in to use GitHub Copilot**.
2. Sign in with your GitHub account in the browser. Without Copilot Student, this signs you up for Copilot Free.
3. Open the Chat view (the chat icon near the top of the window).
4. In the box at the bottom of the chat, open the mode list and choose **Agent**.
5. Test it. Open any folder and type: `Explain what is in this folder.`

**Expected result.** Copilot answers in the chat. In agent mode it may ask permission before it runs a command or edits a file.
Approve commands one at a time. Never turn on auto-approve in this course.

Official page: [Set up GitHub Copilot in VS Code](https://code.visualstudio.com/docs/copilot/setup).
The VS Code screens change often. If a button has moved, follow the official page.

### 8.3 Copilot CLI (agent in the terminal)

```powershell
winget install GitHub.Copilot
```

Open a new terminal window after the install.

Start it and sign in:

```powershell
copilot
```

The first time, it asks if you trust the current folder. Then type `/login` and follow the steps in the browser.
Type `/exit` (or press `Ctrl+C` twice) to leave. Check the installed version with:

```powershell
copilot --version
```

Official page: [Install GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli).

## Step 9. Track 2: a local model with Ollama and Aider (offline agent)

Track 2 runs a small coding model on your own laptop. It has no limits, works offline, and your data never leaves the laptop.
Use it for anything sensitive, such as interview notes. It is weaker than Copilot. Comparing the two is part of the course.

**Which model?** Check your laptop's memory (RAM) first.

| Laptop memory | Model | Download size |
|---|---|---|
| 8 GB | `qwen2.5-coder:3b` | 1.9 GB |
| 16 GB or more | `qwen2.5-coder:7b` | 4.7 GB |
| Very old or slow laptop | `qwen2.5-coder:1.5b` | 1.0 GB |

A graphics card (GPU) is not needed. Without one, Ollama uses the processor. It is slower but works.
Download the model at home or on a fast network, not in the lab.

### 9.1 Install Ollama

```powershell
irm https://ollama.com/install.ps1 | iex
```

Or download **OllamaSetup.exe** from <https://ollama.com/download> and run it.
Ollama runs in the system tray and starts the Ollama server.

Check:

```powershell
ollama --version
```

Official page: [Download Ollama](https://ollama.com/download).

### 9.2 Download the coding model

Use the model from the table above:

```powershell
ollama pull qwen2.5-coder:3b
ollama list
```

`ollama list` should show `qwen2.5-coder:3b` (or the size you chose). Test it:

```powershell
ollama run qwen2.5-coder:3b "Write a Python function that adds two numbers."
```

Official page: [qwen2.5-coder models](https://ollama.com/library/qwen2.5-coder).

### 9.3 Give the model a larger context window

Ollama's default context is 4,096 tokens. It silently drops anything longer, which breaks agent work.
Set it to 8,192:

Set a user environment variable, then quit Ollama from the system tray and start it again:

```powershell
setx OLLAMA_CONTEXT_LENGTH 8192
```

You can also set it in **Settings → System → About → Advanced system settings → Environment Variables**.

Official page: [Ollama FAQ: context length and environment variables](https://docs.ollama.com/faq.md).

### 9.4 Install Aider (the local agent)

Aider is a terminal agent. It reads your repository, asks the local model for changes, and edits files.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://aider.chat/install.ps1 | iex"
```

Close and reopen the terminal. Check:

```powershell
aider --version
```

Tell Aider where Ollama is. Do this once:

```powershell
setx OLLAMA_API_BASE http://127.0.0.1:11434
```

Open a new terminal window after `setx`.

Official pages: [Install Aider](https://aider.chat/docs/install.html) and [Aider with Ollama](https://aider.chat/docs/llms/ollama.html).

### 9.5 First run

Aider works inside a Git repository. Try it in your team repository after Experiment 3, on a branch:

```powershell
aider --model ollama_chat/qwen2.5-coder:3b --no-auto-commits
```

- `ollama_chat/` is the prefix Aider recommends for Ollama models.
- `--no-auto-commits` stops Aider from committing for you. You read the change with `git diff` and commit it yourself.
- Type your request, for example `Explain what hello/hello.py does.` Type `/exit` to leave.

## Step 10. Run the setup check

Open PowerShell in the course repository folder and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\weeks\week-01\stream-b\scripts\check-setup.ps1
```

`-ExecutionPolicy Bypass` lets this one script run without changing your system settings.
The last line should say `RESULT: PASS`.
`WARN` lines are allowed. `FAIL` lines must be fixed.
Save the output for the homework:

```powershell
powershell -ExecutionPolicy Bypass -File .\weeks\week-01\stream-b\scripts\check-setup.ps1 | Tee-Object my-setup-check.txt
```

You can also run the macOS/Linux script from **Git Bash**: `bash weeks/week-01/stream-b/scripts/check-setup.sh`.
Use the PowerShell one for your homework.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| `winget` is not recognized | Install **App Installer** from the Microsoft Store (Step 2). On a new computer, sign in once and wait a few minutes. |
| A tool is installed but "not recognized" | Close **all** PowerShell and Terminal windows and open a new one. A new tab is not always enough. If it still fails, sign out of Windows and back in. |
| `python` opens the Microsoft Store | Turn off the `python.exe` and `python3.exe` aliases (Step 4 notes). The setup check reports this as `store stub`. |
| `npm : File ... npm.ps1 cannot be loaded because running scripts is disabled` | Run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. Answer `Y`. This allows signed and local scripts for your user only. |
| `check-setup.ps1 cannot be loaded` | Use the full command in Step 10, which includes `-ExecutionPolicy Bypass`. |
| `warning: LF will be replaced by CRLF` | This is normal with `core.autocrlf true`. It is a warning, not an error. |
| `Permission denied (publickey)` on push or clone | Your SSH key is not on GitHub, or the agent is not running. Repeat Option B steps 2 to 4. Or switch to Option A and use the HTTPS clone URL. |
| `remote: Support for password authentication was removed` | GitHub does not accept your account password in Git. Use Option A or Option B. |
| Antivirus blocks an installer | Download the installer from the official site linked in that step. Ask your mentor before turning any protection off. |
| University network blocks downloads | Try a mobile hotspot, or ask the lab staff. Bring a USB drive with the installers if needed. |
| `copilot` says you have no Copilot access | Sign in to VS Code with GitHub first (Track 1, step 2) to start Copilot Free. Or finish Copilot Student activation. |
| Copilot says you reached your monthly limit | Use Track 2 (local model) until the next month, or until Copilot Student is approved. |
| `ollama pull` is very slow or stops | Run it again: it continues where it stopped. Use a faster network at home. |
| `ollama run` is very slow | Use a smaller model (`qwen2.5-coder:1.5b`). Close the browser and other large programs. |
| The setup check says `ollama server not running` | Open the Ollama app from the Start menu. Then run the check again. |
| Aider says it cannot connect to the model | Check `OLLAMA_API_BASE` is set (open a new terminal), and that `ollama list` works. |
| Aider gives strange or cut-off answers | The context window is too small. Repeat Track 2 step 3 and restart Ollama. |

Still stuck? Post the exact error message and the output of the setup check as a Question in **Discussions** in the LMS (your mentor and teachers see it there), and tell your mentor.

---

## Appendix: Track 4 (optional): Claude Code with free models

> **Optional and unsupported.** Do this only after Tracks 1 and 2 work. No lab depends on it.
> Anthropic says Claude Code does not support routing to non-Claude models through a gateway.
> OpenRouter says Claude Code may not work correctly with other providers.
> Use Track 4 to explore and compare agents, not for team work you depend on.

Claude Code normally needs a paid Claude plan. It can instead use a provider that offers an Anthropic-compatible endpoint.
Two free routes exist.
The course has a full step-by-step guide: [Claude Code with free models](../../../../docs/claude-code-free-models.md). Below is the short version.

**Install Claude Code** (official installer):

```powershell
irm https://claude.ai/install.ps1 | iex
```

Or `winget install Anthropic.ClaudeCode`.

Check with `claude --version`. Official page: [Claude Code setup](https://code.claude.com/docs/en/setup).

**Route A: Ollama on your laptop (unlimited, but heavy).**

```powershell
ollama launch claude
```

Claude Code needs a context window of 64k tokens or more. That is too heavy for most 8 GB laptops, and slow on 16 GB.
Official page: [Ollama: Claude Code](https://docs.ollama.com/integrations/claude-code).

**Route B: OpenRouter free models (50 requests a day).**

1. Create a free account at <https://openrouter.ai> and create an API key. Do not buy credits for this course.
2. Choose a free model. Free model ids end in `:free`.
3. Put the settings in your **personal** Claude settings file, `%USERPROFILE%\.claude\settings.json`, never in a project file:

   ```json
   {
     "env": {
       "ANTHROPIC_BASE_URL": "https://openrouter.ai/api",
       "ANTHROPIC_AUTH_TOKEN": "<your OpenRouter key>",
       "ANTHROPIC_API_KEY": "",
       "ANTHROPIC_MODEL": "<free model id ending in :free>"
     }
   }
   ```

4. Start `claude` and type `/status` to check the settings.

One agent task uses several requests, so 50 a day runs out fast.
Never commit this file, and never paste the key into a chat or a document.
Official pages: [OpenRouter: Claude Code](https://openrouter.ai/docs/guides/claude-code), [OpenRouter limits](https://openrouter.ai/docs/api-reference/limits), [Claude Code LLM gateway](https://code.claude.com/docs/en/llm-gateway).
