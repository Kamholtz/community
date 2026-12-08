import logging
import os

from talon import Module, actions, app, cron, ui

from ..core.help.help_scope import scope_sections
from ..core.windows_and_tabs.windows_and_tabs import is_window_valid

mod = Module()
logger = logging.getLogger(__name__)


def open_report(report: str, window: ui.Window):
    try:
        if (
            ui.active_window() != window
            or actions.user.command_server_directory() != "vscode-command-server"
        ):
            raise RuntimeError("Could not establish a VS Code destination")
        actions.user.vscode_with_plugin_and_wait("talon-help-scope.openReport", report)
    except Exception:
        report_failure()


def report_failure():
    logger.exception("Could not export Talon help to VS Code")
    app.notify("Help export failed. Check VS Code and its scope export extension.")


@mod.action_class
class Actions:
    def help_open_report(report: str):
        """Open a prepared Talon help report in an untitled VS Code editor."""
        try:
            try:
                in_vscode = actions.user.command_server_directory() == "vscode-command-server"
            except NotImplementedError:
                in_vscode = False
            if in_vscode:
                open_report(report, ui.active_window())
                return

            windows = [
                window for window in ui.windows()
                if window.app and is_window_valid(window)
                and (
                    os.path.basename(window.app.exe).lower() == "code.exe"
                    if app.platform == "windows"
                    else window.app.name == "Code"
                )
            ]
            if not windows:
                raise RuntimeError("No focusable VS Code window found")
            window = windows[0]
            actions.user.switcher_focus_window(window)
            # Let VS Code restore keyboard focus before triggering its RPC shortcut.
            cron.after("250ms", lambda: open_report(report, window))
        except Exception:
            report_failure()

    def help_scope_export():
        """Open a snapshot of the active Talon scope in an untitled VS Code editor."""
        sections = ["## Scope"]
        for heading, lines in scope_sections():
            sections.append("\n".join([f"## {heading}", *lines]))
        report = "\n\n".join(sections) + "\n"

        actions.user.help_open_report(report)
