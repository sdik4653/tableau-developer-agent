# Tableau Developer Agent (`VS Code GitHub Copilot` + `Google Antigravity`)

An interactive AI **Tableau Co-Developer** built on open Agent Skills (`SKILL.md`) and zero-dependency Python 3 standard-library tooling. It reads your actual `.twb` and `.twbx` workbooks, datasets, and dashboard screenshots so it never guesses field names—and can make safe, automatically backed-up edits.

Works out of the box with:
- **VS Code GitHub Copilot** (Custom Agents `.github/agents/*.agent.md`, Agent Skills `.github/skills/*/SKILL.md`, Slash Prompts `.github/prompts/*.prompt.md`, and `.github/copilot-instructions.md`)
- **Google Antigravity** (Native Plugin `.agents/plugins/tableau-developer/`)

---

## Capabilities

| Capability | Skill | Built-in CLI Scripts & References |
|---|---|---|
| **1. Create Charts** | `tableau-chart-builder` | Chart-selection matrix + **26 step-by-step Tableau recipes** (BANs, bullet, waterfall, Pareto, bump, sparkline, dumbbell, lollipop, calendar heatmap, box plot, hex map, small multiples, etc.) |
| **2. Create & Lint Calculations** | `tableau-calculations` | `lint_calc.py` validates syntax, unknown `[Fields]`, aggregate/non-aggregate mixing, LOD bodies, and slow patterns + Order of Operations, LOD, Table Calc, and YTD/PYTD guides |
| **3. Format & Design Dashboards** | `tableau-dashboard-design` | Container trees, 8px spacing tokens, KPI card wireframes, custom `Preferences.tps` XML palettes, WCAG AA accessibility, and 25-point screenshot critique rubric |
| **4. Data Profiling & Optimization** | `tableau-data-performance` | `profile_data.py` (CSV/TSV; `.xlsx` & `.hyper` via `uv`) + `audit_performance.py` static workbook bottleneck analyzer + Relationships vs. Joins & Performance Recorder playbook |
| **5. Improve Usability & UX** | `tableau-usability` | Filter Actions, Dynamic Zone Visibility (`≥ 2022.3`), collapsible filter drawers, asymmetric Set Action drill-downs, Reset Filters button, Viz in Tooltip, and 20-point UX rubric |
| **6. Understand Dashboard Status** | `tableau-workbook-inspector` | `inspect_workbook.py` parses `.twb` / `.twbx` XML (connections, fields, calcs, parameters, shelves, zones, actions, issues) and updates `reports/<workbook>/STATUS.md` |
| **7. Dev Toolkit & Governance** | `tableau-dev-toolkit` | `edit_workbook.py` (safe backed-up edits), `diff_workbooks.py` (semantic version diffs), `data_dictionary.py` (Markdown/CSV field docs), and RLS/publishing checklist |

---

## Using in VS Code with GitHub Copilot

1. **Prerequisites:** Python `3.10+` installed (`python3 --version` on macOS/Linux or `py -3 --version` on Windows) and the **GitHub Copilot Chat** extension in VS Code.
2. **Open this folder in VS Code:** `.vscode/settings.json` automatically enables `"chat.useAgentSkills": true` and `"chat.useAgentsMdFile": true`.
3. **Pick your Custom Agent** from the agent dropdown at the bottom of the **Copilot Chat** panel:
   - **`Tableau Developer`** — Interactive builder for charts, calculations, formatting, data optimization, UX, and safe workbook edits.
   - **`Tableau Reviewer`** — Read-only auditor that produces a scored 6-category audit report (`reports/<workbook>/audit-<YYYY-MM-DD>.md`).
4. **Use built-in `/` Slash Commands** in Copilot Chat:
   - `/inspect-workbook workbooks/Superstore_Sales.twbx`
   - `/audit-dashboard workbooks/Superstore_Sales.twbx`
   - `/build-chart YoY KPI BAN row with sparklines`
   - `/write-calc YTD vs PYTD sales growth %`
   - `/profile-data data/superstore_orders.csv`
   - `/review-screenshot` *(attach a dashboard screenshot directly in chat or drop it in `screenshots/`)*

---

## Sharing & Installing Across Machines (macOS, Windows, Linux)

