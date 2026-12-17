# Course image for "Industry Practices in Agentic Software Engineering".
# One environment for every student: no per-laptop setup beyond Docker (or GitHub Codespaces).
# Built for linux/amd64 and linux/arm64 and published as jahidularafat/agentic-se-course.
#
# Build (multi-arch, from the repo root):
#   docker buildx build --platform linux/amd64,linux/arm64 -f docker/Dockerfile \
#     -t jahidularafat/agentic-se-course:week-02 -t jahidularafat/agentic-se-course:latest --push .

FROM ubuntu:24.04

ARG COURSE_WEEK=week-02
ARG NODE_MAJOR=22
ARG USERNAME=student

LABEL org.opencontainers.image.title="agentic-se-course" \
      org.opencontainers.image.description="Toolchain for Industry Practices in Agentic Software Engineering (MBSTU CSE, with Orangebd): Git, GitHub CLI, Python, Node.js, GitHub Copilot CLI, Aider, Claude Code" \
      org.opencontainers.image.source="https://github.com/thinking-automata/industry-practices-agentic-se" \
      org.opencontainers.image.version="${COURSE_WEEK}"

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    TZ=Asia/Dhaka \
    COURSE_WEEK=${COURSE_WEEK} \
    # The local model runs in Ollama on the student's own computer (fastest, uses its GPU/Apple chip).
    # Containers reach it through host.docker.internal. docker-compose.yml can run Ollama as a container instead.
    OLLAMA_API_BASE=http://host.docker.internal:11434 \
    OLLAMA_HOST=http://host.docker.internal:11434

# Base tools, Python, and the GitHub CLI apt repository (official instructions: https://github.com/cli/cli/blob/trunk/docs/install_linux.md)
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl wget gnupg git git-lfs openssh-client less nano vim-tiny jq unzip zip \
      python3 python3-pip python3-venv python3-markdown pipx build-essential sudo tzdata locales bash-completion \
 && mkdir -p -m 755 /etc/apt/keyrings \
 && wget -nv -O /etc/apt/keyrings/githubcli-archive-keyring.gpg https://cli.github.com/packages/githubcli-archive-keyring.gpg \
 && chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" > /etc/apt/sources.list.d/github-cli.list \
 && curl -fsSL https://deb.nodesource.com/setup_${NODE_MAJOR}.x | bash - \
 && apt-get install -y --no-install-recommends gh nodejs \
 && rm -rf /var/lib/apt/lists/*

# Agent CLIs from npm (Node 22+): GitHub Copilot CLI and Claude Code
RUN npm install -g @github/copilot @anthropic-ai/claude-code \
 && npm cache clean --force

# Non-root student user (uid 1000 matches most host users, so mounted files keep the right owner)
RUN (userdel -r ubuntu 2>/dev/null || true) \
 && useradd -m -u 1000 -s /bin/bash ${USERNAME} \
 && echo "${USERNAME} ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
 && chmod 0440 /etc/sudoers.d/${USERNAME}

USER ${USERNAME}
ENV PATH="/home/${USERNAME}/.local/bin:${PATH}"

# Aider (open-source terminal agent for the local Ollama model), installed with pipx in the student's home
RUN pipx install aider-chat \
 && git config --global init.defaultBranch main \
 && git config --global pull.rebase false

# The whole course: materials, exercises, homework, templates, slides, datasets, practice sets and figures (weekly quizzes are private: course LMS).
# Read-only copy at /course; students work in /workspace (their own repository, mounted from the laptop).
USER root
COPY . /course
COPY docker/course-check /usr/local/bin/course-check
COPY docker/motd.txt /etc/motd-course
RUN chmod 0755 /usr/local/bin/course-check \
 && printf '#!/bin/sh\nexec python3 /course/portal/server.py "$@"\n' > /usr/local/bin/course-portal \
 && chmod 0755 /usr/local/bin/course-portal \
 && chmod -R a+rX /course \
 && mkdir -p /workspace && chown ${USERNAME}:${USERNAME} /workspace \
 && echo 'cat /etc/motd-course 2>/dev/null' >> /etc/bash.bashrc
USER ${USERNAME}

ENV COURSE_DIR=/course \
    PORT=8080
EXPOSE 8080

WORKDIR /workspace
CMD ["bash", "-l"]
