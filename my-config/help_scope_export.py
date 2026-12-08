import logging

from talon import Module, actions, app, cron, ui

from ..core.help.help_scope import scope_sections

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
    logger.exception("Could not export Talon help scope to VS Code")
    app.notify("Scope export failed. Check VS Code and its scope export extension.")


@mod.action_class
class Actions:
    def help_scope_export():
        """Open a snapshot of the active Talon scope in an untitled VS Code editor."""
        sections = ["## Scope"]
        for heading, lines in scope_sections():
            sections.append("\n".join([f"## {heading}", *lines]))
        report = "\n\n".join(sections) + "\n"

        try:
            if actions.user.command_server_directory() == "vscode-command-server":
                open_report(report, ui.active_window())
                return

            vscode = actions.user.get_running_app(
                "code.exe" if app.platform == "windows" else "Code"
            )
            actions.user.switcher_focus_app(vscode)
            window = ui.active_window()
            # Let VS Code restore keyboard focus before triggering its RPC shortcut.
            cron.after("250ms", lambda: open_report(report, window))
        except Exception:
            report_failure()
