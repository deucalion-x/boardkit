---
name: board
description: Read and change work state for this repo — this repository's GitHub Project board and its issues — through the `board` command, which answers from a local snapshot so reads cost nothing. Use whenever the question is what to work on next, what is ready or in flight, where an item stands, what is blocked or awaiting a decision, whether something was already done, or what changed for an item; and whenever work is being created, re-prioritised, or moved between columns. Triggers on "what next", "what should I work on", "what's ready", "status of", "is X done", "has this been discussed", "file an issue", "add a task", "mark it done", "move it to", plus any request to plan, prioritize, or pick up product work here.
---

# Working the board

This repository's GitHub Project
owns execution state. The plans and documents in this repository own intent,
and they stay approved long after their work is finished — so ranking work
from plans alone reliably proposes something already done, already blocked, or
not yet refined enough to start. Ask the board.

A repository uses a board when it has a `project.toml` naming one, or a
boardkit config. If `board` answers that it finds no configuration, this
repository has no board: say so, and do not use this skill here.

In Claude Code the plugin puts `board` on PATH as a session starts. If
`board` is not found, run `"${CLAUDE_PLUGIN_ROOT}/scripts/board"` in its
place, with the same arguments.

## Signing in, the first time on a machine

When `board` says there is no GitHub credential, sign in for the user:

1. Run `board auth login` in the background. It prints a code and
   https://github.com/login/device at once, then waits for approval.
2. Give the user the code and the link, and ask them to approve it there.
   Only a person can; do not open or approve it yourself.
3. When the login finishes, run `board sync` and carry on.

If the code expires, run `board auth login` again. If it says the repository
names no GitHub App, the board is not set up yet: that is `board-admin`'s work.

## Reads are free after the first, so ask as many as you need

`board` answers from a snapshot on disk, so there is no reason to ration
questions. The snapshot is also never stale by more than a few minutes: a read
past that refreshes it first and then answers, which costs a couple of seconds
once and nothing for the reads that follow. `--offline` answers from the
snapshot as it stands, and `board sync status` names the floor in force.

So you do not have to remember to sync before reporting status to someone —
the read has already done it. Every read is local, the child list in
`board item` included.

Every listing starts with the board's URL. Pass it on when you report status
to a person: they may want to look at what you are describing, and nothing
else in your answer says which board it was.

Calling `gh project` or `gh api` yourself is a wrong answer here: it costs a
round trip and sees a different copy than the rest of your reasoning.

| Command | Answers |
|---|---|
| `board` | Every open item, by status. Start here. |
| | Startable work is the `Todo` column with nothing in `blocked`, not an `Initiative`, no open children, and, for an agent, the `dev` label. |
| `board item <ref>` | One item: its fields, labels, full text, and children. |
| `board find <terms>` | Titles, bodies and labels containing every word. |
| `board json` | Every item as one row, for jq or python. An unset field is `""`. |
| `board views` | The saved tabs the board has. |
| `board report` | Where each Initiative stands: done / total, dates, the active ones with what is blocked, what is past its target. `--json` for the same numbers as data. |

The snapshot carries each item's body, so `board item` shows the acceptance
criteria without a call. Do not fetch an issue to read it.

For a question the verbs do not cover, pipe `board json` into jq or python
rather than asking for a new verb.

## Naming an item

An issue is its number: `board item 18`. A draft card has no number and is
named by the handle the board prints, beginning with `~`, which `board add` prints: `board item ~g-ST5Q`.
Either works anywhere a reference is taken.

## Changing the board

A change is sent the moment it is made. It is also recorded first, so nothing
is lost if it cannot be sent.

```bash
board set 18 status "In Progress"         # one field
board set 18 <field> "<value>"
board add "Title" --body "..." type=Task status=Inbox  # a new issue, fielded in one go
board add --draft "A thought"             # a board card, no issue behind it
board promote ~a1b2c3                     # that card becomes an issue, in place
board edit ~a1b2c3 --title "…"            # reword a draft card
board drop ~a1b2c3                        # delete a draft that will not be pursued
```

Several issues at once — breaking a parent down, filing a meeting's actions —
go in one run rather than one `board add` each: `board add --from cards.json`
(or `-` for stdin), with a list of objects shaped like `board add`'s
arguments: `[{"title": "…", "body": "…", "type": "Task", "parent": 12,
"labels": ["dev"], "status": "Inbox"}]`. It is one request for all of them,
and a name that does not exist stops it before any is made.

