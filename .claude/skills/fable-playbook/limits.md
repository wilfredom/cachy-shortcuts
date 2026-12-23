# Fable playbook: the two limits

Two limits can take a session away without an error message: the model answering can change, and the account's usage can
run out in the middle of a step. This page is the same in every repo that keeps its readings here, so carry a change to one
copy over to the others.

## The model

This command prints the model that served the last turn and the tokens it had in front of it.

```
jq -rs 'map(select(.type=="assistant" and .message.usage))|last|.message|[.model,(.usage|(.input_tokens//0)+(.cache_read_input_tokens//0)+(.cache_creation_input_tokens//0))]|@tsv' ~/.claude/projects/*/"$CLAUDE_CODE_SESSION_ID".jsonl
```

The conversation stays on the model Will picked, from the plan to the merge. A change in the middle starts the cache again
and can lose the reasoning behind the plan, as it does from Opus 5.6 to Sonnet 5.6. When a fallback, a setting or a pick
that nobody announced has changed it, stop there, say it on the first line, and let Will choose before you write or judge
anything more.

In a thread of a claude.ai project the conversation is kept outside the container, and the command ends in "No such file or
directory". Take the model from `last_served_model` in `get_session` and the tokens from `context_usage` beside it, and
read a 0 there as unknown.

## The usage windows

Every session on Will's account draws on the same two windows, one of five hours and one of a week, and a session that hits
either cap stops until somebody types "Continue". In a cloud session, call `list_events` on this session (its `session_` id
is in the commit trailer) with `kinds` `["rate_limit_event"]` and `limit` 100, and take `unifiedWindows` from the last row,
where `utilization` is the share used and `resetsAt` is the reset in epoch seconds. Each window has its own 90% line, and
anything that quotes one names its window.

- **Five hours:** `five_hour` at 90% means waiting, and no step starts when the share used plus the largest step so far
  would pass it. Once the share passes 50% with steps still to run, book the restart (below) while there is still room to
  book it.
- **A week:** `seven_day` at 90% means asking Will, since its reset can be days away and the restart below does not cover
  it. Finish and commit the step that is running, then start nothing else and book nothing for later. Ask with the share
  left, the reset in Vancouver time and what the work would cost, and go on only on Will's word, which covers that piece of
  work and no other. An unattended run leaves the question in its report and stops there. Will can hold a limit reset that
  no reading shows, which is the reason to ask.
- **Tool names:** `list_events`, `get_session`, `send_later` and `update_trigger` are the endings of longer names whose
  prefix changes with the surface, and ToolSearch loads any that is listed without its schema. A laptop session has none
  of them, which leaves it the token count and no usage reading.
- **An empty answer:** the filter runs after the page is read, and a hundred hook and stream events can hide the row. Page
  back once with `before_id` set to the `first_id` you got. If that is empty too, treat the share as unknown, hold the
  heavy steps, and take the reset from the `resetsAt` that `get_session` gives under `rate_limit_info`.
- **When to read:** at the start, at each commit, and before an agent or a batch goes out. Send the call in the same message
  as another one, since a turn of its own re-reads the whole conversation to fetch one number.

## The budget

A step costs the difference between the readings on either side of it, and the plan carries that number beside each
finished step. Order the work so that the window ends on a commit, and hold the heavy steps (agents, a batch, a long read)
for the next window when they don't fit in this one.

Every turn re-reads the whole conversation from a cache that lasts an hour, so a long conversation pays more for each step
than a new one. Finish a short remainder in the same session, and open a new one for a new task. Effort is the lever to
reach for before a second model: on Opus 5.6 the default is `medium`, and `high` suits work where an overlooked case
matters.

## The restart

1. Put the plan in the repo, commit and push. The container can be reclaimed while the session waits, and a plan left in the
   scratchpad or in `~/.claude`, where plan mode writes it, goes with it.
2. Keep a "Resume here" block at the top of the plan with the last green command and its result, the next unit, anything
   half done, and the id of the restart.
3. Look at `permission_mode` in `get_session`, since a session stored in plan mode wakes in plan mode and can only read
   until Will approves. If it says `plan`, ask Will to switch the mode in the app before you stop.
4. Book one `send_later` into this session for three minutes after the reset, with the message below. The command
   `date -u -d @$((RESETS_AT + 180)) +%FT%TZ` gives the `at` value.
5. At the line, commit, push, bring "Resume here" up to date, and end the turn with one line that gives the restart in
   Will's local time.
6. When the work finishes first, switch the restart off with `update_trigger` and `enabled` set to false, since deleting a
   task can erase the chats of its past runs.

```
Restart after the five-hour reset. Plan: <repo path>. Branch: <branch>.
1. cd <checkout> && git fetch -q origin <branch> && { git checkout -q <branch> || git checkout -q -b <branch> FETCH_HEAD; } && git merge -q --ff-only FETCH_HEAD; git status -sb
   A branch gone from origin was merged or deleted: find out which, report it and stop.
   Any other failure: fix it or report it, never read it as finished.
2. Waiting on an answer from Will: restate the question and stop.
3. Read the plan's "Resume here" block and both limits (this page), then carry on from the first unfinished step.
```
