# Export Talon’s help scope to VS Code

## Intent

Add a voice command (`help scope export`) that snapshots the scope of the app or window where the phrase was spoken and opens the report in a new, unsaved VS Code editor. Leave the `help scope` overlay unchanged.

## Implementation

The overlay and [export action](../help_scope_export.py) share the same section formatter. The installed VS Code New Untitled Text File command accepts a language but not document contents, so the export uses Command Server to call the [companion extension](../apps/vscode/help-scope-extension). The extension creates and shows the populated untitled document directly. There is no clipboard or palette fallback. Rollback also includes removing the installed companion extension.

## 1. Confirm the Talon data source

- The official [Talon extension guide](https://talonvoice.com/docs/reference/guide.extending.html) documents `@mod.action_class`, calling a custom action as `user.<action>()` from a `.talon` rule, and reading the active setting with `settings.get(name)`. Use those APIs for the export action and its truncation setting. The guide’s `@mod.scope` example defines and updates a custom scope; it does not enumerate the currently active scope.
- The official [Python API reference](https://talonvoice.com/docs/reference/python.html) does not list `scope.get()` or `scope.data`, and the [Commands reference](https://talonvoice.com/docs/reference/commands.html) points to the community repository for community commands. Treat the local overlay as the reference for reading scope, and verify those calls against the installed Talon version rather than assuming they are documented contracts.
- [`help scope`](../../core/help/help.talon) calls `user.help_scope_toggle()`. The action only shows or hides the IMGUI overlay and updates its control tag; it does not return text. The renderer in [help_scope.py](../../core/help/help_scope.py) builds the visible report directly from `talon.scope` and `talon.settings`. No screenshot, clipboard scrape or GUI toggle is needed to capture it.
- In the running Talon REPL, check `scope.get("mode")`, `scope.get("tag")`, `scope.data` (including `scope.data["main"]`), `scope.get(key)` for a representative key from each source, and `settings.get("user.help_scope_max_length")`. Compare the resulting report with the overlay in a normal editor and an integrated terminal. A successful runtime check confirms compatibility with the installed version, not public API support. Keep the overlay’s undocumented scope access in the shared helper.
- Capture and format synchronously inside the voice action, before focusing or launching VS Code. Check the effect of the overlay’s `user.help_scope_open` tag: export the actual active tags, including that tag if the overlay is already open, but don’t open the overlay to create it.

## 2. Share the report formatting

- Extract a helper from [help_scope.py](../../core/help/help_scope.py) that returns ordered sections and display lines. Let the existing GUI draw those sections and let the export action join them into plain text. Keep the GUI’s close button, lines and spacing out of the report.
- Preserve the display semantics: `Scope` heading; `Modes`, `Tags` and `Misc` sections; sorted modes, tags and top-level miscellaneous keys; merged key names from both sources resolved through `scope.get(key)`; the existing exclusions and omission of falsy leaf values; dotted paths for nested dictionaries; sorted list/set formatting and the configured truncation rule. Verify parity before adding any optional raw-data format.

## 3. Determine how to open a populated buffer

- Inspect the installed VS Code command server using the argument-capable, waiting RPC exposed by [vscode_command_client.py](../../apps/vscode/vscode_command_client.py). Check whether it exposes a command that opens an untitled document with content in one operation. The VS Code extension API to verify is `vscode.workspace.openTextDocument({ content, language: "plaintext" })` followed by `vscode.window.showTextDocument(document)`. These are extension APIs, not command IDs that Talon can invoke directly. Confirm which window receives the RPC before relying on it from another app.
- If no suitable RPC exists, prototype using the existing `workbench.action.files.newUntitledFile` route from [vscode.talon](../../apps/vscode/vscode.talon). Confirm editor readiness before inserting; `user.vscode_and_wait` does not guarantee completion when it falls back to the command palette. If the fallback cannot positively identify the new editor, prefer a small extension-side command rather than inserting into an unknown target.
- Use [vscode_terminal_paste.py](../apps/vscode/vscode_terminal_paste.py) as a regression reference, not as the writer. Its terminal override sends `Ctrl+Shift+V`; export must never paste into a shell, including when invoked from an integrated terminal. Prefer editor-targeted insertion. If the prototype uses the clipboard, verify that it restores the previous contents.
- Verify whether the existing VS Code activation path can focus or launch a window when invoked from outside VS Code. Keep the captured text unchanged during the hand-off. If the destination cannot be established, report the failure instead of sending keystrokes to the active app.

## Validation and rollback

- Compare the buffer with the overlay, including nested keys and a truncated value. Invoke from a VS Code editor, the integrated terminal and a different app; verify the report describes the original context, a fresh unsaved editor opens, and no existing editor or terminal receives the text. Repeat with the command server unavailable to verify the safe fallback or failure path.
- Before implementation, run the repository’s pre-edit hook. After implementation, run the configuration gates and Talon reload-error check described in [AGENTS.md](../../AGENTS.md). To roll back, remove the export phrase and action and revert the shared formatter extraction, leaving the original overlay behaviour intact.
