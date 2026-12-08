# Export Talon help to Markdown

## Goal

Add Markdown exports for the Talon help system, starting with commands
available in the current scope. Keep the overlays and their existing phrases
unchanged. As with [help scope export](../docs/talon-help-scope-export.md), each
export should open a new, unsaved Markdown document in VS Code; it should not
write a file to disk automatically.

## What already lists active commands?

Say **help active**. It opens a context chooser for currently enabled commands.
In contrast, **help context** includes inactive contexts, and **help active
search** searches only enabled commands. **Help scope** reports modes, tags and
other scope values, not command rules.

In [help.py](../../core/help/help.py), the enabled view checks both
`registry.last_active_contexts` and membership in `registry.commands`. Reuse
that distinction: a context matching the current app does not by itself mean
every rule in it is enabled. Verify the installed Talon registry contract,
including overridden phrases and generated contexts, before relying on it.

## Export command inventory

These are the content-producing commands in [help.talon](../../core/help/help.talon)
and their proposed counterparts. Put the fixed word `export` before free-form
text so the text capture cannot consume it.

| Existing help | Proposed export | Content |
| --- | --- | --- |
| `help active` | `help active export` | All enabled command rules and their scripts, grouped by context, not just the chooser or current page. |
| `help context` | `help context export` | All browsable contexts and their commands, with active status distinguished where applicable. |
| `help context <context>` | `help context export <context>` | The selected context using the existing context list and selection semantics. |
| `help search <text>` | `help search export <text>` | Search results across all browsable contexts. |
| `help active search <text>` | `help active search export <text>` | Search results restricted to enabled commands in the source scope. |
| `help clip search`, `help this search` | Append `export` to each | Read the clipboard or selection before switching apps; use the text only as the search query. |
| `help help` | `help help export` | The ordinary search for `help`, not a separately maintained command list. |
| `help alphabet`, `help symbols`, `help numbers`, `help punctuation`, `help modifier`, `help special keys`, `help function keys`, `help arrows` | Append `export` to each | Active list mappings and their descriptions. |
| `help snip`, `help keywords`, `help keywords unprefixed`, `help common methods`, `help pairs` | Append `export` to each | Active list mappings, including language-specific values. |
| `help edit actions`, `help edit modifiers`, `help edit repeatable modifiers`, `help customize`, `help websites`, `help search engines` | Append `export` to each | Active list mappings and their descriptions. |
| `help operators` | `help operators export` | Operators implemented for the active language, with spoken prefixes, displayed text or descriptions, and the function-call marker. |
| `help formatters` / `help format` / `format help`; `help re formatters` / `help re format` | Append `export` to each alias | The appropriate formatter list, including the prose formatter marker and legend. |
| `help scope` | `help scope export` (already exists) | Leave its output unchanged; reuse its VS Code hand-off. |

Cover the workflow commands in [help_open.talon](../../core/help/help_open.talon)
with one overlay-only **help current export** command: export the full current
list, search, selected context or context view after any navigation, selection,
return or refresh. Do not add separate exports that turn pages, reset the view
or close it. Likewise, **scope hide/close** in
[help_scope_open.talon](../../core/help/help_scope_open.talon) has no report of
its own. Check the dictation-mode equivalents of **help active** and **help
context** in [help_dictation.talon](../../core/help/help_dictation.talon).

Application-specific shortcuts such as Neovim’s **help hunt**, Positron or
RStudio’s **help that**, and **magit help** open external help systems rather than
Talon help reports. They have no shared Talon data source and are outside this
implementation; exporting their content would need separate app integrations.

## Implementation sequence

1. **Deliver active commands first.** Extract a read-only command snapshot from
   the registry logic in [help.py](../../core/help/help.py), separate from the
   overlay’s cache, tags and pagination. Group by full context identity so
   similarly named contexts and distinct rules are not lost. Snapshot and format
   synchronously in the originating context before activating VS Code.
2. **Reuse the existing delivery path.** Make the hand-off in
   [help_scope_export.py](../help_scope_export.py) accept any prepared help
   report and reuse the [VS Code companion](../apps/vscode/help-scope-extension/).
   Keep its destination-window check and failure notification. Do not add a
   keystroke or clipboard insertion fallback. Explicitly retest the
   cross-application hand-off, which was not confirmed during scope-export
   development.
3. **Add context and search exports.** Share the chooser and search data logic
   without resetting the overlay or touching its globals. Make search use its
   supplied query and a local token intersection: the current helper reads a
   global and can mutate an indexed set in place. Preserve matching semantics
   and deterministic ordering; report empty input and no matches clearly.
   Check that named context lookup works without opening an overlay first.
4. **Add list, formatter and operator exports.** Use the active Talon list
   getter and declaration descriptions; use the same formatter sources as the
   voice rules. Split operator collection from its GUI pagination and retain the
   no-operators case. Export all entries, not just the visible page.
5. **Add current-view export and document the phrases.** Preserve navigation
   state. Use level-two report headings as in the existing scope export, and
   render rules and values safely as literal Markdown text or code, handling
   backticks, multiline scripts and characters such as `<`, `|` and `*`.
   Document the commands and prerequisites in [my-config/docs/](../docs/).

## Validation and rollback

- Compare exported active rules with **help active** and the registry from a
  VS Code editor, its integrated terminal and a different app. Check modes,
  tags, overlapping phrases, and that the document describes the source scope
  even when VS Code takes focus. Confirm a new unsaved Markdown editor opens.
- Compare every family with the corresponding overlay, including all pages,
  empty lists, missing operator implementations, multiline scripts, duplicate
  context labels, and repeated searches that must not change later results.
- Check phrase matching for the old phrases, aliases, dictation-mode entry
  points and text captures. Verify the unavailable-server path reports failure
  without typing into the shell, an existing editor or another app.
- Run the pre-edit hook and repository gates described in
  [AGENTS.md](../../AGENTS.md), plus the Talon reload check after code changes.
  To roll back, remove the new export rules and report-specific changes while
  keeping the original scope export, companion extension and overlays working.
