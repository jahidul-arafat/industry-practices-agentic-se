# Course environment: one Docker image for everything

Instead of installing a dozen tools on every laptop, every student uses the **same course image**:

**`jahidularafat/agentic-se-course`** on Docker Hub: https://hub.docker.com/r/jahidularafat/agentic-se-course

It runs on Windows, macOS (Intel and Apple Silicon) and Linux. It has everything the labs need:

| In the image | Purpose |
|---|---|
| Git, Git LFS, GitHub CLI (`gh`) | Version control, pull requests, issues, project boards |
| Python 3.12, pip, pipx | Examples and scripts |
| Node.js 22, npm | Examples, the team product, agent CLIs |
| **GitHub Copilot CLI** (`copilot`) | Main AI agent in the terminal (Track 1, free) |
| **Aider** (`aider`) | Open-source agent for the local model (Track 2, free) |
| **Claude Code** (`claude`) | Optional agent (Track 4: free models via OpenRouter or Ollama; see [the guide](../docs/claude-code-free-models.md)) |
| `course-check` | Checks every tool, your logins and the local model |

The local AI model (Ollama) runs on **your own computer**, not in the container. That is much faster, because it can use your laptop's GPU or Apple chip. The container talks to it at `host.docker.internal:11434`.

## Tags: one per week

The image grows week by week. Each week has its own tag, and `latest` is always the newest week.

| Tag | Adds |
|---|---|
| `week-01` | Git, GitHub CLI, Python, Node.js, Copilot CLI, Aider, Claude Code, `course-check` |
| `week-02` | Same tools; `course-check` also checks the `gh` project scope (Week 2 labs) |
| `latest` | The newest week |

Use `latest` unless your instructor tells you otherwise.

## Three ways to use it

Pick **one**.

### Option 1. GitHub Codespaces (no install at all)

1. Open your team repository on GitHub.
2. Copy this repository's [`.devcontainer/devcontainer.json`](../.devcontainer/devcontainer.json) into your team repository's `.devcontainer/` folder and commit it.
3. Click **Code → Codespaces → Create codespace on main**.

VS Code opens in the browser, inside the course image, with GitHub Copilot ready. Personal GitHub accounts get free Codespaces hours every month, and the GitHub Student Developer Pack adds more. The local Ollama model is not available in Codespaces; use Copilot there.

### Option 2. VS Code + Dev Containers (recommended on your laptop)

1. Install **Docker Desktop** (Windows, macOS) or **Docker Engine** (Linux):
   - Windows: https://docs.docker.com/desktop/setup/install/windows-install/ (uses WSL 2)
   - macOS: https://docs.docker.com/desktop/setup/install/mac-install/
   - Linux: https://docs.docker.com/engine/install/ (then https://docs.docker.com/engine/install/linux-postinstall/ to run Docker without `sudo`)
2. Install VS Code and the **Dev Containers** extension (`ms-vscode-remote.remote-containers`).
3. Put [`.devcontainer/devcontainer.json`](../.devcontainer/devcontainer.json) in your team repository, open the folder in VS Code, and choose **Reopen in Container**.

The first start downloads the image (about 1–2 GB). After that it starts in seconds.

### Option 3. Plain Docker in a terminal

```bash
docker pull jahidularafat/agentic-se-course:latest
```

macOS / Linux, from your team repository folder:

```bash
docker run -it --rm \
  --add-host=host.docker.internal:host-gateway \
  -v "$PWD":/workspace \
  -v agentic-se-home:/home/student \
  jahidularafat/agentic-se-course:latest
```

Windows (PowerShell), from your team repository folder:

```powershell
docker run -it --rm `
  --add-host=host.docker.internal:host-gateway `
  -v "${PWD}:/workspace" `
  -v agentic-se-home:/home/student `
  jahidularafat/agentic-se-course:latest
```

- `-v "$PWD":/workspace` puts your repository inside the container. Your files stay on your laptop.
- `-v agentic-se-home:/home/student` keeps your logins (GitHub, Copilot, Aider settings) between runs.
- Or use Compose: `docker compose -f docker/docker-compose.yml run --rm course` (see [docker-compose.yml](docker-compose.yml)).

## First run inside the container

```bash
course-check                                   # see what is ready
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
gh auth login                                  # sign in to GitHub
gh auth refresh -s project                     # needed from Week 2
copilot                                        # first run asks you to sign in to GitHub Copilot
```

## The local model (Track 2)

Install Ollama **on your computer** (not in the container) and pull a model, as in the Week 1 setup guide:

```bash
ollama pull qwen2.5-coder:3b     # 8 GB laptops
ollama pull qwen2.5-coder:7b     # 16 GB laptops
```

Then, inside the container:

```bash
aider --model ollama_chat/qwen2.5-coder:3b
```

No Ollama on your computer? Run it as a container instead (CPU only, slower):

```bash
docker compose -f docker/docker-compose.yml --profile local-model up -d
docker compose -f docker/docker-compose.yml exec ollama ollama pull qwen2.5-coder:3b
```

and start the course container with `OLLAMA_API_BASE=http://ollama:11434`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Cannot connect to the Docker daemon` | Start Docker Desktop (Windows/macOS) or `sudo systemctl start docker` (Linux) |
| `course-check` says Ollama is not reachable | Start Ollama on your computer; on Linux keep the `--add-host=host.docker.internal:host-gateway` flag |
| Files created in the container belong to `root` on Linux | You ran as root; use the image's default `student` user (do not add `--user root`) |
| Windows: very slow file access | Keep your repository inside WSL 2 (for example `\\wsl$\Ubuntu\home\you\team-repo`) |
| Logins lost after each run | Keep the `-v agentic-se-home:/home/student` volume |

## For instructors: updating the image each week

The Dockerfile is [`docker/Dockerfile`](Dockerfile). For each new week, add what the labs need, rebuild for both chip types, and push the week tag and `latest`:

```bash
docker buildx build --platform linux/amd64,linux/arm64 -f docker/Dockerfile \
  --build-arg COURSE_WEEK=week-03 \
  -t jahidularafat/agentic-se-course:week-03 \
  -t jahidularafat/agentic-se-course:latest --push .
```

Then add a row to the tag table above. Old week tags stay available, so a class can always pin a week.
