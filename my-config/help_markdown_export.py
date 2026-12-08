"""Markdown snapshots for Talon's built-in help views.

The snapshot is prepared before the VS Code hand-off, so it describes the
calling application's scope rather than VS Code's scope.
"""

import re

from talon import Module, actions, app, registry

from ..core.help import help as help_module

mod = Module()


def literal(value) -> str:
    """Render a value as literal Markdown without table/HTML interpretation."""
    return str(value).replace("\\", "\\\\").replace("`", "\\`").replace("\n", "\\n")


def code_block(value: str) -> str:
    # Four backticks permit ordinary triple-backtick scripts to remain literal.
    return "````text\n" + value.rstrip() + "\n````"


def command_snapshot(enabled_only=False):
    """Return browsable commands keyed by their complete registry context name."""
    active_contexts = registry.last_active_contexts
    contexts = []
    for context_name, context in registry.contexts.items():
        if not context_name.endswith(".talon"):
            continue
        commands = []
        for alias, command in context.commands.items():
            if enabled_only and alias not in registry.commands:
                continue
            commands.append((str(command.rule.rule), command.script.code))
        if commands:
            contexts.append(
                (context_name, context in active_contexts and any(
                    alias in registry.commands for alias in context.commands
                ), sorted(commands))
            )
    return sorted(contexts, key=lambda item: item[0])


def command_sections(contexts):
    sections = []
    for context_name, active, commands in contexts:
        status = "active" if active else "inactive"
        lines = [f"## {literal(context_name)} ({status})"]
        for rule, script in commands:
            lines.append(f"### `{literal(rule)}`")
            lines.append(code_block(script))
        sections.append("\n\n".join(lines))
    return sections


def report(title, sections):
    body = sections or ["No matching entries."]
    return "\n\n".join([f"# Talon help: `{literal(title)}`", *body]) + "\n"


def export_commands(enabled_only=False):
    title = "Active commands" if enabled_only else "Contexts and commands"
    actions.user.help_open_report(report(title, command_sections(command_snapshot(enabled_only))))


def export_context(context_name):
    matches = [item for item in command_snapshot() if item[0] == context_name]
    actions.user.help_open_report(report("Context", command_sections(matches)))


def export_search(phrase, enabled_only=False):
    tokens = {token for token in phrase.lower().split() if token}
    if not tokens:
        actions.app.notify("Help export needs a search phrase.")
        return
    matches = []
    for context_name, active, commands in command_snapshot(enabled_only):
        filtered = [
            command for command in commands
            if tokens <= {token.lower() for token in re.split(r"\W+", command[0]) if token}
        ]
        if filtered:
            matches.append((context_name, active, filtered))
    actions.user.help_open_report(report(f"Search: {literal(phrase)}", command_sections(matches)))


def export_list(list_name, title=None, extra=None):
    values = actions.user.talon_get_active_registry_list(list_name)
    desc = registry.decls.lists[list_name].desc
    lines = [f"## {title or literal(list_name)}"]
    if desc:
        lines.extend(["", literal(desc)])
    if extra:
        lines.extend(["", literal(extra)])
    for spoken, value in sorted(values.items()):
        lines.append(f"- `{literal(value)}`: `{literal(spoken)}`")
    actions.user.help_open_report(report(title or list_name, ["\n".join(lines)]))


def export_formatters(values, reformat):
    title = "Re-formatters" if reformat else "Formatters"
    lines = [f"## {title}"]
    for spoken, value in sorted(values.items()):
        lines.append(f"- `{literal(value)}`: `{literal(spoken)}`")
    lines.append("\n`*` prose formatter")
    actions.user.help_open_report(report(title, ["\n".join(lines)]))


def operator_lines():
    try:
        operators = actions.user.code_get_operators()
    except NotImplementedError:
        return None
    lines, function_marker = [], False
    for name, prefix in [("array", "op"), ("assignment", "op"), ("lambda", "op"), ("math", "op"), ("pointer", "op"), ("math_comparison", "is"), ("bitwise", "bit | bitwise")]:
        found = False
        for spoken, operator_text in sorted(actions.user.talon_get_active_registry_list("user.code_operators_" + name).items()):
            if operator_text not in operators:
                continue
            implementation = operators[operator_text]
            if isinstance(implementation, str):
                rendered = implementation
            elif doc := getattr(implementation, "__doc__", None):
                rendered = doc.strip()
            else:
                rendered, function_marker = "*", True
            if not found:
                lines.extend([f"### {name} operators", ""])
                found = True
            lines.append(f"- `{prefix} {literal(spoken)}`: `{literal(rendered)}`")
    if function_marker:
        lines.append("\n`*` operator is implemented as a function call and cannot be displayed")
    return lines


@mod.action_class
class Actions:
    def help_markdown_active_export():
        """Export command rules currently enabled in the originating scope."""
        export_commands(True)

    def help_markdown_context_export():
        """Export all browsable Talon command contexts."""
        export_commands()

    def help_markdown_context_named_export(context_name: str):
        """Export one selected Talon command context."""
        export_context(context_name)

    def help_markdown_search_export(phrase: str, enabled_only: bool = False):
        """Export matching Talon command rules."""
        export_search(phrase, enabled_only)

    def help_markdown_list_export(list_name: str, title: str = None):
        """Export an active Talon list and its declaration description."""
        export_list(list_name, title)

    def help_markdown_formatters_export(values: dict, reformat: bool):
        """Export formatter mappings."""
        export_formatters(values, reformat)

    def help_markdown_operators_export():
        """Export operators supported by the active language."""
        lines = operator_lines()
        if lines is None:
            lines = ["No active programming language has operator support."]
        actions.user.help_open_report(report("Operators", ["\n".join(lines)]))

    def help_markdown_current_export():
        """Export the full current built-in help view without changing it."""
        if help_module.gui_list_help.showing:
            export_list(help_module.selected_list)
        elif help_module.gui_operators.showing:
            Actions.help_markdown_operators_export()
        elif help_module.gui_formatters.showing:
            export_formatters(help_module.formatters_words, help_module.formatters_reformat)
        elif help_module.gui_context_help.showing:
            if help_module.selected_context:
                export_context(help_module.selected_context)
            elif help_module.search_phrase is not None:
                export_search(help_module.search_phrase, help_module.show_enabled_contexts_only)
            else:
                export_commands(help_module.show_enabled_contexts_only)
        else:
            app.notify("Open Talon help before exporting the current view.")
