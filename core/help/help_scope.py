from typing import Optional

from talon import Context, Module, actions, imgui, scope, settings, ui

ctx = Context()
mod = Module()
mod.tag("help_scope_open", "tag for showing the scope help gui")

mod.setting(
    "help_scope_max_length",
    type=int,
    default=50,
)


@imgui.open(x=ui.main_screen().x)
def gui(gui: imgui.GUI):
    gui.text("Scope")
    gui.line()
    for heading, lines in scope_sections():
        gui.spacer()
        gui.text(heading)
        gui.line()
        for line in lines:
            gui.text(line)
    gui.spacer()
    if gui.button("scope close"):
        actions.user.help_scope_toggle()


def scope_sections():
    yield "Modes", sorted(scope.get("mode"))
    yield "Tags", sorted(scope.get("tag"))
    yield "Misc", misc_scope_lines()


def misc_scope_lines():
    ignore = {"main", "mode", "tag"}
    keys = {*scope.data.keys(), *scope.data["main"].keys()}
    for key in sorted(keys):
        if key not in ignore:
            yield from value_lines(key, scope.get(key), ignore)


def value_lines(path: str, value, ignore: Optional[set[str]] = None):
    if isinstance(value, dict):
        if not ignore:
            ignore = set()
        for key in value:
            if key not in ignore:
                p = f"{path}.{key}" if path else key
                yield from value_lines(p, value[key])
    elif value:
        yield f"{path}: {format_value(value)}"


def format_value(value):
    if isinstance(value, (list, set)):
        value = ", ".join(sorted(value))
    setting_max_length = settings.get("user.help_scope_max_length")
    if isinstance(value, str) and len(value) > setting_max_length + 4:
        return f"{value[:setting_max_length]} ..."
    return value


@mod.action_class
class Actions:
    def help_scope_toggle():
        """Toggle help scope gui"""
        if gui.showing:
            ctx.tags = []
            gui.hide()
        else:
            ctx.tags = ["user.help_scope_open"]
            gui.show()
