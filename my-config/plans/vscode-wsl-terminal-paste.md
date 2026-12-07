# VS Code terminal paste

Override Talon's paste action in VS Code on Windows when the window title
starts with `wsl -` or `powershell -`. Use Ctrl+Shift+V for clipboard-backed
insertion without changing the insertion threshold.

Validate that Talon reloads cleanly and that “lisa all” runs `ls -a` with the
terminal focused. To roll back, remove the paste override.
