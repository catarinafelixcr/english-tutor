# 015 - Setting up the project on a new Windows PC (and Smart App Control)

- **Date:** 2026-12-03
- **Step of the plan:** Step 2 (between Part 3d and Part 4)
- **Files where I used it:** `requirements.txt`, `.env.example`, `.gitignore`, `.venv/`

## what it is

Moving the project to a new computer means three things: get the code back (from GitHub), rebuild what git never had (the virtual environment, `.env`), and accept that anything that was only on the old disk is gone unless I had a copy somewhere else.

Smart App Control (SAC) is a Windows 11 security feature. Before a program or a library file runs, Windows asks a Microsoft cloud service if the file is known to be safe. If the file is not known AND has no trusted digital signature, Windows blocks it.

## why I needed it

My old computer is lost. The code was safe on GitHub, but on the new PC Python could not import pandas and numpy: Smart App Control blocked their `.pyd` files.

**Why SAC blocked Python libraries**

- A `.pyd` file is a Windows DLL (compiled C code) with another name. Python loads it when I write `import numpy`.
- The `python.exe` from python.org is signed by the Python Software Foundation, so Windows trusts it. That is why Python itself started.
- The `.pyd` files inside the wheels that `pip` downloads from PyPI are **not signed**, and a specific version of numpy on a specific Python version may have little "reputation" in Microsoft's service. Unsigned + unknown = blocked.
- So the error came at `import`, not when Python started. It usually looks like `ImportError: DLL load failed ... An Application Control policy has blocked this file`.

## how I used it here

**The setup steps for a new Windows PC** (the order I would follow next time):

```text
1. Install Python 3.11+ from python.org (tick "Add python.exe to PATH") and Git for Windows.
2. git clone https://github.com/<me>/english-tutor.git
3. cd english-tutor
4. python -m venv .venv
5. .venv\Scripts\Activate.ps1        (if PowerShell refuses: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)
6. pip install -r requirements.txt
7. Copy .env.example to .env and write the real key (new key from AI Studio if the old one is lost).
8. pytest                             (all tests must pass before I trust the setup)
9. streamlit run app.py               (init_db() creates a NEW, empty data/tutor.db)
10. git config user.name / user.email, and log in to GitHub (gh auth login) before the first push.
```

**My choice about Smart App Control:** I turned it off. Python on Windows then works normally, with no change to the project.

What this costs: one security layer less. Microsoft Defender Antivirus and SmartScreen still work. In older Windows 11 versions, SAC could only be turned on again by reinstalling or resetting Windows; newer versions are changing this. I can check in Settings → Privacy & security → Windows Security → App & browser control → Smart App Control.

**The alternatives I did not choose**

| Option | How it works | Good | Bad |
| --- | --- | --- | --- |
| SAC off (my choice) | Windows does not check unknown files any more | Nothing to change in the project; same commands as before | Less protection for everything on the PC, not only Python |
| WSL (Windows Subsystem for Linux) | A real Linux inside Windows; Python and its libraries are Linux files, which SAC does not check | SAC stays on; Linux is the normal world for Python | New things to learn (Linux terminal, paths like `/home/...`); the project should live inside the Linux disk to be fast; one more layer between me and my files |
| GitHub Codespaces | A computer in the cloud, opened in the browser (VS Code) | Nothing installed on my PC; the same setup every time | Free hours per month are limited; needs internet; the database lives in the cloud machine and is lost when the codespace is deleted; `.env` must go in Codespaces secrets |

Using conda instead of pip does not help: conda's DLLs are not signed either.

**What was lost, and why**

| Lost | What was in it | Why it was not on GitHub |
| --- | --- | --- |
| `data/tutor.db` | All my exercises, attempts, problem reports, hand-confirmed traps (`trap_confirmed`), since 2026-11-16 | `data/` is in `.gitignore` on purpose: it is personal data (my answers), and a database file changes all the time, which git handles badly |
| `data/backups/` | The copies made before each migration | Same folder, same rule. Those backups were on the SAME disk, so they protected me from a bad migration, not from losing the computer |
| `logs/` (`ai_log.jsonl`, `dropped_exercises.jsonl`, `grading_problems.jsonl`) | Every AI request, the token counts, the dropped exercises | In `.gitignore` because it holds full prompts and error bodies |
| `.env` | My settings and the API key | Never in git (rule 1); I rebuilt it from `.env.example` |

The lesson: **`.gitignore` keeps a file out of GitHub, so it also keeps it out of my only off-computer copy.** A backup must be on another device or in the cloud.

**My backup now (2026-12-03):** Google Drive for desktop. It shows my Google Drive as a drive letter in Windows (`G:\O meu disco`) and copies every file there to the cloud by itself. `BACKUP_FOLDER` in `.env` points to a folder inside it (the full path), so:

```text
python -m scripts.backup_db      a copy now (always), the last 10 are kept
streamlit run app.py             a copy when the app opens, at most once a day
```

A copy on G: is first saved on my PC and then uploaded by Google Drive, so it survives a lost computer. The app does not warn "same disk" for it, because G: is not the project's disk (C:).

What was NOT lost: all code, tests, prompts, docs, the gold file (`eval/gold_gap.csv`), the rule cards, the skill list and the reviewed trap pairs, because they are in git.

## mistakes I made and how I fixed them

- I had no copy of `data/tutor.db` outside the computer. Fix: a backup to a folder in Google Drive for desktop (`tutor/backup.py`, `python -m scripts.backup_db`, and a daily copy when the app opens). I tested the command myself: it works.
- On the new PC, pandas and numpy did not import. Fix: I turned Smart App Control off (alternatives above).

## links

- [Smart App Control (Microsoft Support)](https://support.microsoft.com/en-us/topic/what-is-smart-app-control-285ea03d-fa88-4d56-882e-6698afdb7003)
- [WSL documentation](https://learn.microsoft.com/en-us/windows/wsl/)
- [GitHub Codespaces documentation](https://docs.github.com/en/codespaces)
- Learning note 002 (virtual environments), 009 (migrations and backups)