Create an **issue** for work that carries a plan or acceptance criteria — it
can be reviewed, linked from a commit, and closed by one. Create a **draft**
for an idea that has not earned that yet.

An open issue the board does not list — opened in the browser or with `gh` —
is put on it by the first `board set` on it, so no other step is needed.

## Work-item lifecycle

The normal path is:

```text
draft in Inbox
  → issue in Inbox
  → Todo
  → In Progress
  → In Review
  → Done and closed
```

1. Draft cards are ideas and are allowed only in `Inbox`. An idea that will
   not be pursued is deleted with `board drop <ref>`; drafts only, since an
   issue keeps its record and is closed `--not-planned` instead.
2. When an idea is selected for refinement or execution, convert it to an
   issue. Only issues move beyond `Inbox`. `board promote <ref>` is the
   conversion: it happens in place, so the fields the card already carries
   survive, and it gains a number, a URL and a place in `gh issue list`.
   Setting a draft's status past the intake column is refused and names this
   command; `--anyway` does it regardless, which is for when someone asks and
   not a way around this step.
3. Move a refined, unblocked issue to `Todo`.
4. Move it to `In Progress` before starting work.
5. Record the result and verification on the issue with `board comment <ref>
   "<text>"`, then move it to `In Review`. This means ready for judgement, not
   done.
6. Only a human accepts work. After explicit acceptance, record `Done`; the
   Project automation closes the issue. A person merging the pull request
   that closes an issue is that acceptance: the automation then moves the
   issue to `Done` on its own. Never merge a pull request yourself.

**Every pull request has a card.** Its description says `Closes #<n>` for
the one issue it delivers; work too large for one pull request is split into
child issues, one each. Work with no card gets one before the pull request is
opened. A pull request no card knows about is invisible to whoever checks the
board before starting, and they will start the same work. `board` lists open
pull requests with no card; before starting work, give any that overlap it a
card, or ask its author.

Close rejected, duplicate, or abandoned issues with `board close <ref>
--not-planned`. Never move them through `Done`; the Project automation
archives them.

The issue itself is changed through `board` too, never through `gh`:

```bash
board comment 18 "Verified: …"           # a result, a decision, a plan change
board edit 18 --title "…" --body "…"     # refine the plan
board set 18 labels "bug, ui"            # exactly these labels; also assignees
board set 18 parent 12                   # make it a sub-issue ("" detaches)
board add "Title" type=Task parent=12 status=Inbox  # a new sub-issue
board set 18 milestone "Recette"         # its phase ("" removes it)
board set 18 type Task                   # Initiative, Feature, Task or Bug ("" clears)
board close 18 --not-planned             # or --completed; board reopen 18
```

These are queued like `board set`: sent at once when GitHub answers, and
otherwise kept and sent by the next sync. "kept, offline" is not a failure.

An agent may record `Done` after a human accepts the work. It must not make the
acceptance decision.

A parent needs its own review. Accepted children do not accept the parent.

## When a change does not land

**Tell the person first.** A change that did not reach GitHub, whether refused
before it ran, kept because GitHub was unreachable, or rejected, is the first
line of your reply, before anything else you say about it. Until it lands, it
is not on the board the person is looking at: never describe it as created or
set.

GitHub is the source of truth. If someone changed the same field there after
you read it, your change loses:

```bash
board rejected        # what lost, with both values and why
```

That is not an error to retry. Read the item again, decide again, and set it
again — or `board rejected --clear` if the remote value is right after all.

Only the field that lost is affected. Forty changes with one conflict are
thirty-nine applied and one recorded, so there is nothing to redo but the one.

Your next write to that field is refused once, telling you what the board
holds. That refusal is the prompt to go and look. Repeating the same command
sends it anyway — which is yours to mean, not something to do reflexively,
because the value you would be overwriting is a change someone else made.

A read shows your queued changes before they land and says how many it is
showing, so the field you just set reads back as you set it even offline.

If the output says a change was kept because the network or the rate limit was
in the way, it is queued, and the next read that refreshes the snapshot sends
it. Nothing is lost and nothing is yours to remember; `board sync push` is only
how you ask for it now rather than then.

## When the snapshot is stale

Reads keep it fresh on their own, so this is rarely yours to do. `board sync
status` reports its age and the floor it is measured against; `board sync`
refreshes it now — worth it right after someone says they changed something,
rather than waiting out the floor. A read against no snapshot at all says so
instead of fetching one behind your back.

