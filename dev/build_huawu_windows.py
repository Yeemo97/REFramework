"""Build a clean copy of the pinned 01481 desktop port, without writing to the game."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

UPSTREAM = "186a3435b7ce4ff4ac270aa9f9605436c7836786"
PORT = "60072a8137d5b82d1412c6150a25028a865c9261"
HERE = Path(__file__).resolve().parent
BASE = HERE.parent if HERE.name == "dev" else HERE


def run(*args, cwd=None, env=None):
    print(">", *args, flush=True)
    subprocess.run(args, cwd=cwd, env=env, check=True)


def choice():
    help_text = subprocess.check_output(["cmake", "--help"], encoding="utf-8", errors="replace")
    locator = Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Microsoft Visual Studio/Installer/vswhere.exe"
    if locator.exists():
        for major, year in ((18, 2026), (17, 2022)):
            name = f"Visual Studio {major} {year}"
            location = subprocess.check_output([str(locator), "-products", "*", "-requires",
                "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-version", f"[{major},{major+1})",
                "-property", "installationPath"]).strip()
            if location and name in help_text:
                return name
    raise RuntimeError("Install Visual Studio C++ x64 build tools (2026 or 2022), Windows SDK and current CMake.")


def main():
    if os.name != "nt" or sys.version_info < (3, 10):
        raise RuntimeError("Windows x64 and Python 3.10+ required.")
    for tool in ("git", "cmake"):
        if not shutil.which(tool):
            raise RuntimeError(tool + " is missing from PATH.")
    generator = choice()
    print("Using", generator)
    output = Path.cwd() / "REFramework-Huawu-01481.zip"
    if output.exists():
        raise FileExistsError("Move the existing output aside first: " + str(output))
    with tempfile.TemporaryDirectory(prefix="rf1481-", ignore_cleanup_errors=True) as tmp:
        repo = Path(tmp) / "src"
        local = (BASE / "src/huawu_dict/zh_01481.json").is_file() and (BASE / "dev/apply_huawu_i18n.py").is_file()
        origin = "praydog" if local else "Yeemo97"
        ref = UPSTREAM if local else PORT
        run("git", "init", "-q", repo)
        run("git", "remote", "add", "origin", f"https://github.com/{origin}/REFramework.git", cwd=repo)
        run("git", "fetch", "--filter=blob:none", "--tags", "origin", ref, cwd=repo)
        run("git", "checkout", "--detach", ref, cwd=repo)
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo).decode().strip()
        if head != ref:
            raise RuntimeError("Unexpected source revision")
        run("git", "submodule", "update", "--init", "--recursive", "--jobs", "4", cwd=repo)
        if local:
            for f in ("src/HuawuI18NCore.hpp", "dev/apply_huawu_i18n.py", "dev/verify_huawu_dll.py"):
                shutil.copyfile(BASE / f, repo / f)
            shutil.copytree(BASE / "src/huawu_dict", repo / "src/huawu_dict")
        run(sys.executable, "-X", "utf8", "dev/apply_huawu_i18n.py", cwd=repo)
        env = dict(os.environ, CL="/utf-8")
        run("cmake", "-S", ".", "-B", "build", "-G", generator, "-A", "x64",
            "-DCMAKE_BUILD_TYPE=Release", "-DDEVELOPER_MODE=ON", "-DCMAKE_POLICY_VERSION_MINIMUM=3.5",
            cwd=repo, env=env)
        run("cmake", "--build", "build", "--config", "Release", "--target", "REFramework", cwd=repo, env=env)
        dll = repo / "build/bin/REFramework/dinput8.dll"
        run(sys.executable, "-X", "utf8", "dev/verify_huawu_dll.py", dll, cwd=repo)
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
            z.write(dll, "dinput8.dll")
            z.writestr("reframework_revision.txt", head + "\r\n")
        print("DLL SHA256", hashlib.sha256(dll.read_bytes()).hexdigest())
        print("Created", output)


if __name__ == "__main__":
    main()
