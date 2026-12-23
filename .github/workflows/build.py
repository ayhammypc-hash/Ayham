
import zipfile
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
ZIP = ROOT / "ixRAT_Rebranded.zip"
OUT = ROOT / "extracted"
DIST = ROOT / "dist"

def run(cmd):
    print("Running:", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)

def main():
    if not ZIP.exists():
        raise FileNotFoundError("source.zip not found")

    if OUT.exists():
        shutil.rmtree(OUT)

    OUT.mkdir()

    with zipfile.ZipFile(ZIP) as z:
        for item in z.infolist():
            target = (OUT / item.filename).resolve()
            if not target.is_relative_to(OUT.resolve()):
                raise ValueError("Unsafe ZIP path")
        z.extractall(OUT)

    files = list(OUT.rglob("*"))

    projects = list(OUT.rglob("*.csproj"))
    solutions = list(OUT.rglob("*.sln"))
    python_projects = list(OUT.rglob("pyproject.toml"))

    if projects:
        print("Detected: C# / .NET")
        project = projects[0]
        run(["dotnet", "publish", str(project),
             "-c", "Release", "-o", str(DIST)])
    elif solutions:
        print("Detected: Visual Studio solution")
        run(["dotnet", "build", str(solutions[0]),
             "-c", "Release"])
    elif python_projects:
        print("Detected: Python project")
        print("Python build requires a reviewed entry script.")
    else:
        print("No supported safe project detected.")

if __name__ == "__main__":
    main()

