# Export Talon’s help scope

Say **export help scope** to open the active Talon scope in a new, unsaved VS
Code Markdown editor. The report captures the app or window you were in when
you spoke, before Talon switches to VS Code. It uses level-two headings for
Scope, Modes, Tags and Misc, and follows the overlay’s value truncation setting
(`user.help_scope_max_length`).

Say **help scope** to show or hide the existing overlay instead. Exporting does
not toggle the overlay, use the clipboard, or paste into an existing editor or
terminal.

## Command-help exports

The same destination is used for Talon's command help. Say **export help active**
for enabled rules, **export help context** for every browsable context,
or **export help context <context>** for one context. Search variants are
**export help search <text>**, **export help active search <text>**, **export help clip
search**, and **export help this search**. Clipboard and selection text
are captured before VS Code receives focus.

Prefix list-based help commands with `export`, including alphabet,
symbols, language keywords, formatters and operators. While a Talon help
overlay is open, **export help current** exports its complete current list,
search, context, or chooser; pagination does not limit the report. Reports are
snapshots of the source application's active scope, rendered as literal
Markdown, and are not written to disk automatically.

## Setup

1. Install the [Command Server extension](https://marketplace.visualstudio.com/items?itemName=pokey.command-server) in VS Code.
2. Copy the [local companion extension](../apps/vscode/help-scope-extension/)
   into your VS Code user extensions directory as
   `talon-local.talon-help-scope-0.0.1`. On Windows, the parent directory is
   typically `%USERPROFILE%\.vscode\extensions`.
3. Reload the VS Code window and leave a window open when exporting.

If the export fails, check that VS Code is open and both extensions are
enabled in the destination window. The command does not launch VS Code or fall
back to pasting the report.
