# Expensify connector for Claude Code

A read-only connector that lets Claude Code pull data from **your own** Expensify
account: your workspaces, their categories/tags/employees, and all your expenses.

You enter your own Expensify credentials during setup — they stay on your machine
and are never shared or committed.

---

## Setup (one time, ~2 minutes)

### 1. Install the two prerequisites

- **uv** (runs the connector — no Python setup needed):
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- **Claude Code**: https://docs.claude.com/claude-code

### 2. Download this folder

```bash
git clone <REPO_URL>
cd <REPO_FOLDER>
```
(Or use the green **Code → Download ZIP** button on GitHub and unzip it.)

### 3. Run setup

```bash
./setup.sh
```

It will:
1. Send you to **https://www.expensify.com/tools/integrations/** — log in as
   yourself and it shows a `partnerUserID` + `partnerUserSecret` pair.
2. Ask you to paste those two values (the secret is hidden as you type).
3. Connect everything to your Claude Code automatically.

That's it. No coding, no Python install, no config files.

---

## Using it

Open Claude Code and just ask, e.g.:

- "list my Expensify policies"
- "show the categories in my workspace"
- "export all my expenses from 2026"

Claude pulls the data live from your account, read-only.

---

## Notes

- **Read-only.** The connector can only read your Expensify data; it cannot
  change, submit, or delete anything.
- **Your credentials, your machine.** Each person runs `setup.sh` with their own
  credentials. Nothing is shared between users.
- **Re-run anytime.** Running `./setup.sh` again updates your saved credentials.
- To remove it: `claude mcp remove expensify`
