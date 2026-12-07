---
name: myl7-sync-claude-skills
description: Audit personal skills in ~/.agents/skills and ~/.claude/skills, share selected skills with Claude Code through symlinks, and clean up stale records on request.
---

# Share personal skills with Claude Code

Keep the shared copy in `~/.agents/skills/<name>`.
[Claude Code](https://code.claude.com/docs/en/skills) reads personal skills from `~/.claude/skills/`. Give it a same-name link to the shared copy.
[Cursor](https://cursor.com/docs/skills) already reads the local user's `~/.agents/skills/`.

## Audit before making changes

1. Check that you can list and inspect both roots. If either is missing or unreadable, report the path and stop.
2. List immediate children without following symlinks. Include this skill. Skip Claude's reserved `synced` entry, in any capitalization, before inspecting it. Never create a Claude link or edit a record for that reserved name.
3. Match entries by exact name. Read each real directory's `SKILL.md` for its description. Report unreadable skills, unexpected file types, and broken or misdirected links. Leave those entries in place.
4. Report shared skills, separate copies, names that need a decision, and stale records in each metadata file. For an audit request, finish here. For a cleanup request, proceed only to stale records.

A skill is shared when the agents entry is a real directory and the Claude entry is a symlink that resolves to that exact directory.
For example, a Claude link named `lint` that points to the agents directory `format` needs attention even though the target exists.

## Choose what to share

Read `~/.agents/skill-sync/decisions.json` before asking about a name.
A missing file means there are no saved decisions.
Use the following choices for readable skill directories.

| Entries with this name | Choices for this sync | Saved decision for keeping copies separate |
| --- | --- | --- |
| Agents directory only | Share it with Claude, or keep it in agents only. | `agents_only_skills` |
| Claude directory only | Move it to agents and share it, or keep it in Claude only. | `claude_only_skills` |
| A real directory on each side | Share the agents copy, share the Claude copy, or keep both separate. | `separate_pairs` |
| Agents directory and correct Claude link | Already shared. | None |

Reuse the saved choice while the entries still match its row.
If the arrangement changes, present the current entries and ask for a new decision before replacing a copy.
Older files can have a `claude_only_skills` record for two separate directories. Leave that pair in place unless the user asks to reconsider it.
If the user wants both same-name skills shared, ask which one to rename and what name to use.

For an undecided pair, show both paths and the differences that matter, including scripts and other supporting files.
In a write-mode sync, the user's choice authorizes the corresponding operation.
If the user already specified the copy to share, use that choice.

## Apply and verify each choice

Recheck both paths before acting. If either copy changed since the comparison, report the change and leave that name pending.

If the user chose separation, leave the directories in place, save the decision, and finish that name.
For sharing, follow these steps.

1. If the user chose the Claude copy, stage it outside both roots. Verify its files, permissions, and internal symlinks against the original.
2. Before replacing a directory on either side, move the displaced copy to a recoverable location outside both roots. Keep each backup until the final check succeeds.
3. Keep the selected agents directory in place, or install the staged Claude copy at the agents path. Create the relative Claude link `../../.agents/skills/<name>` only when its path is free.
4. Verify that the link resolves to the same-name real agents directory and that the selected contents survived. Clear the name's old separation decision, then remove the temporary copies.

On failure, stop work on that name. Report the surviving paths and retain the recoverable copies.

## Maintain the records

In `decisions.json`, keep the three lists of exact names sorted and unique.
Older files may omit `separate_pairs`.
Save a name in at most one list.

A decision is stale when the exact name is absent from both roots.
Count a broken link as present.
Also inspect the `skills` object in `~/.agents/.skill-lock.json`.
The installer can track skills in other locations. If a name is missing from both roots, verify its other installation locations before declaring its lock entry stale.
If you cannot verify them, report the candidate and keep the entry.

During an authorized sync or cleanup, remove confirmed stale records only after reporting them.
Recheck the candidate paths and reread the metadata immediately before writing.
Skip missing files during cleanup. Report unreadable or malformed metadata and leave the affected file untouched.
Preserve unrelated fields and records. Write changed files by atomic replacement, then reload them to verify the edit.
