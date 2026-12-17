#!/usr/bin/env python3
"""Cross-platform installer & repo synchronizer for Tableau Developer Agent.

Works on macOS, Windows, and Linux using only the Python 3 standard library.

Usage examples
--------------
1. Install globally for VS Code GitHub Copilot (works in EVERY folder on this machine):
     python3 install.py --global --target copilot

2. Install globally for BOTH VS Code GitHub Copilot and Google Antigravity:
     python3 install.py --global --target all

3. Install into an existing Tableau project folder / Git repo:
     python3 install.py --project /path/to/my-tableau-repo --target copilot

4. Maintainers / CI — sync .github/skills <-> .agents/plugins/tableau-developer/skills & validate:
     python3 install.py --sync-repo
     python3 install.py --check
"""
from __future__ import annotations

import argparse
import json
import py_compile
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
AGY_REL_SKILLS = ".agents/plugins/tableau-developer/skills"
GH_REL_SKILLS = ".github/skills"
SKILL_PREFIX_RE = re.compile(
    r"(?:\.agents/plugins/tableau-developer/skills|\.github/skills|~/.copilot/skills|~/.gemini/config/plugins/tableau-developer/skills)"
)
IGNORE_PATTERNS = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def rewrite_skill_paths(skill_dir: Path, target_prefix: str) -> None:
    """Rewrite CLI example prefixes inside SKILL.md so commands match the install location."""
    for md in skill_dir.rglob("SKILL.md"):
        text = md.read_text(encoding="utf-8")
        updated = SKILL_PREFIX_RE.sub(target_prefix, text)
        if updated != text:
            md.write_text(updated, encoding="utf-8")


def copy_tree_clean(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, ignore=IGNORE_PATTERNS)


def copy_file_safe(src: Path, dst: Path, force: bool) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and not force:
        return f"skipped (exists, pass --force to overwrite): {dst}"
    shutil.copy2(src, dst)
    return f"installed: {dst}"


def merge_vscode_settings(project_dir: Path) -> str:
    settings_path = project_dir / ".vscode" / "settings.json"
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    if settings_path.exists():
        try:
            # Strip simple // line comments if user has JSONC
            raw = re.sub(r"^\s*//.*$", "", settings_path.read_text(encoding="utf-8"), flags=re.M)
            data = json.loads(raw)
        except Exception:
            return f"note: left existing {settings_path} untouched (JSONC); ensure 'chat.useAgentSkills': true is set"
    data.setdefault("chat.useAgentSkills", True)
    data.setdefault("chat.useAgentsMdFile", True)
    assoc = data.setdefault("files.associations", {})
    assoc.setdefault("*.twb", "xml")
    assoc.setdefault("*.tps", "xml")
    settings_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return f"configured: {settings_path}"


def ensure_workspace_dirs(project_dir: Path) -> None:
    for folder in ("workbooks", "data", "screenshots", "reports", "backups"):
        d = project_dir / folder
        d.mkdir(parents=True, exist_ok=True)
        keep = d / ".gitkeep"
        if folder != "backups" and not any(d.iterdir()):
            keep.write_text("", encoding="utf-8")
    gi = project_dir / ".gitignore"
    existing = gi.read_text(encoding="utf-8") if gi.exists() else ""
    additions = [rule for rule in ("backups/", "*.hyper", "__pycache__/", ".DS_Store", "*.tmp") if rule not in existing]
    if additions:
        with gi.open("a", encoding="utf-8") as f:
            if existing and not existing.endswith("\n"):
                f.write("\n")
            f.write("\n".join(additions) + "\n")


def sync_repo() -> None:
    """Sync canonical skills from .agents/plugins/tableau-developer/skills -> .github/skills."""
    agy_skills = REPO_ROOT / AGY_REL_SKILLS
    gh_skills = REPO_ROOT / GH_REL_SKILLS
    src = agy_skills if agy_skills.is_dir() else gh_skills
    if not src.is_dir():
        raise SystemExit("No skills directory found in repository.")
    if src != gh_skills:
        copy_tree_clean(src, gh_skills)
        rewrite_skill_paths(gh_skills, GH_REL_SKILLS)
    if src != agy_skills:
        copy_tree_clean(src, agy_skills)
        rewrite_skill_paths(agy_skills, AGY_REL_SKILLS)
    else:
        rewrite_skill_paths(agy_skills, AGY_REL_SKILLS)
    print(f"Synced 7 skills between {GH_REL_SKILLS} and {AGY_REL_SKILLS}.")


