"""Refresh B-side's copy of the pixel-mascot kit from a pixel-mascot checkout.

    python tools/sync_kit.py <path to pixel-mascot>

pixel-mascot (github.com/cheeseburgerhere/pixel-mascot) is the source of
truth: change the kit there, commit, then run this from the B-side folder.
It copies the files below from that checkout's HEAD (not its working tree),
records the commit in skills/vibe-mascot/KIT_VERSION, and touches nothing
else: B-side's own SKILL.md, PANE_LESSONS.md, scripts/profile.json and the
example builders stay as they are. Review with `git diff`, then rebuild Miso
and Bop and compare them with mascots/ before committing.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "skills", "vibe-mascot")
SRC = "skills/pixel-mascot/"

# pixel-mascot path -> path under skills/vibe-mascot/
FILES = {
    "SKILL.md": "KIT.md",
    "LESSONS.md": "LESSONS.md",
    "scripts/pixelkit.py": "scripts/pixelkit.py",
    "scripts/pixel_overrides.py": "scripts/pixel_overrides.py",
    "scripts/preview.py": "scripts/preview.py",
    "scripts/studio/server.py": "scripts/studio/server.py",
    "scripts/studio/site/index.html": "scripts/studio/site/index.html",
    "scripts/studio/site/editor.html": "scripts/studio/site/editor.html",
}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True).stdout


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    repo = sys.argv[1]
    commit = git(repo, "rev-parse", "HEAD").decode().strip()
    for src, dest in FILES.items():
        data = git(repo, "show", f"HEAD:{SRC}{src}")
        path = os.path.join(DEST, *dest.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        print(f"{SRC}{src} -> skills/vibe-mascot/{dest}")
    with open(os.path.join(DEST, "KIT_VERSION"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"pixel-mascot {commit}\n")
    print(f"KIT_VERSION: pixel-mascot {commit}")


if __name__ == "__main__":
    main()
