---
name: fable-playbook
description: Planning, step-cutting and proof rules for cachy-shortcuts, the keybinding reader and writer for COSMIC, niri, Hyprland and mango, with the places where the usual fix is wrong. Use for multi-step work in cachy-shortcuts, for an audit or review of it, and before any change to a backend, `normalize.py`, `editor.py`, `backup.py` or the GTK overlay.
---

# Fable playbook: cachy-shortcuts

CLAUDE.md describes the architecture and wins on any conflict. This file adds the judgment calls:
how to cut the work, where a sensible-looking move is wrong here, and what proves a change. The
stake to keep in mind is that this tool edits a live compositor config. A bad write can leave
someone without a working keyboard shortcut to fix it with.

## Plan

- **Write the outcome first.** One sentence, "when this is done, X is true and the user can do Y",
  and the command that will show it. If the outcome names an effect on screen or a chord that
  fires, part of the proof needs a real Wayland session: say so in the plan.
- **Place the change before you write it.** New spelling: `normalize.py`. Format knowledge: one
  backend. Behaviour of the form or the list: `form_model.py` or `viewmodel.py`. A write rule: an
  overridable hook on `backends/base.py`, before a special case in `editor.py`.
- **Read the tests of that layer first**, and the fixture tree they load. The fixtures are whole
  configs, so they show the cases that the parser already has to survive.
- **Prove it on one backend, then carry it to the others.** COSMIC is the one in daily use, so
  start there unless the change is about another compositor. A change to the shared contract is
  done when all four still pass.
- **Write steps for the executor.** Under `opusplan`, Sonnet runs the plan without the reasoning
  behind it. Each step names the file, the command and the expected output, and leaves no design
  choice open.

## Where the usual fix is the wrong one

| Situation | The move that looks right | What to do here |
|---|---|---|
| A key or modifier spelling is not recognised | Handle it in the backend that met it | Add it to the tables in `normalize.py`. A spelling that does not collapse makes conflict detection pass and search miss, with no error |
| KDL or RON parsing gets awkward | Bring in a parser library | Extend the scanner in `backends/_kdl.py`. A tree loses the character spans that the surgical write depends on, and the CLI has no runtime dependencies on purpose |
| An edit reformats a line | Accept it, the binding is the same | It is a bug. `render` keeps the original spelling when the chord is unchanged, and `extras` carries what must survive the round trip |
| A span is off after a non-ASCII comment | Convert to byte offsets | Offsets are characters in the decoded text, everywhere |
| A COSMIC default needs to change | Edit the system `defaults` file | Write an override into the user's `custom`. `editor._target_file` already does it |
| Hyprland loads `hyprland.lua` | Edit `hyprland.conf` beside it | Refuse. The `.conf` is ignored by the compositor, so the write would succeed and do nothing |
| The Hyprland version cannot be read | Fall back to the older grammar | Use the newest. On 0.53 and later the old window rule fails to parse |
| The same chord appears twice | Report a conflict | Check the scope first. A `submap` may reuse a chord, and a disabled binding does not count |
| A GTK file misbehaves | Fix it in the GTK file | Move the decision into the headless model and test it there. Keep the GTK side a translation |
| `docs/overlay-preview.html` disagrees with the overlay | Update it | Leave it. It is a sketch of the first design |

## Failures that a green run hides

- **The GTK files are never imported by the suite.** `pytest` can be green with a broken overlay.
  In a container the most you can do is
  `python -m py_compile cachy_shortcuts/ui/{overlay,binding_form,chord_field,_layershell}.py`. Report
  it as "compiled, not run".
- **A write test without the `isolated_backups` fixture** still passes, and leaves snapshots in the
  real `~/.local/share/cachy-shortcuts/`. Any test that reaches `editor` or `backup` needs it, and a
  `<backend>_rw` copy of the config.
- **A binding can be in the file and never fire**: a later `unbind`, or an earlier mango bind on the
  same keys. Assert on what the merged read returns, not on the text of the file.
- **A new test that passes without the fix proves nothing.** Revert the fix once and see it fail.
- **An installed package lags the checkout**, and its version says nothing: it has been `0.1.0`
  throughout. Before you chase a bug seen on a machine, rebuild with `makepkg -si` and try again.

## Proof by artefact

| You changed | It is proven when |
|---|---|
| `normalize.py` | A test shows the new spelling and an old one give the same `Chord`, and the suite passes |
| A backend's `parse` or `render` | An unchanged binding re-renders byte for byte from the fixture, and an edit moves nothing else |
| `editor.py` or `backup.py` | The matching `tests/test_editor.py` class passes, with one case where the write fails and the file comes back as it was |
| `form_model.py` or `viewmodel.py` | A headless test covers the behaviour |
| A GTK file | It compiles here, and someone ran `cachy-shortcuts doctor` and `cachy-shortcuts overlay` in a real session |

The whole suite takes about 5 seconds (480 tests, 2026-12-23), so run all of it. There is no CI:
that run is the only gate, and its output belongs in the pull request.

## Decide, ask, or carry on

- Easy to reverse (a message, a label, overlay styling): take the conventional default and name it
  in the report.
- Ask Will before you change what a write may touch, the shape of `Chord` or the backend contract,
  a default key, or the schema of a future `bindings.toml`. Other code and other machines key on
  those. Put every open question in one message, the recommended option first.
- `apply --from <file>` does not exist (checked 2026-12-23). Its schema is an open decision that
  belongs to `cachy-stuff`. Do not invent one here.
- An old note, a plan or another agent's warning was true on its date. Check it against the code,
  then act on what you find.
- Finish the whole request. A second bug gets one line in the report, not a place in the same diff.

## An audit or a review

Start where a mistake costs most: a write that lands in the wrong file, a rollback that does not
restore, a chord that fails to collapse, a scope that hides a conflict. Mark each finding "verified"
(a failing test or a command showed it) or "plausible" (you read the mechanism). Finish the list
before you fix anything, and say what you did not check.

## The report

The first line is what now works, or what someone must do in a real session. Separate what you ran
from what you read. When a step needs a machine, give the minutes a person will spend on it apart
from your own time.

After three attempts that end "still broken", stop changing code. Write down the assumption that all
three shared, test it directly, and then ask one diagnostic question.

## Keeping this file current

Fitted on 2026-12-23 to Opus 5.6 (plans) and Sonnet 5.6 (executes). Audit it again at the next model
release. General advice such as "double-check your work" is left out on purpose: Opus does it
unprompted, and a named check is worth more to Sonnet. When a real failure gets through, add the
check that would have caught it.
