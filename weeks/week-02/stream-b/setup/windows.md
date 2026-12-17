# Week 2 setup: Windows

[← Stream B lab](../README.md) · [macOS](macos.md) · [Linux](linux.md)

You set up Git, GitHub, VS Code and Python in Week 1.
This week you add the **GitHub CLI** (`gh`), give it access to **GitHub Projects**, and make sure VS Code shows **Mermaid** diagrams.
Time needed: about 15 minutes.

Commands were checked against the official documentation in December 2026.
Each section links to its source.
Use **Windows Terminal** or **PowerShell**. Commands also work in Git Bash unless stated.

## 1. Install the GitHub CLI

Source: [GitHub CLI: install on Windows](https://github.com/cli/cli/blob/trunk/docs/install_windows.md)

WinGet comes with Windows 10 (recent updates) and Windows 11. Run:

```powershell
winget install --id GitHub.cli --source winget
```

**Close the terminal window and open a new one.**
The installer changes your PATH, and only a new window sees the change.
In Windows Terminal a new *tab* is not enough; open a new *window*.

Check that it worked:

```powershell
gh --version
```

You should see a line such as `gh version 2.x.x (...)`.
Any version 2.40 or newer is fine.

To upgrade later:

```powershell
winget upgrade --id GitHub.cli --source winget
```

**No WinGet?** Download the `.msi` installer for your system (usually `amd64`) from the [GitHub CLI releases page](https://github.com/cli/cli/releases/latest) and run it.

## 2. Log in to GitHub

Source: [gh auth login manual](https://cli.github.com/manual/gh_auth_login)

```powershell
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
The token is saved in the Windows Credential Manager.

Newer versions of `gh` use tokens that expire and renew themselves. You do not need to do anything about this.

## 3. Add the `project` scope

Source: [gh project manual](https://cli.github.com/manual/gh_project) and [gh auth refresh manual](https://cli.github.com/manual/gh_auth_refresh)

By default, `gh` cannot use GitHub Projects.
The `gh project` commands, and `gh issue create --project`, need the `project` scope.
Add it once:

```powershell
gh auth refresh -s project
```

A browser page opens again. Approve it.

## 4. Check your login and scopes

Source: [gh auth status manual](https://cli.github.com/manual/gh_auth_status)

```powershell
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
If your version is older, update VS Code (**Help > Check for Updates…**).
If you cannot update, install the older **Markdown Preview Mermaid Support** extension (ID `bierner.markdown-mermaid`) from the Extensions view (Ctrl+Shift+X).
It is deprecated in new VS Code versions, so do not install it if your preview already shows diagrams.

GitHub draws Mermaid blocks automatically in Markdown files, issues and pull requests.
The VS Code preview does not support every GitHub feature, so always check the final view on GitHub.

## 6. Run the setup check

From your copy of the course repository, in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File weeks\week-02\stream-b\scripts\check-setup.ps1
```

`-ExecutionPolicy Bypass` lets this one script run without changing your system settings.
The last line should be `You are ready for the Week 2 lab.`
A `[WARN]` line is advice. A `[FAIL]` line must be fixed.

The sample script [`bootstrap_issues.sh`](../examples/bootstrap_issues.sh) is a bash script.
On Windows, run it in **Git Bash** (installed with Git in Week 1).

## Troubleshooting (Windows)

| Problem | What to do |
|---|---|
| `gh : The term 'gh' is not recognized…` | Close every terminal window and open a new one. If it still fails, sign out of Windows and back in. |
| `winget` is not recognized | Update **App Installer** from the Microsoft Store, or use the `.msi` from the releases page (step 1). |
| WinGet asks you to accept source agreements | Type `Y`. This is a normal first-time question. |
| `gh auth login` does not open a browser | Copy the URL `gh` prints (`https://github.com/login/device`) into your browser and enter the code by hand. |
| The browser says the code expired | Run `gh auth login` again. Codes last about 15 minutes. |
| `Token scopes` does not list `project` | Run `gh auth refresh -s project` and approve in the browser. |
| A `gh project` command fails with an error about missing scopes | Same fix: `gh auth refresh -s project`. |
| "running scripts is disabled on this system" | Use the exact command in step 6 with `-ExecutionPolicy Bypass`. Do not change the system policy. |
| Organisation repo: "Resource protected by SAML enforcement" or access denied | Ask your mentor to approve the GitHub CLI app for the organisation. |
| University network blocks the login page | Try a phone hotspot, or ask the lab SME for the approved network. |
| Mermaid shows as plain code in VS Code | Update VS Code (see step 5). Make sure the block starts with three backticks and the word `mermaid`. |
| Mermaid shows an error on GitHub | Check the syntax in the [Mermaid live editor](https://mermaid.live). A missing quote or bracket is the usual cause. |
