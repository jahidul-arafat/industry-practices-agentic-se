# Week 2 setup: Linux (Ubuntu/Debian first, Fedora notes)

[← Stream B lab](../README.md) · [macOS](macos.md) · [Windows](windows.md)

You set up Git, GitHub, VS Code and Python in Week 1.
This week you add the **GitHub CLI** (`gh`), give it access to **GitHub Projects**, and make sure VS Code shows **Mermaid** diagrams.
Time needed: about 15 minutes.

Commands were checked against the official documentation in December 2026.
Each section links to its source.

## 1. Install the GitHub CLI

Source: [GitHub CLI: install on Linux](https://github.com/cli/cli/blob/trunk/docs/install_linux.md)

### Ubuntu and Debian (official repository)

Copy the whole block into a terminal. It adds GitHub's package repository and installs `gh`.

```bash
(type -p wget >/dev/null || (sudo apt update && sudo apt install wget -y)) \
	&& sudo mkdir -p -m 755 /etc/apt/keyrings \
	&& out=$(mktemp) && wget -nv -O$out https://cli.github.com/packages/githubcli-archive-keyring.gpg \
	&& cat $out | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null \
	&& sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
	&& sudo mkdir -p -m 755 /etc/apt/sources.list.d \
	&& echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null \
	&& sudo apt update \
	&& sudo apt install gh -y
```

To upgrade later:

```bash
sudo apt update
sudo apt install gh
```

**Do not** use `sudo apt install gh` *without* adding the repository first.
The Ubuntu and Debian community packages can be old; the GitHub CLI team reports that versions 2.45 and 2.46 from those packages are broken.
**Do not** install `gh` as a snap; the GitHub CLI team advises against it.

### Fedora (and other dnf systems)

Check which dnf you have:

```bash
dnf --version
```

If the first line says `dnf5` (Fedora 41 and newer), run:

```bash
sudo dnf install dnf5-plugins
sudo dnf config-manager addrepo --from-repofile=https://cli.github.com/packages/rpm/gh-cli.repo
sudo dnf install gh
```

If you have the older dnf 4, run:

```bash
sudo dnf install 'dnf-command(config-manager)'
sudo dnf config-manager --add-repo https://cli.github.com/packages/rpm/gh-cli.repo
sudo dnf install gh
```

To upgrade later: `sudo dnf update gh`.

### Check the install

```bash
gh --version
```

You should see a line such as `gh version 2.x.x (...)`.
Any version 2.40 or newer is fine.

## 2. Log in to GitHub

Source: [gh auth login manual](https://cli.github.com/manual/gh_auth_login)

```bash
gh auth login
```

Answer the questions like this:

| Question | Answer |
|---|---|
| Where do you use GitHub? | **GitHub.com** |
| Preferred protocol for Git operations? | **HTTPS** (the same as Week 1) |
| Authenticate Git with your GitHub credentials? | **Yes** |
| How would you like to authenticate? | **Login with a web browser** |

`gh` shows a one-time code, such as `ABCD-1234`.
Press Enter, paste the code in the browser page, and approve.
The token is saved in your desktop keyring.
If there is no keyring (for example on a server), `gh` saves it in a plain-text file in your home folder and tells you so.

Newer versions of `gh` use tokens that expire and renew themselves. You do not need to do anything about this.

## 3. Add the `project` scope

Source: [gh project manual](https://cli.github.com/manual/gh_project) and [gh auth refresh manual](https://cli.github.com/manual/gh_auth_refresh)

By default, `gh` cannot use GitHub Projects.
The `gh project` commands, and `gh issue create --project`, need the `project` scope.
Add it once:

```bash
gh auth refresh -s project
```

A browser page opens again. Approve it.

## 4. Check your login and scopes

Source: [gh auth status manual](https://cli.github.com/manual/gh_auth_status)

```bash
gh auth status
```

You should see something like:

```text
github.com
  ✓ Logged in to github.com account your-username (keyring)
  - Active account: true
  - Git operations protocol: https
  - Token: gho_************************************
  - Token scopes: 'gist', 'project', 'read:org', 'repo', 'workflow'
```

The important parts are **Logged in** and **'project'** in the scopes list.
Never share or screenshot the full token.

## 5. Preview Markdown and Mermaid in VS Code

Source: [VS Code: Markdown](https://code.visualstudio.com/docs/languages/markdown) and [GitHub: creating diagrams](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)

1. Open any `.md` file in VS Code.
2. Press **Ctrl+Shift+V** to open the preview.
3. Press **Ctrl+K** then **V** to open the preview next to the editor.
4. Open [`stakeholder-map.md`](../examples/stakeholder-map.md) from the examples. You should see a drawn diagram, not code.

Recent VS Code versions (1.121 and later) draw Mermaid diagrams in the built-in preview.
Check your version in **Help > About**.
If your version is older, update VS Code with your package manager (for example `sudo apt update && sudo apt install code`).
If you cannot update, install the older **Markdown Preview Mermaid Support** extension (ID `bierner.markdown-mermaid`) from the Extensions view (Ctrl+Shift+X).
It is deprecated in new VS Code versions, so do not install it if your preview already shows diagrams.

GitHub draws Mermaid blocks automatically in Markdown files, issues and pull requests.
The VS Code preview does not support every GitHub feature, so always check the final view on GitHub.

## 6. Run the setup check

From your copy of the course repository:

```bash
bash weeks/week-02/stream-b/scripts/check-setup.sh
```

The last line should be `You are ready for the Week 2 lab.`
A `[WARN]` line is advice. A `[FAIL]` line must be fixed.

## Troubleshooting (Linux)

| Problem | What to do |
|---|---|
| `E: Unable to locate package gh` | The repository was not added. Run the whole Ubuntu/Debian block again and read any error it prints. |
| `NO_PUBKEY` or `The following signatures couldn't be verified` | The keyring download failed. Run the block again; check that `/etc/apt/keyrings/githubcli-archive-keyring.gpg` exists and is not empty. |
| `gh --version` shows 2.45 or 2.46 | You have the broken community package. Run `sudo apt remove gh`, then the official block in step 1. |
| `snap` version of `gh` cannot open the browser or keyring | Remove it with `sudo snap remove gh` and use the official package. |
| `dnf config-manager: command not found` or unknown option | You used the dnf 4 commands on dnf 5, or the other way round. Check `dnf --version` and use the matching block. |
| `gh auth login` does not open a browser | Copy the URL `gh` prints (`https://github.com/login/device`) into your browser and enter the code by hand. |
| `Token scopes` does not list `project` | Run `gh auth refresh -s project` and approve in the browser. |
| A `gh project` command fails with an error about missing scopes | Same fix: `gh auth refresh -s project`. |
| Organisation repo: "Resource protected by SAML enforcement" or access denied | Ask your mentor to approve the GitHub CLI app for the organisation. |
| Mermaid shows as plain code in VS Code | Update VS Code (see step 5). Make sure the block starts with three backticks and the word `mermaid`. |
| Mermaid shows an error on GitHub | Check the syntax in the [Mermaid live editor](https://mermaid.live). A missing quote or bracket is the usual cause. |