## Done work, and what the snapshot does not hold

The snapshot keeps every item on the board, open or closed, with why it closed
(completed or not planned), and every other issue of the repository, including
cards the board has archived. So "was this already done" is a local question:

```bash
board find <terms>     # open matches first, then the closed ones
board item 29          # a closed item says so, with its full text
```

`board item` also shows an issue's pull requests ("#12 merged"), a pull
request's review, mergeability and checks, and an item's comments, where plans
get discussed and revised; `board find` searches the comments too. If an issue
of this repository is not in the snapshot, it does not exist.

Other repositories are not in it. Reaching them means plain `gh`, which runs as
the person's own full login, asks them first and is logged. That is the escape
hatch, for the person to approve case by case: not part of working the board,
and never a way to reach another repository on your own.

## The limit worth knowing

Status, and every other field the board carries, are Project fields and not
issue fields, so `gh issue list --search` cannot filter on them. That is why
the board is the place to ask about them.

## Reading the columns

Columns are claims about refinement, not priority — `board` prints the ones
this board has. A parent can sit in an in-flight column while every child of
it is still unstartable, so check children before proposing a parent.

## Initiatives, tasks, and work only a person can do

The board holds the roadmap beside the work, told apart by the issue's type:

| Type | What it is |
|---|---|
| `Initiative` | A roadmap piece: an outcome whose sub-issues are the work. Never worked on itself. |
| `Feature` | A capability of the product, built by its sub-issues. On the board beside the work, not on the roadmap. |
| `Task` | Any work — code, a measurement, or a meeting with the customer. |
| `Bug` | A defect in what was built. |

Every issue gets a type when it is created: `board add "Title" type=Task`.
Project management — a meeting, a decision, a request to the customer's IT, an
authorisation — is a `Task` too, and not labelled `dev`. An item found without
a type is typed when it is next touched: `Task` or `Bug` by what it is; an
item with children stays as it is until a person says whether it is an
`Initiative` or a `Feature`, because what is on the roadmap is theirs.

`board json` carries each item's `issue_type`, `parent` and `labels`, so the
rules below are one pass over it rather than a `board item` per row.

Never propose an `Initiative`, a `Feature`, or any item with open children, as
next work: propose its startable children instead, and cite the parent so the
reader sees what the child serves. Move a parent to `In Progress` once its
first child starts. Breaking one down is `board add "Title" type=Task
parent=<n>` for each piece. Create an `Initiative` only when a person asks for
one: what is on the roadmap is their decision.

An item labelled `dev` is work a developer or an agent can carry out: code,
a measurement, a build. An item without it is a person's: a decision, a
conversation, writing in their voice. When an agent asks itself what to work
on, it takes only `dev` items. When a person asks, include the rest, because
it is their next work too. Do not start, move, or record a result on an item
without `dev` unless the person asks you to. Label an item `dev` when you
create one whose outcome is a change you could make; leave it off when the
outcome is a person's judgement. Forgetting the label leaves work with a
person, which is the safe way to be wrong.

"Where are we" and "where does the roadmap stand" are answered by `board
report`: one line per Initiative with its sub-issues done over total and its
dates, the Initiatives under way with what in them is in progress or blocked,
and the open items past their target. Quote its numbers rather than counting
`board json` yourself, and use `board report --json` when the numbers go on to
somewhere else — a status page, a message — so every telling agrees. On a
board with no Initiatives, list the items with children instead and summarize
each one's children by status.

A phase of the project (framing, build, acceptance, rollout) is a milestone of
the repository, not a field: ordered, one per item, and dated only when there
is a commitment to meet. `board set <n> milestone "<title>"` puts an item in
one, and `board json` carries it, so "what is left in this phase" is a filter.
Which phases a project has is a person's decision; when an item has no
milestone, leave it without one rather than guessing.

Several areas of work may be deliberately in flight at once, and neither an
issue number nor a column assigns priority. When none has been chosen, present
the viable choices and their consequences instead of inventing one.

## Citing an item

Always link to the issue, so it opens from wherever the recommendation is read:

```markdown
[#1](https://github.com/<owner>/<repo>/issues/1) — the url `board` prints
```

A bare `#1` is not acceptable. Give the status alongside the citation when
recommending work, so the reader sees why it was picked.
