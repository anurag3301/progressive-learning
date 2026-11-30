' Starts the Progressive Learning course server and the render window, hidden.
' Lives in the repo; the Startup-folder shortcut made by install_autostart.py points here.
' Paths are found at run time, so nothing in this file depends on where the repo is.
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
here = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = fso.GetParentFolderName(here)
sh.Run "pyw.exe """ & here & "\server.py""", 0, False
' fetch the VPS's nightly work; if videos need rendering, show a window that asks first
sh.Run "pyw.exe """ & here & "\render_window.py""", 0, False
