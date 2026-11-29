"""Start the course server automatically when you log in to Windows.

  python course/install_autostart.py            install (or update after moving the repo)
  python course/install_autostart.py --remove   uninstall

Everything lives in this repo: course/start_server.vbs starts `pyw course/server.py`
hidden. The only thing written outside the repo is a shortcut to that script,
"Progressive Learning.lnk", in your Startup folder. Re-run this after moving the repo.
Log (when started hidden): temp/course/server.log.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAUNCHER = HERE / "start_server.vbs"
STARTUP = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
LINK = STARTUP / "Progressive Learning.lnk"
OLD = STARTUP / "ProgressiveLearning.vbs"          # older installs wrote a full script here


def ps_quote(s):
    return "'" + str(s).replace("'", "''") + "'"


def main():
    if os.name != "nt":
        sys.exit("Windows only (use a systemd user unit on Linux)")
    for f in (OLD, LINK):
        if f.exists():
            f.unlink()
    if "--remove" in sys.argv:
        print(f"removed {LINK}")
        return
    wscript = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "wscript.exe"
    ps = (
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut(" + ps_quote(LINK) + ");"
        f"$s.TargetPath = {ps_quote(wscript)};"
        f"$s.Arguments = '\"' + {ps_quote(LAUNCHER)} + '\"';"
        f"$s.WorkingDirectory = {ps_quote(HERE.parent)};"
        "$s.Description = 'Progressive Learning course server';"
        "$s.Save()"
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], check=True)
    print(f"installed {LINK}\n  -> {LAUNCHER}\n  open: http://127.0.0.1:8377/")


if __name__ == "__main__":
    main()
