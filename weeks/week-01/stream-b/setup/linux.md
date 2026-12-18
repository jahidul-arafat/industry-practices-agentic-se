# Setup guide: Linux

[← Stream B lab](../README.md) · [macOS](macos.md) · [Windows](windows.md)

**Start with Path A, the course image.** It is the easiest way: one download gives you every tool. Path B (native install) is the alternative.

This guide is written for **Ubuntu 22.04 / 24.04 and Debian 12**.
Notes for **Fedora** are given where the commands differ.
Open a terminal and copy each command. You will need your password for `sudo`.

By the end of either path you will have:

| Tool | Minimum version | Why |
|---|---|---|
| GitHub account | - | Where your team's work lives |
| Git | 2.28 | Version control |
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
| **Path A: the course image (easiest, recommended)** | Docker Engine and Ollama (or nothing, with Codespaces) | Everyone. Every student gets the same, ready-made toolchain. |
| Path B: native install (Steps 1 to 9) | Git, Python, Node.js, VS Code, Copilot CLI, Aider, Ollama, one by one | Students who cannot run Docker, or want to learn each tool |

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

Install **Docker Engine** for your distribution: <https://docs.docker.com/engine/install/>.
Then follow the post-install steps so you can run Docker without `sudo`: <https://docs.docker.com/engine/install/linux-postinstall/>.
Check: `docker --version` and `docker run --rm hello-world`.

### A3. Start the course environment (pick one)

