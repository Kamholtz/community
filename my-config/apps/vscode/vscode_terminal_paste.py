from talon import Context, actions

ctx = Context()
ctx.matches = r"""
os: windows
app: vscode
win.title: /^wsl -/
win.title: /^powershell -/
"""


@ctx.action_class("edit")
class EditActions:
    def paste():
        # VS Code's paste-to-insert threshold is 0, so even short commands
        # like "ls -a" can reach edit.paste() via clipboard-backed insertion.
        # Ctrl+V can reach the shell as ^V; Ctrl+Shift+V pastes in the terminal.
        actions.key("ctrl-shift-v")
