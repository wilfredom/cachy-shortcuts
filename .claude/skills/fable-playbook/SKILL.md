---
name: fable-playbook
description: What cachy-shortcuts adds to a general working method (a public repo, packaged installs, checks, usage limits). Load before any multi-step build, fix, audit or review.
---

# Fable playbook

This file holds what the code and the docs can't tell you about working in cachy-shortcuts: where the usual move is the
wrong one, what has to be true before a task counts as done, and which decisions belong to Will. `limits.md`, beside it,
covers the two limits that can end a session early. When they disagree, `CLAUDE.md` wins.

## Before the first edit

1. This repo is public. Read the whole diff for a home path, a host name or a line of a real config before every push.
2. Say on the first line what the change does for Will: a binding that is read or written correctly on a real
   compositor. A refactor or a docstring does neither.
3. Write down what will be true when the task is done and the command that will show it. A request names a deliverable,
   and the outcome behind it usually carries a requirement or two that the request left out.
4. Read the model and both usage windows before you offer or write a plan, and again at each commit
   (`limits.md`).

## Where the usual move is wrong

| You're about to | What happens here | Do this |
|---|---|---|
| Copy a laptop's real config into `tests/fixtures/` | Anyone can read this repo, and a real config names paths, apps and hosts | Cut the few lines that show the grammar, and invent the rest |
| Call a fix delivered once it's merged | The laptops run a locally built package, so `main` changes nothing there | Say in the report that the package has to be rebuilt with `makepkg -si`, and on which laptop. The version can't tell you if it was: it has been `0.1.0` throughout |
| Add a spelling of a key inside a backend | Conflict detection and search both compare the canonical `Chord`, so a spelling they don't know fails without an error | Add it to `normalize.py`, with a test in every dialect that can write it |
| Prove a write by finding the binding in the file | A later `unbind` in Hyprland, or an earlier bind on the same keys in mango, means it's there and never fires | Assert on what the merged read returns, not on the text of the file |

## Planning here

- **Hard to undo:** the canonical spelling of a `Chord`, the layout of the backups under
  `~/.local/share/cachy-shortcuts/`, and the marker comments that make `install-hotkey` safe to repeat. Write out the
  alternatives for those, and record the ones you rejected, each with its reason.
- **Will's to decide:** any write to a real machine. In a session on a laptop, `doctor` and `list` are the commands that
  change nothing. Put every open question into one message with the recommended option first, and name in the report any
  default you took.
- **Steps:** each one is a change, its check and a commit, so a session that dies after any of them loses nothing. Take
  one item from end to end before you run a batch.
- **A second reader:** a plan that's hard to undo is worth one fresh reviewer. Will hasn't agreed to that for this repo,
  so ask before the first one. Give a `general-purpose` Agent on `model` `opus` the request in Will's words and the path
  of the plan or the diff, and ask only for the gaps that would change the outcome. Check its riskiest claim yourself,
  and stop after one round.

## Checking your own work

1. **The request:** take it clause by clause and point at where each one is met. A clause that was quietly dropped
   passes every test, so this is the check that finds it.
2. **The run:** `python3 -m pytest -q` passed 480 tests in 2.5 seconds with no install on 2026-12-22. It can't import
   the GTK files, so an overlay change stays unverified until it runs on a laptop.
3. **Breaking it:** revert the fix and confirm that the check fails, then try what breaks changes here: a config with an
   include, a binding that is disabled, a comment that holds a brace, and a file with no trailing newline. For a change
   to `render`, an untouched binding must come back byte for byte. For one to `editor.py` or `backup.py`, make the write
   fail once and see the old file return.
4. **The neighbours:** a change isn't finished while another file still describes the old behaviour. Here that means
   `README.md`, the docstring of the backend that parses the grammar, and the table of modules in `CLAUDE.md`.
5. **The report:** say which claims you ran, which you read and which you inferred, and mark as unverified or cut the
   ones with nothing behind them.

## Hand-offs

Work crosses these on its way in or out, and each side assumes that the other one checks.

- **cachy-stuff** plans to hand this tool a list of bindings through an `apply` command. That command isn't in `cli.py`
  yet (2026-12-22), so nothing may assume it.
- **The compositors** change their grammar between versions. Check a new form against the compositor's own source or
  docs, and note the version in the backend's docstring.

## When the task is an audit or a review

Most defects sit where one part hands work to another, so list those hand-offs first and treat the list as the scope. At
each one, compare what the doc says, what the code does and what the live state shows. A difference is a finding once
you've reproduced it, and only plausible until then. Rank the findings by what could damage a config file, then by what
could hide a conflict, end with what you didn't check, and record all of it before you fix anything, since a fix made
halfway hides the finding.

## When stuck

Put a copy of the config that fails in a folder and run `XDG_CONFIG_HOME=<folder> python3 -m cachy_shortcuts.cli doctor`
first. It lists the files it read, the number of bindings and the conflicts. After three attempts that end "still
broken", stop changing code, write down the assumption all three shared, and test that assumption on its own. If it
holds, ask Will one question that separates the explanations still standing.