Once published to GitHub, you have **three easy ways** to use this across any laptop or workstation:

### Option A: Global Install (Available in *Every* Folder on a Machine)

Clone once on a new machine and install into your user profile (`~/.copilot/` for VS Code GitHub Copilot and/or `~/.gemini/config/plugins/` for Antigravity):

**macOS / Linux (1-line remote install — no manual clone needed):**
```bash
bash <(curl -fsSL https://raw.githubusercontent.com/sdik4653/tableau-developer-agent/main/install.sh)
```

**macOS / Linux (from cloned repo):**
```bash
git clone https://github.com/sdik4653/tableau-developer-agent.git
cd tableau-developer-agent
./install.sh --global --target copilot      # or --target all (Copilot + Antigravity)
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/sdik4653/tableau-developer-agent.git
cd tableau-developer-agent
.\install.ps1 -Global -Target copilot       # or -Target all
```

> **Bonus — Automatic VS Code Sync Across Machines:**
> In VS Code, press `Cmd+Shift+P` / `Ctrl+Shift+P` → **`Settings Sync: Configure`** → check **`Prompts and Instructions`** (and ensure `"chat.useAgentSkills": true` is in your User `settings.json`). VS Code will sync user prompts and instructions across every machine signed into your GitHub account!

### Option B: Add to Any Existing Tableau Project Repository

Inject the `.github/` agents, prompts, skills, `.vscode/settings.json`, and workspace folders (`workbooks/`, `data/`, `screenshots/`, `reports/`, `backups/`) into another project:

```bash
# macOS / Linux
python3 install.py --project /path/to/my-dashboard-repo --target copilot

# Windows PowerShell
py -3 install.py --project C:\Projects\My-Dashboard-Repo --target copilot
```

### Option C: GitHub Template Repository (1-Click New Dashboard Workspaces)

On GitHub, go to **Repository Settings → General → check `Template repository`**. Whenever you start a new Tableau engagement on any machine, click **Use this template → Create a new repository**, clone it, and drop your `.twb` / `.twbx` into `workbooks/`.

---

## Publishing This Repository to GitHub

Run these commands from this workspace folder:

### Using GitHub CLI (`gh` — fastest):
```bash
git add -A
git commit -m "Initial release: Tableau Developer Agent for VS Code Copilot & Antigravity"
gh repo create tableau-developer-agent --public --source=. --remote=origin --push
```
*(Change `--public` to `--private` if you want a private repository.)*

### Or using standard `git` (after creating an empty repo on github.com):
```bash
git add -A
git commit -m "Initial release: Tableau Developer Agent for VS Code Copilot & Antigravity"
git branch -M main
git remote add origin https://github.com/sdik4653/tableau-developer-agent.git
git push -u origin main
```

---

## Repository Layout

```text
├── .github/
│   ├── copilot-instructions.md          # Always-on VS Code Copilot workspace rules
│   ├── agents/
│   │   ├── tableau-developer.agent.md   # Interactive Tableau Co-Developer agent
│   │   └── tableau-reviewer.agent.md    # Read-only 6-category audit agent
│   ├── prompts/                         # 6 VS Code Copilot /slash commands
│   ├── instructions/                    # *.twb / *.tps XML safety rules
│   ├── skills/                          # 7 portable Agent Skills + Python CLI tools
│   └── workflows/validate.yml           # GitHub Actions CI validation
├── .agents/plugins/tableau-developer/   # Native Google Antigravity plugin bundle
├── .vscode/settings.json                # Enables Copilot Agent Skills & XML associations
├── install.py / install.sh / install.ps1# Cross-platform global & per-project installers
├── workbooks/                           # Your .twb / .twbx files (+ sample Superstore)
├── data/                                # CSV / Excel / .hyper data files
├── screenshots/                         # Dashboard screenshots for design critique
├── reports/                             # Per-workbook STATUS.md, audits & dictionaries
└── backups/                             # Automatic timestamped backups (git-ignored)
```

### Maintainer Tip
If you edit a skill or Python script, run `python3 install.py --sync-repo` before committing so `.github/skills/` and `.agents/plugins/tableau-developer/skills/` stay synchronized (enforced automatically by GitHub Actions CI).