1. **GitHub Codespaces (nothing to install).** Copy [`.devcontainer/devcontainer.json`](../../../../.devcontainer/devcontainer.json) into your team repository's `.devcontainer/` folder and commit it. On GitHub, click **Code → Codespaces → Create codespace on main**. The local model is not available in Codespaces, so use Copilot there.
2. **VS Code + Dev Containers (recommended on a laptop).** Install VS Code ([Step 5](#step-5-install-vs-code)) and the **Dev Containers** extension (`ms-vscode-remote.remote-containers`). Put the same `devcontainer.json` in your team repository, open the folder, and choose **Reopen in Container**. Copilot is preinstalled there.
3. **Plain Docker in a terminal.** From your team repository folder. No team repository yet? Any empty folder works for now:

```bash
docker run -it --rm \
  --add-host=host.docker.internal:host-gateway \
  -v "$PWD":/workspace \
  -v agentic-se-home:/home/student \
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
In `copilot`, type `/login` and follow the steps. In VS Code, sign in to Copilot as in [Track 1, step 2](#72-copilot-in-vs-code-agent-mode).

### A5. The local model runs on your computer, not in the container

Install Ollama on **this computer** and pull a model: do [Track 2](#step-8-track-2-a-local-model-with-ollama-and-aider-offline-agent) steps 1 to 3 below.
Skip step 4: Aider is already in the image. The container reaches Ollama at `host.docker.internal:11434`.

**Linux only.** By default Ollama listens only on `127.0.0.1`, which a container cannot reach. Choose one:

- Simplest: start the container with `--network host -e OLLAMA_API_BASE=http://127.0.0.1:11434` instead of the `--add-host` flag.
- Or make Ollama listen for containers: in Track 2 step 3, also add `Environment="OLLAMA_HOST=0.0.0.0:11434"` to the service override. Only do this on a trusted network, because other computers on it can then reach your model.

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

## Step 2. Install Git, Python and basic tools

**Ubuntu / Debian:**

```bash
sudo apt update
sudo apt install -y git curl python3 python3-venv python3-pip
```

**Fedora:**

```bash
sudo dnf install -y git curl python3
```

Fedora already includes Python 3. The command above makes sure it is there.

Check:

```bash
git --version
python3 --version
```

You should see Git 2.28 or newer and Python 3.10 or newer.
Ubuntu 24.04 ships Python 3.12. Ubuntu 22.04 ships Python 3.10. Both are fine.
If your Ubuntu is older than 22.04, ask your mentor.

Official pages: [Git on Linux](https://git-scm.com/install/linux), [Python on Fedora](https://developer.fedoraproject.org/tech/languages/python/python-installation.html), [Ubuntu python3 package](https://packages.ubuntu.com/noble/python3).

## Step 3. Install Node.js

**Do not** use `sudo apt install nodejs` on Ubuntu 24.04. It installs Node.js 18, which is too old for this course.
Use **nvm** (recommended, works on every distribution) or **NodeSource**.

### Option 1: nvm (recommended)

nvm installs Node.js in your home folder. You do not need `sudo`.

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
```

Close the terminal and open a new one. Then:

```bash
nvm install --lts
node --version
npm --version
```

You should see Node.js 20 or newer.

Official page: [nvm-sh/nvm](https://github.com/nvm-sh/nvm). Check it for the latest version number.

### Option 2: NodeSource packages (system-wide)

Use this if you prefer `apt` or `dnf` to manage Node.js.

**Ubuntu / Debian:**

```bash
curl -fsSL https://deb.nodesource.com/setup_lts.x -o nodesource_setup.sh
sudo -E bash nodesource_setup.sh
sudo apt install -y nodejs
node --version
```

**Fedora:**

```bash
curl -fsSL https://rpm.nodesource.com/setup_lts.x -o nodesource_setup.sh
sudo bash nodesource_setup.sh
sudo dnf install -y nodejs
node --version
```

Read the downloaded script before you run it with `sudo`. This is good practice for any script from the internet.

Official page: [NodeSource distributions](https://github.com/nodesource/distributions).

**Fedora note:** Fedora's own `sudo dnf install nodejs` may also give a recent enough version.
Run `node --version` afterwards. If it is below 20, remove it and use nvm.

## Step 4. Configure Git

Use your real name and the email address on your GitHub account.

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global core.autocrlf input
```

Check:

```bash
git config --global --list
```

Notes:
- `init.defaultBranch main` makes new repositories start on `main`.
- `core.autocrlf input` stops Windows line endings from entering your commits. Your Windows teammates use `true`.
- If you want to keep your email private, use the `noreply` address shown in GitHub **Settings → Emails**.

Official pages: [First-time Git setup](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup) and [Line endings](https://docs.github.com/en/get-started/git-basics/configuring-git-to-handle-line-endings).

## Step 5. Install VS Code

**Ubuntu / Debian (simplest):**
1. Download the `.deb` file from <https://code.visualstudio.com/download>.
2. Install it. Use the real file name:

   ```bash
   sudo apt install ./code_*.deb
   ```

   This also adds Microsoft's package repository, so `sudo apt upgrade` keeps VS Code up to date.

**Fedora:**
1. Download the `.rpm` file from <https://code.visualstudio.com/download>.
2. Install it:

   ```bash
   sudo dnf install ./code-*.rpm
   ```

   The official page also shows how to add Microsoft's repository so that `dnf` updates VS Code.

Check:

```bash
code --version
```

Install these extensions (or open the team repository and accept the recommended ones):

```bash
code --install-extension ms-python.python
code --install-extension dbaeumer.vscode-eslint
code --install-extension esbenp.prettier-vscode
code --install-extension eamodio.gitlens
code --install-extension davidanson.vscode-markdownlint
code --install-extension github.vscode-pull-request-github
```

Official page: [VS Code on Linux](https://code.visualstudio.com/docs/setup/linux).

## Step 6. Sign in to GitHub from Git

Choose **one** option. On Linux, Option B (SSH) is usually the quickest.

### Option A: HTTPS with Git Credential Manager

1. Download the latest `.deb` from <https://github.com/git-ecosystem/git-credential-manager/releases/latest>.
2. Install and configure it. Use the real file name:

   ```bash
   sudo dpkg -i ./gcm-linux*.deb
   git-credential-manager configure
   ```

3. On Linux, Git Credential Manager also needs a place to store your credentials.
   On a normal desktop (Ubuntu, Fedora Workstation) use the system keyring:

   ```bash
   git config --global credential.credentialStore secretservice
   ```

   See the [credential stores page](https://github.com/git-ecosystem/git-credential-manager/blob/main/docs/credstores.md) for other choices.

The first time you clone a private repository or push, a browser window opens.
Sign in to GitHub and allow access.

On Fedora, or if you do not want the `.deb`, the install page lists other methods.

Official pages: [Install Git Credential Manager](https://github.com/git-ecosystem/git-credential-manager/blob/main/docs/install.md) and [Caching your GitHub credentials in Git](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git).

### Option B: SSH key

1. Create a key. Use your GitHub email. Press Enter to accept the default file, then type a passphrase.

   ```bash
   ssh-keygen -t ecdsa -b 384 -C "you@example.com"
   ```

2. Start the agent and add the key:

   ```bash
   eval "$(ssh-agent -s)"
   ssh-add ~/.ssh/id_ecdsa
   ```

3. Show the public key, copy all of it, and add it on GitHub: **Settings → SSH and GPG keys → New SSH key**.

   ```bash
   cat ~/.ssh/id_ecdsa.pub
   ```

4. Test the connection:

   ```bash
   ssh -T git@github.com
   ```

   The first time, check the fingerprint and type `yes`.
   You should see: `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`

Official pages: [Generating a new SSH key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent) and [Testing your SSH connection](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection).
GitHub's page may show a different key type in future. Follow the page.

## Step 7. Track 1: GitHub Copilot (cloud agent)

GitHub Copilot is the main AI agent in this course. It works in VS Code (agent mode) and in the terminal (Copilot CLI).
It is free. Copilot Free needs no credit card. Verified students get **Copilot Student** free through GitHub Education.

### 7.1 Turn on Copilot for your GitHub account

1. If your GitHub Education application from Step 1 is approved, activate Copilot Student:
   - Go to <https://github.com/settings/education/benefits>.
   - Under **Free GitHub developer resources for students and teachers**, click **Learn more**.
   - Follow the prompts to activate Copilot Student.
2. If you are not approved yet, use **Copilot Free** for now. You get it when you first sign in from VS Code (next step).
   Copilot Free has monthly limits (for example 2,000 code completions a month). Switch to Copilot Student when you are approved.
3. Never pay for Copilot in this course. If GitHub shows a checkout page, stop and tell your mentor.

Official pages: [Copilot for students](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students) and [Copilot plans](https://docs.github.com/en/copilot/about-github-copilot/plans-for-github-copilot).

### 7.2 Copilot in VS Code (agent mode)

1. Open VS Code. Click **Sign In** in the title bar, or the **Accounts** icon at the bottom left, and choose **Sign in to use GitHub Copilot**.
2. Sign in with your GitHub account in the browser. Without Copilot Student, this signs you up for Copilot Free.
3. Open the Chat view (the chat icon near the top of the window).
4. In the box at the bottom of the chat, open the mode list and choose **Agent**.
5. Test it. Open any folder and type: `Explain what is in this folder.`

**Expected result.** Copilot answers in the chat. In agent mode it may ask permission before it runs a command or edits a file.
Approve commands one at a time. Never turn on auto-approve in this course.

Official page: [Set up GitHub Copilot in VS Code](https://code.visualstudio.com/docs/copilot/setup).
The VS Code screens change often. If a button has moved, follow the official page.

### 7.3 Copilot CLI (agent in the terminal)

```bash
curl -fsSL https://gh.io/copilot-install | bash
```

Copilot CLI needs the OpenSSL 3 libraries. Ubuntu 22.04 and newer, Debian 12 and current Fedora have them.
If `copilot` is not found afterwards, open a new terminal.

Start it and sign in:

```bash
copilot
```

The first time, it asks if you trust the current folder. Then type `/login` and follow the steps in the browser.
Type `/exit` (or press `Ctrl+C` twice) to leave. Check the installed version with:

```bash
copilot --version
```

Official page: [Install GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli).

## Step 8. Track 2: a local model with Ollama and Aider (offline agent)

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

### 8.1 Install Ollama

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

The script installs Ollama and starts it as a background service (`ollama.service`).
Read a script before you run it with your password. This is good practice for any script from the internet.

Check:

```bash
ollama --version
```

Official page: [Download Ollama](https://ollama.com/download).

### 8.2 Download the coding model

Use the model from the table above:

```bash
ollama pull qwen2.5-coder:3b
ollama list
```

`ollama list` should show `qwen2.5-coder:3b` (or the size you chose). Test it:

```bash
ollama run qwen2.5-coder:3b "Write a Python function that adds two numbers."
```

Official page: [qwen2.5-coder models](https://ollama.com/library/qwen2.5-coder).

### 8.3 Give the model a larger context window

Ollama's default context is 4,096 tokens. It silently drops anything longer, which breaks agent work.
Set it to 8,192:

Add the setting to the Ollama service:

```bash
sudo systemctl edit ollama.service
```

In the editor, add these two lines, then save and close:

```text
[Service]
Environment="OLLAMA_CONTEXT_LENGTH=8192"
```

Restart the service:

```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

Official page: [Ollama FAQ: context length and environment variables](https://docs.ollama.com/faq.md).

### 8.4 Install Aider (the local agent)

Aider is a terminal agent. It reads your repository, asks the local model for changes, and edits files.

```bash
curl -LsSf https://aider.chat/install.sh | sh
```

Close and reopen the terminal. Check:

```bash
aider --version
```

Tell Aider where Ollama is. Do this once:

```bash
echo 'export OLLAMA_API_BASE=http://127.0.0.1:11434' >> ~/.bashrc
source ~/.bashrc
```

Official pages: [Install Aider](https://aider.chat/docs/install.html) and [Aider with Ollama](https://aider.chat/docs/llms/ollama.html).

### 8.5 First run

Aider works inside a Git repository. Try it in your team repository after Experiment 3, on a branch:

```bash
aider --model ollama_chat/qwen2.5-coder:3b --no-auto-commits
```

- `ollama_chat/` is the prefix Aider recommends for Ollama models.
- `--no-auto-commits` stops Aider from committing for you. You read the change with `git diff` and commit it yourself.
- Type your request, for example `Explain what hello/hello.py does.` Type `/exit` to leave.

## Step 9. Run the setup check

From the course repository folder:

```bash
bash weeks/week-01/stream-b/scripts/check-setup.sh
```

The last line should say `RESULT: PASS`.
`WARN` lines are allowed. `FAIL` lines must be fixed.
Save the output for the homework:

```bash
bash weeks/week-01/stream-b/scripts/check-setup.sh | tee my-setup-check.txt
```

---

## Troubleshooting

| Problem | What to do |
|---|---|
| `E: Unable to locate package ...` | Run `sudo apt update` first, then try again. |
| `Could not get lock /var/lib/dpkg/lock` | Another update is running. Wait a few minutes and try again. Do not delete the lock file. |
| `node --version` shows `v18.x` | You installed Ubuntu's own `nodejs` package. Run `sudo apt remove nodejs`, then use nvm (Step 3, Option 1). |
| `nvm: command not found` | Close and reopen the terminal. If it still fails, run `source ~/.bashrc`. |
| `python3 -m venv` fails with "ensurepip is not available" | Run `sudo apt install python3-venv`. |
| `code: command not found` after installing the `.deb` | Open a new terminal. Check that the install command finished without errors. |
| `Permission denied (publickey)` on push or clone | Your SSH key is not on GitHub, or the agent does not have it. Repeat Option B steps 2 to 4. |
| `sign_and_send_pubkey: signing failed: agent refused operation` | Run `ssh-add ~/.ssh/id_ecdsa` again. If it still fails, see the "Agent admitted failure to sign" section on GitHub's SSH troubleshooting pages. |
| `remote: Support for password authentication was removed` | GitHub does not accept your account password in Git. Use Option A or Option B. |
| Git Credential Manager says no credential store is set | Run the `credential.credentialStore` command in Option A step 3. |
| `copilot` says you have no Copilot access | Sign in to VS Code with GitHub first (Track 1, step 2) to start Copilot Free. Or finish Copilot Student activation. |
| Copilot says you reached your monthly limit | Use Track 2 (local model) until the next month, or until Copilot Student is approved. |
| `ollama pull` is very slow or stops | Run it again: it continues where it stopped. Use a faster network at home. |
| `ollama run` is very slow | Use a smaller model (`qwen2.5-coder:1.5b`). Close the browser and other large programs. |
| The setup check says `ollama server not running` | Open the Ollama app, or run `sudo systemctl start ollama`. Then run the check again. |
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

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Check with `claude --version`. Official page: [Claude Code setup](https://code.claude.com/docs/en/setup).

**Route A: Ollama on your laptop (unlimited, but heavy).**

```bash
ollama launch claude
```

Claude Code needs a context window of 64k tokens or more. That is too heavy for most 8 GB laptops, and slow on 16 GB.
Official page: [Ollama: Claude Code](https://docs.ollama.com/integrations/claude-code).

**Route B: OpenRouter free models (50 requests a day).**

1. Create a free account at <https://openrouter.ai> and create an API key. Do not buy credits for this course.
2. Choose a free model. Free model ids end in `:free`.
3. Put the settings in your **personal** Claude settings file, `~/.claude/settings.json`, never in a project file:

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
