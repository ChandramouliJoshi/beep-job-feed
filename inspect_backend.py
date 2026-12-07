from pathlib import Path

ROOT = Path.cwd()
IGNORE = {".git", ".venv", "venv", "__pycache__", ".pytest_cache"}

def show_tree(folder: Path, prefix=""):
    entries = sorted(
        (p for p in folder.iterdir() if p.name not in IGNORE),
        key=lambda p: (p.is_file(), p.name.lower())
    )

    for i, path in enumerate(entries):
        last = i == len(entries) - 1
        print(prefix + ("└── " if last else "├── ") + path.name + ("/" if path.is_dir() else ""))

        if path.is_dir():
            show_tree(path, prefix + ("    " if last else "│   "))

print(f"Project folder: {ROOT}")
print(ROOT.name + "/")
show_tree(ROOT)

print("\n--- Required files check ---")
required = [
    "data/jobs.json",
    "jobfeed/feed.py",
    "tests/test_feed.py",
    "server.py",
    "NOTES.md",
]

for name in required:
    print(f"{'FOUND' if (ROOT / name).is_file() else 'MISSING'}: {name}")