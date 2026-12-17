# Setup guide: Linux

[← Stream B lab](../README.md) · [macOS](macos.md) · [Windows](windows.md)

This guide is written for **Ubuntu 22.04 / 24.04 and Debian 12**.
Notes for **Fedora** are given where the commands differ.
Open a terminal and copy each command. You will need your password for `sudo`.

By the end you will have:

| Tool | Minimum version | Why |
|---|---|---|
| GitHub account | - | Where your team's work lives |
| Git | 2.28 | Version control |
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

## Step 7. Run the setup check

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

Still stuck? Post the exact error message and the output of the setup check in your team channel, and tell your mentor.
