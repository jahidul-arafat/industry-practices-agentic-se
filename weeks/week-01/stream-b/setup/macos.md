# Setup guide: macOS

[← Stream B lab](../README.md) · [Windows](windows.md) · [Linux](linux.md)

Follow the steps in order. Copy each command into the **Terminal** app and press Enter.
Most steps take a few minutes. Homebrew and Xcode tools can take 10 to 20 minutes on a slow connection, so start them early.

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

## Step 2. Install Xcode Command Line Tools

These give you Git and the compilers that other tools need.

```bash
xcode-select --install
```

A window opens. Click **Install** and wait.
If it says the tools are already installed, that is fine. Go on.

Official page: [git-scm.com/install/mac](https://git-scm.com/install/mac).

## Step 3. Install Homebrew

Homebrew is a package manager. It installs developer tools with one command.

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

At the end, the installer prints **Next steps** with two or three commands.
Copy and run them. On Apple Silicon (M1 or newer) they add `/opt/homebrew/bin` to your PATH, like this:

```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

Check it:

```bash
brew --version
```

You should see `Homebrew 4.x` or newer.

Official pages: [brew.sh](https://brew.sh/) and [Homebrew installation](https://docs.brew.sh/Installation).

## Step 4. Install Git, Python and Node.js

```bash
brew install git python3 node
```

Close the Terminal window and open a new one. Then check:

```bash
git --version
python3 --version
node --version
npm --version
```

You should see Git 2.28 or newer, Python 3.10 or newer, and Node.js 20 or newer.

Notes:
- `brew install git` gives a newer Git than the one in Xcode tools.
- Homebrew's `node` is the current Node.js release. If your mentor asks for a specific LTS version, use nvm instead (below).

Official pages: [Git on macOS](https://git-scm.com/install/mac), [Homebrew python formula](https://formulae.brew.sh/formula/python@3.13), [Homebrew node formula](https://formulae.brew.sh/formula/node), [Node.js downloads](https://nodejs.org/en/download).

### Optional: Node.js with nvm

nvm lets you switch between Node.js versions. Use it instead of `brew install node`, not as well.
Do not install nvm with Homebrew. The nvm project does not support that.

```bash
touch ~/.zshrc
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
```

Close and reopen Terminal, then:

```bash
nvm install --lts
node --version
```

Official page: [nvm-sh/nvm](https://github.com/nvm-sh/nvm). Check it for the latest version number.

## Step 5. Configure Git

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

## Step 6. Install VS Code

1. Download VS Code from <https://code.visualstudio.com/download>.
2. Open the downloaded file and drag **Visual Studio Code.app** into **Applications**.
3. Open VS Code. Press `Cmd+Shift+P` and run **Shell Command: Install 'code' command in PATH**.
   (In newer versions the command may say "Install 'code' and optionally 'copilot' commands in PATH".)
4. Close and reopen Terminal. Check:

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

Official page: [VS Code on macOS](https://code.visualstudio.com/docs/setup/mac).

## Step 7. Sign in to GitHub from Git

Choose **one** option. Option A is easier.

### Option A: HTTPS with Git Credential Manager (recommended)

```bash
brew install --cask git-credential-manager
```

The first time you `git clone` a private repository or `git push`, a browser window opens.
Sign in to GitHub and allow access. Git remembers you after that.

Official page: [Caching your GitHub credentials in Git](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git).

### Option B: SSH key

1. Create a key. Use your GitHub email. Press Enter to accept the default file, then type a passphrase.

   ```bash
   ssh-keygen -t ecdsa -b 384 -C "you@example.com"
   ```

2. Start the agent and add the key to the macOS keychain:

   ```bash
   eval "$(ssh-agent -s)"
   ```

   Create or edit `~/.ssh/config` (for example with `code ~/.ssh/config`) and add:

   ```text
   Host github.com
     AddKeysToAgent yes
     UseKeychain yes
     IdentityFile ~/.ssh/id_ecdsa
   ```

   Then:

   ```bash
   ssh-add --apple-use-keychain ~/.ssh/id_ecdsa
   ```

3. Copy the public key and add it on GitHub: **Settings → SSH and GPG keys → New SSH key**.

   ```bash
   pbcopy < ~/.ssh/id_ecdsa.pub
   ```

4. Test the connection:

   ```bash
   ssh -T git@github.com
   ```

   The first time, check the fingerprint and type `yes`.
   You should see: `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`

Official pages: [Generating a new SSH key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent) and [Testing your SSH connection](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection).
GitHub's page may show a different key type in future. Follow the page.

## Step 8. Run the setup check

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
| `xcode-select: note: install requested` but nothing happens | Open **System Settings → General → Software Update** and install "Command Line Tools" from there. |
| `brew: command not found` after installing Homebrew | You skipped the **Next steps** commands. Run the two `brew shellenv` lines in Step 3, then open a new Terminal. |
| `python3 --version` still shows an old version | Run `which python3`. If it is not under `/opt/homebrew/bin`, run `eval "$(/opt/homebrew/bin/brew shellenv)"` and open a new Terminal. |
| `node: command not found` after installing nvm | Close and reopen Terminal. If it still fails, run `touch ~/.zshrc` and run the nvm install line again. |
| `code: command not found` | Repeat Step 6.3 from inside VS Code, then open a new Terminal. |
| `Permission denied (publickey)` on push or clone | Your SSH key is not on GitHub, or the agent does not have it. Repeat Option B steps 2 to 4. Or switch to Option A and use the HTTPS clone URL. |
| `Bad configuration option: usekeychain` | Add the line `IgnoreUnknown UseKeychain` at the top of `~/.ssh/config`. |
| `remote: Support for password authentication was removed` | GitHub does not accept your account password in Git. Use Option A or Option B. |
| Git asks for your name or email on every commit | Repeat Step 5. Check with `git config --global --list`. |
| Homebrew says your macOS version is not supported | Ask your mentor. Install Python from <https://www.python.org/downloads/> and Node.js from <https://nodejs.org/en/download> instead. |

Still stuck? Post the exact error message and the output of the setup check in your team channel, and tell your mentor.
