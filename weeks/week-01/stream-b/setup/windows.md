# Setup guide: Windows

[← Stream B lab](../README.md) · [macOS](macos.md) · [Linux](linux.md)

Follow the steps in order. This guide uses **winget**, the Windows package manager.
winget comes with Windows 11 and modern Windows 10 (version 1809 or later), as part of **App Installer**.

Run the commands in **PowerShell** or **Windows Terminal**.
You do not need administrator rights for most steps. If winget asks for permission, click **Yes**.

By the end you will have:

| Tool | Minimum version | Why |
|---|---|---|
| GitHub account | - | Where your team's work lives |
| Git (with Git Credential Manager) | 2.28 | Version control |
| VS Code | recent | Editor |
| Python | 3.10 | Small examples; later, the product |
| Node.js (with npm) | 20 (LTS) | Small examples; later, the product |

The commands were checked against the official pages linked in each step (December 2026).
If a page shows a newer command, follow the page.

---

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

## Step 8. Run the setup check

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
| `check-setup.ps1 cannot be loaded` | Use the full command in Step 8, which includes `-ExecutionPolicy Bypass`. |
| `warning: LF will be replaced by CRLF` | This is normal with `core.autocrlf true`. It is a warning, not an error. |
| `Permission denied (publickey)` on push or clone | Your SSH key is not on GitHub, or the agent is not running. Repeat Option B steps 2 to 4. Or switch to Option A and use the HTTPS clone URL. |
| `remote: Support for password authentication was removed` | GitHub does not accept your account password in Git. Use Option A or Option B. |
| Antivirus blocks an installer | Download the installer from the official site linked in that step. Ask your mentor before turning any protection off. |
| University network blocks downloads | Try a mobile hotspot, or ask the lab staff. Bring a USB drive with the installers if needed. |

Still stuck? Post the exact error message and the output of the setup check in your team channel, and tell your mentor.