def check_repo() -> int:
    """Validate manifests, YAML frontmatter, Python syntax, and skill tree parity."""
    errors: list[str] = []
    gh_skills = REPO_ROOT / GH_REL_SKILLS
    agy_skills = REPO_ROOT / AGY_REL_SKILLS

    for label, sroot in (("Copilot (.github/skills)", gh_skills), ("Antigravity (.agents/.../skills)", agy_skills)):
        if not sroot.is_dir():
            errors.append(f"Missing skills dir: {sroot}")
            continue
        skill_mds = sorted(sroot.glob("*/SKILL.md"))
        if len(skill_mds) != 7:
            errors.append(f"{label}: expected 7 skills, found {len(skill_mds)}")
        for smd in skill_mds:
            txt = smd.read_text(encoding="utf-8")
            m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
            if not m:
                errors.append(f"{smd}: missing YAML frontmatter")
                continue
            nm = re.search(r"^name:\s*(\S+)", m.group(1), re.M)
            if not nm or nm.group(1) != smd.parent.name:
                errors.append(f"{smd}: frontmatter name must match folder '{smd.parent.name}'")
            if "description:" not in m.group(1):
                errors.append(f"{smd}: missing description")
        for py in sroot.rglob("*.py"):
            try:
                py_compile.compile(str(py), doraise=True)
            except py_compile.PyCompileError as e:
                errors.append(str(e))

    # Check parity between .github/skills and .agents/.../skills (ignoring intentional prefix difference)
    if gh_skills.is_dir() and agy_skills.is_dir():
        gh_files = sorted(p.relative_to(gh_skills) for p in gh_skills.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store")
        agy_files = sorted(p.relative_to(agy_skills) for p in agy_skills.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store")
        if gh_files != agy_files:
            errors.append(f"File list mismatch between {GH_REL_SKILLS} and {AGY_REL_SKILLS}")
        else:
            for rel in gh_files:
                a = SKILL_PREFIX_RE.sub("<SKILLS>", (gh_skills / rel).read_text(encoding="utf-8"))
                b = SKILL_PREFIX_RE.sub("<SKILLS>", (agy_skills / rel).read_text(encoding="utf-8"))
                if a != b:
                    errors.append(f"Content drift in {rel} (run `python3 install.py --sync-repo`)")

    # Check Copilot custom agents & prompt files
    for ag in (REPO_ROOT / ".github" / "agents").glob("*.agent.md"):
        txt = ag.read_text(encoding="utf-8")
        if not re.match(r"^---\n.*?description:.*?\n---\n", txt, re.S):
            errors.append(f"{ag}: missing description in frontmatter")
    for pr in (REPO_ROOT / ".github" / "prompts").glob("*.prompt.md"):
        txt = pr.read_text(encoding="utf-8")
        if not re.match(r"^---\n.*?description:.*?\n---\n", txt, re.S):
            errors.append(f"{pr}: missing description in frontmatter")

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print("OK: All 7 skills, scripts, Copilot agents/prompts, and Antigravity plugin files are valid and in sync.")
    return 0


def install_global(target: str, force: bool, uninstall: bool = False) -> None:
    home = Path.home()
    if target in ("copilot", "all"):
        c_root = home / ".copilot"
        if uninstall:
            for ag in (REPO_ROOT / ".github" / "agents").glob("*.agent.md"):
                (c_root / "agents" / ag.name).unlink(missing_ok=True)
            for ins in (REPO_ROOT / ".github" / "instructions").glob("*.instructions.md"):
                (c_root / "instructions" / ins.name).unlink(missing_ok=True)
            for sk in (REPO_ROOT / GH_REL_SKILLS).iterdir():
                if sk.is_dir():
                    shutil.rmtree(c_root / "skills" / sk.name, ignore_errors=True)
            print(f"Removed Tableau Developer files from {c_root}")
        else:
            for ag in (REPO_ROOT / ".github" / "agents").glob("*.agent.md"):
                print(" ", copy_file_safe(ag, c_root / "agents" / ag.name, force=True if force else True))
            for ins in (REPO_ROOT / ".github" / "instructions").glob("*.instructions.md"):
                print(" ", copy_file_safe(ins, c_root / "instructions" / ins.name, force=True))
            for sk in sorted((REPO_ROOT / GH_REL_SKILLS).iterdir()):
                if sk.is_dir():
                    dst = c_root / "skills" / sk.name
                    copy_tree_clean(sk, dst)
                    rewrite_skill_paths(dst, "~/.copilot/skills")
                    print(f"  installed skill: {dst}")
            print(
                "\nVS Code GitHub Copilot global install complete!\n"
                "  1. In VS Code Settings, ensure `\"chat.useAgentSkills\": true` is enabled.\n"
                "  2. Open Copilot Chat -> pick `Tableau Developer` or `Tableau Reviewer` from the Agent dropdown.\n"
                "  3. Optional cross-machine sync: Command Palette -> `Settings Sync: Configure` -> check `Prompts and Instructions`."
            )

    if target in ("antigravity", "all"):
        a_dst = home / ".gemini" / "config" / "plugins" / "tableau-developer"
        if uninstall:
            shutil.rmtree(a_dst, ignore_errors=True)
            print(f"Removed Antigravity global plugin {a_dst}")
        else:
            copy_tree_clean(REPO_ROOT / ".agents" / "plugins" / "tableau-developer", a_dst)
            rewrite_skill_paths(a_dst / "skills", "~/.gemini/config/plugins/tableau-developer/skills")
            print(f"\nAntigravity global plugin installed to: {a_dst}")


def install_project(project_dir: Path, target: str, force: bool) -> None:
    project_dir = project_dir.resolve()
    project_dir.mkdir(parents=True, exist_ok=True)
    ensure_workspace_dirs(project_dir)

    if target in ("copilot", "all"):
        print(" ", copy_file_safe(REPO_ROOT / ".github" / "copilot-instructions.md",
                                 project_dir / ".github" / "copilot-instructions.md", force))
        for sub in ("agents", "prompts", "instructions"):
            for f in sorted((REPO_ROOT / ".github" / sub).glob("*.md")):
                print(" ", copy_file_safe(f, project_dir / ".github" / sub / f.name, force))
        for sk in sorted((REPO_ROOT / GH_REL_SKILLS).iterdir()):
            if sk.is_dir():
                dst = project_dir / ".github" / "skills" / sk.name
                if dst.exists() and not force:
                    print(f"  skipped skill (exists, pass --force): {dst}")
                else:
                    copy_tree_clean(sk, dst)
                    rewrite_skill_paths(dst, GH_REL_SKILLS)
                    print(f"  installed skill: {dst}")
        print(" ", merge_vscode_settings(project_dir))

    if target in ("antigravity", "all"):
        dst = project_dir / ".agents" / "plugins" / "tableau-developer"
        if dst.exists() and not force:
            print(f"  skipped Antigravity plugin (exists, pass --force): {dst}")
        else:
            copy_tree_clean(REPO_ROOT / ".agents" / "plugins" / "tableau-developer", dst)
            rewrite_skill_paths(dst / "skills", AGY_REL_SKILLS)
            print(f"  installed Antigravity plugin: {dst}")

    print(f"\nProject setup ready at: {project_dir}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--global", dest="do_global", action="store_true",
                      help="Install into your user profile (~/.copilot and/or ~/.gemini) for all projects on this machine")
    mode.add_argument("--project", type=Path,
                      help="Install into a specific project directory / Git repository")
    mode.add_argument("--sync-repo", action="store_true",
                      help="Sync .github/skills and .agents/plugins/tableau-developer/skills inside this repo")
    mode.add_argument("--check", action="store_true",
                      help="Validate frontmatter, Python syntax, and parity across Copilot & Antigravity bundles")
    ap.add_argument("--target", choices=["copilot", "antigravity", "all"], default="all",
                    help="Which assistant(s) to install for (default: all)")
    ap.add_argument("--force", action="store_true", help="Overwrite existing files in --project mode")
    ap.add_argument("--uninstall", action="store_true", help="Remove global installation (use with --global)")
    args = ap.parse_args()

    if args.sync_repo:
        sync_repo()
        return check_repo()
    if args.check:
        return check_repo()
    if args.do_global:
        install_global(args.target, args.force, args.uninstall)
        return 0
    if args.project:
        install_project(args.project, args.target, args.force)
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
