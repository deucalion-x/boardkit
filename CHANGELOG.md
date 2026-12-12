# Changelog

All notable changes to boardkit are recorded here. Releases follow
[Semantic Versioning](https://semver.org/) and use tags such as `v0.1.0`.

## Unreleased

## 0.5.6 — 2026-12-12

### Fixes
- A Claude Code session's `git` and `gh` stay on your own login. The plugin
  no longer makes them the coding identity in every session, which sent a
  clone from another organisation through the wrong account. Only `board`
  uses the board app; `eval "$(board auth agent-env)"` still opts in.

## 0.5.5 — 2026-12-06

### Features
- `board` now works in your own terminal too. When Claude Code starts, the
  plugin writes a version-free `~/.local/bin/board` that runs the plugin's
  newest release and follows its updates. It never replaces a `board` that is
  already there or elsewhere on PATH. `board self link` writes it by hand;
  `board doctor` says when `~/.local/bin` is not on PATH and does not count
  the link as a second `board`.

## 0.5.4 — 2026-12-06

### Fixes
- `board auth login` shows its code and link at once when an agent runs it.
  The line was buffered when stdout is not a terminal, so the agent waited
  in silence while the user saw nothing.
- The missing-credential error and the `board` skill now say the agent runs
  the sign-in itself and relays the code to the user, who only approves it on
  GitHub. The user's own terminal need not have `board`.
- The README says to install through one marketplace only, and gives a short
  path for joining a board that already exists.

## 0.5.3 — 2026-11-20

### Fixes
- A local snapshot this version cannot read, such as one a newer boardkit
  wrote with fields this one does not know, is now pulled again from GitHub
  instead of crashing every read. Two `board` versions on one machine (the
  plugin's for Claude Code, an older one for Codex) no longer break each other.

## 0.5.2 — 2026-11-12

### Fixes
- A sign-in renewal GitHub leaves unanswered, typically the first call after
  the machine wakes, is now said as GitHub being unreachable: a read answers
  from the snapshot, queued changes are kept, and the sign-in is left as it
  was. It used to end the command with a traceback.

## 0.5.1 — 2026-11-11

### Changes
- A new board can be a copy of a template board: `[board] template = <url>`,
  `board init --template <url>`, or `board admin apply --template <url>` for
  one run. GitHub's `copyProjectV2` carries what its API cannot set
  (workflows and their filters, a view's grouping and sort, a roadmap's
  dates), so a board made from a template needs no browser checklist, and
  apply skips it. `board admin checklist` says where new boards come from.
  README: "Template boards", including how to make one (#118).

## 0.5.0 — 2026-11-11

### Changes
- boardkit writes only to the board linked to its repository. Before the
  first write to the board in a run, it reads the repository's linked
  projects and refuses, with nothing written, unless the board config names
  is one of them. The answer is kept in the snapshot, so later writes cost
  nothing. A board `admin apply` could not link (the organisation's app may
  not) needs `board admin link --as-me` before items are written to it.
  A refused field change stays queued and lands once the board is linked (#119).

### Fixes
- `board add`, drafts and `promote` took the board number from the snapshot
  before the config. After a repository moved from a user to an
  organisation, a snapshot still naming the user's project 1 put new issues
  on the organisation's project 1, another team's board. The board now
  always comes from the config. A snapshot records its owner and repository,
  and one from another board is discarded, with a message, before anything
  reads it (#119).

## 0.4.13 — 2026-11-11

### Fixes
- The plugin ships `board` under `scripts/`, not `bin/`. claude.ai refuses a
  plugin with a top-level `bin/` on organisation sync, so the novatix-skills
  marketplace skipped boardkit. A SessionStart hook now puts it on PATH, and
  the skills name `${CLAUDE_PLUGIN_ROOT}/scripts/board` for a shell the hook
  did not reach (#117).
- install.sh and `board doctor` recognise the plugin from any marketplace,
  not only boardkit's own. With the plugin from an organisation's
  marketplace, install.sh wrote a second copy of the skills (#117).
- `board auth login` on a board owned by a personal account says no app can
  reach it and names `board auth setup`, rather than asking for an
  `app_client_id` that cannot exist.

## 0.4.12 — 2026-11-06

### Fixes
- `board add` puts a new card, issue or draft, in the board's first column
  when no status is given. GitHub's default "Item added to project" workflow
  put it in Todo, so an unexamined idea read as ready work.

## 0.4.11 — 2026-11-06

### Changes
- Open pull requests that no card knows about (not on the board, closing no
  issue, naming none) are listed in `board`, found by `board find`, shown by
  `board item` and marked `unlinked` in `board json`. One query per sync (#115).
- Board skill: every pull request closes a card; work too large for one is
  split into child issues (#115).

## 0.4.10 — 2026-11-06

### Fixes
- `board install-skill` in boardkit's own repository rendered, and `--check`
  compared against, the templates of whichever `board` ran. An older installed
  release wrote its own skill text and called it up to date. It now reads the
  checkout's templates, and refuses when they are missing (#116).
- CI checks that the committed plugin skills match their templates.

## 0.4.9 — 2026-11-06

### Changes
- Board skill: when a change does not reach GitHub (refused, queued while
  GitHub is unreachable, or rejected), the agent says so first and never
  describes it as created or set.

## 0.4.8 — 2026-11-06

### Fixes
- `board portfolio sync` on a portfolio with no board yet said
  `board admin apply --as-me` creates it; `--as-me` is no longer needed for
  that since 0.4.7.

## 0.4.7 — 2026-11-06

### Changes
- `board admin apply` creates a board under the repository's own credential;
  `--as-me` is no longer needed for it. Checked live: the org-wide app with
  Projects permission can create and delete a board in its organisation.
- Linking the board to the repository is the one step GitHub refuses to an
  app. `apply` now says so and carries on instead of failing, and the link
  goes through GitHub's mutation rather than `gh project link`, which first
  reads the default branch (Contents). `board admin link --as-me` links it.

## 0.4.6 — 2026-11-06

### Changes
- `board add` is three GitHub calls per batch: create, put on the board,
  write fields. The ids it names labels, types, milestones, assignees,
  parents, the repository and the project by are kept in the snapshot, so
  the lookup runs only for a name not seen before; one gone stale is looked
  up again and the create retried. The add and the field writes answer with
  each card as a pull reads it, so nothing is read back afterwards.

## 0.4.5 — 2026-11-06

### Changes
- `board add` is five GitHub calls instead of about ten: one lookup of every
  id, one `createIssue` carrying labels, assignees, milestone, type and
  parent, one adding it to the board, one writing its fields, one read back.
  An unknown type or a missing parent now stops the create before anything is
  made, as an unknown label already did. (#97)
- `board add --from <file.json>` (or `-` for stdin) creates many issues in
  one run, with the same five calls however many cards. (#97)

### Fixes
- Several `board add` at once no longer drop each other's items from the
  snapshot. Every write of `state.json` now re-reads it under the lock, and a
  held lock is waited for briefly rather than refused. (#96)
- A sync just after `board drop` failed: the dropped draft was still listed
  as created moments ago, and reading it by id was refused. `drop` now clears
  it, and such a refusal no longer fails the pull.

## 0.4.4 — 2026-10-26

### Changes
- `board drop <draft>` deletes a draft card that will not be pursued; an issue
  is refused and pointed at `board close --not-planned`.
- `board edit` rewords a draft card too, through its draft issue.
- `scripts/contract.py` rewords and drops its draft.

## 0.4.3 — 2026-10-17

### Changes
- `scripts/release.py` runs as the coding identity when no `GH_TOKEN` is set,
  so a release needs no personal login.

## 0.4.2 — 2026-10-17

### Changes
- A coding identity for agents: a second GitHub App with code permissions
  only. `board auth app create --coding` makes it, `board auth login --coding`
  signs in once per machine, and the plugin's SessionStart hook gives each
  Claude Code session's `git` and `gh` that identity (`board auth agent-env`,
  `board auth git-credential`), leaving the person's own terminal as it was.
- `board doctor` names the coding identity, says whether the person's own `gh`
  login is stored, and warns when both are. The README's "Agent identity"
  gives three ways to keep that login out of an agent's reach.

## 0.4.1 — 2026-10-17

### Changes
- `board admin apply` creates the organisation issue types a board declares
  under `[[board.issue_types]]`. The `work` and `pm` presets declare
  Initiative, Feature, Task and Bug, and `portfolio` declares Initiative, so a
  new organisation's Initiative views no longer come up empty. Types are read
  with the repository's credential; creating one takes `--as-me` and a `gh`
  login with `admin:org`, and otherwise apply names what to add and where.

## 0.4.0 — 2026-10-17

### Changes
- `install.sh` installs boardkit without the Claude Code plugin, for Codex and
  other agents: the plugin's launcher as `~/.local/bin/board` and the skills
  in each agent's user directory, at one version, nothing per repository.
  `board self update` reinstalls the latest release; `--uninstall` removes it.
- `board doctor` reports every `board` on PATH and which wins, skills written
  by another release, and repository copies the plugin already carries.
  `board` says the same on stderr once a day.
- The plugin's launcher finds its manifest when reached through a link.

### Breaking
- Skills are no longer kept in a repository. `board install-skill` writes only
  the plugin's copies, in boardkit itself; elsewhere it and `--check` name
  the `.claude/skills/` and `.agents/skills/` copies an earlier boardkit
  committed, and `--check` fails until they are deleted. Install the plugin
  for Claude, or run `install.sh` for Codex.

## 0.3.24 — 2026-10-16

### Changes
- `scripts/release.py <version>` does a release's mechanical steps: changelog
  heading, plugin version, checks, commit, push, wait for CI, then tag. It
  refuses until the changelog entries and the contract-check row are written.

## 0.3.23 — 2026-10-16

### Fixes
- `admin apply --preset` in a repo configured by `project.toml` alone said to
  keep the preset under `[board]` in `project.toml`, which holds identity only
  and is never read for shape. It now says to add it to a `boardkit.toml`.
- A board `admin apply` creates is linked to the repository, so it shows in
  the repo's Projects tab and in its issues' sidebar. Before, that took a
  separate `board admin link`, which the repo's own app is refused: linking
  changes the repository. It runs under the login that created the board.

## 0.3.22 — 2026-10-16

### Changes
- Which repository and board a command works on comes only from the committed
  config: `BOARDKIT_REPO`, `BOARDKIT_PROJECT`, `BOARDKIT_OWNER` and the other
  identity variables are refused, naming the variable. With an app shared
  across an organisation's repositories, one of them could aim a single
  command at another board with nothing asking first.
- The README no longer recommends the hook that logged raw `gh` commands; the
  `ask` rules are the protection, and `--as-me` is still recorded.

## 0.3.21 — 2026-10-16

### Changes
- boardkit is a Claude Code plugin: `/plugin marketplace add deucalion-x/boardkit`
  then `/plugin install boardkit@boardkit`, once per machine. It carries the
  `board` and `board-admin` skills and a `board` that installs boardkit at the
  plugin's own version on first use, fetching `uv` and `gh` when the machine
  lacks them. Nothing is installed or committed per repository; copies left
  by `board install-skill` can be deleted.
- The skills say to stand down in a repository with no board configuration.

## 0.3.20 — 2026-10-16

### Changes
- `project.toml` holds a repository's identity: `repo`, `board` and
  `app_client_id` under `[project]`. Other keys there are ignored, so other
  tools can share the file; a near-miss of one of the three is warned about,
  and `board schema` lists what it ignored. `boardkit.toml` becomes optional
  and describes only a board's shape. Identity still in `boardkit.toml` keeps
  working, and may stay beside `project.toml` while they agree.
- `repo` accepts the repository's URL as well as `owner/name`.
- A board created by `admin apply` is recorded as `board = …` in
  `project.toml` when there is one; `board auth app create` records its client
  ID there too.

## 0.3.19 — 2026-10-16

### Changes
- `[board] url` names the board by the URL a person copies from the browser,
  in place of `owner`, `owner_type` and `project`, which it derives. Stating
  both, they have to agree, and the URL's owner has to be `repo`'s.
  `project_url` is its earlier spelling. `board init` writes it for a board
  that exists, and `board admin apply` records it after creating one, so the
  title is no longer looked up once the board is there. The old keys keep
  working; `admin apply` prints the line that replaces them.
- `board set` on an open issue of the repository that the board does not list
  puts it on the board first, then sets the field. An issue opened in the
  browser or with `gh` used to be refused until added by hand.

## 0.3.18 — 2026-10-16

### Fixes
- `board add` works through a board's app again. `gh issue create` first reads
  the default branch to look for issue templates, which needs the Contents
  permission that 0.3.14 removed from the app, so every create was refused.
  Issues are now created through the REST endpoint, which needs Issues alone.
  A label or milestone that does not exist still stops the create before
  anything is made.

### Changes
- `labels` under `[board]`: repository labels, merged with a preset's by name
  like fields and views. `board admin apply` creates the missing ones and
  never edits an existing label. The `work` preset (and so `pm`) declares
  `dev`, which the skill relies on, and `area:security`, the first topic label.

## 0.3.17 — 2026-10-15

### Changes
- Every portfolio view filters on `type:Initiative`, so tasks a project
  workflow puts on the board between two syncs stay out of the bird's-eye
  view. An existing portfolio takes it with `board admin apply --reconcile`.

## 0.3.16 — 2026-10-15

### Changes
- boardkit is public. The portfolio Action installs it without a token, so
  it needs only `BOARDKIT_TOKEN`; the README installs a release over HTTPS.

## 0.3.15 — 2026-10-15

### Features
- A portfolio: one organisation's board showing the Initiatives of several
  repositories' boards. The `portfolio` preset gives it Start, Target and
  blocked, and Roadmap, Projects, Blocked and Late views. `[portfolio] repos`
  says which repositories it covers. `board portfolio sync` adds their
  Initiatives, copies Status, Start, Target and blocked from each one's own
  board, and removes what no longer belongs; `-n` previews. `board init
  --preset portfolio` also writes a GitHub Action that runs it daily. The
  verbs that change an item are refused on a portfolio.

### Fixes
- `board admin apply` no longer sends visible fields for a roadmap view,
  which GitHub refused, failing the view.

## 0.3.14 — 2026-10-15

### Features
- `board init --app <client-id>` writes `app_client_id` into the new config,
  for an organisation whose boards share one GitHub App. A value that is not
  a client ID is refused before anything is written.

### Changes
- boardkit asks only for what its own calls use: issues and the
  organisation's projects read-write, pull requests, checks and commit
  statuses read. `board auth app create` and the `board auth setup` token form
  no longer ask for contents write, pull requests write or Actions read. Code
  and pull requests are written through your own git and `gh`, never
  boardkit. An existing app keeps its permissions until they are lowered in
  its settings.

### Docs
- The README describes the two ways to use a GitHub App: one app per
  repository, which `board auth app create` makes, or one app for the
  organisation, installed on the repositories that have a board, which shares
  one sign-in across them.

## 0.3.13 — 2026-10-14

### Fixes
- `board set` writes to a closed card, so an issue closed in the browser
  while its card sat in review can be moved to `Done` from `board`. It
  answered "not on the board", although the card was. An issue off the board
  is still refused.

## 0.3.12 — 2026-10-14

### Changes
- Presets stack. `work` is doing the work in the repository: the columns,
  `blocked`, Current and All. `pm` builds on it (`extends = "work"`) with
  planning and reporting: Start and Target dates, Roadmap, Timeline and
  Initiatives. `board init` now writes `preset = "work"` instead of spelling
  the views out, so the default shape lives in one place.
- The Roadmap view moves from the starter template into `pm`. A board that
  already has it keeps it: apply never deletes.
- The workflow steps (close an issue at Done, auto-archive dropped work) are
  `work`'s browser checklist, so every board is told about them; `pm` adds its
  view steps after them.

## 0.3.11 — 2026-10-14

### Changes
- The `roadmap` preset is now called `pm`: it is a project-management board,
  of which the roadmap is one view. `preset = "roadmap"` and `--preset
  roadmap` still work and mean `pm`.

## 0.3.10 — 2026-10-14

### Fixes
- A preset's browser steps are the last thing `board init` and `board admin
  apply` print, numbered, each with a link to the view or the workflows page
  where it is done. `board init` printed them in the middle of its output,
  before the sync and its closing lines. The board-admin skill now tells an
  agent to hand the steps to the person word for word.

## 0.3.9 — 2026-10-14

### Fixes
- An issue deleted (or transferred away) on GitHub leaves the snapshot at the
  next sync. The refresh asks only for issues updated since the last one,
  which a deletion never is, so a deleted sub-issue stayed forever and was
  counted by `board report`. Each refresh now also reads the repository's
  issue total in the same request, and re-reads the list when the snapshot
  holds more. `board item` for a missing reference says it does not exist
  (#75).

## 0.3.8 — 2026-10-14

### Features
- Board presets. `preset = "roadmap"` under `[board]` gives a board the five
  columns, `start` and `target` dates, and the views Current, All, Roadmap,
  Timeline and Initiatives; the repo's own `[board]` settings win by name and
  add to it. `board init --preset roadmap` writes a config naming it, and
  `board admin apply --preset roadmap` adds what is missing to an existing
  board. After applying, boardkit prints what only the browser can set — view
  grouping, sort and dates, and the Project workflows — and `board admin
  checklist` prints it again (#76).
- `board report` says where each Initiative stands, from the snapshot: one
  line per Initiative with its sub-issues done over total, the percentage and
  its start → target dates; the Initiatives under way, with what in them is in
  progress or blocked; and open items past their target. An Initiative whose
  sub-issues are Initiatives heads the report as the project. Work closed as
  not planned counts neither as done nor as left. `--json` carries the same
  numbers for a skill to publish elsewhere (#77).

## 0.3.7 — 2026-10-14

### Fixes
- A field declared with a capital letter, such as `[board.fields.Start]`,
  keeps its value through `board sync`; it read as empty in the snapshot and in
  `board json` because the value was looked up by the declared spelling while
  the sync stored it lowercased (#74).

## 0.3.6 — 2026-10-14

### Fixes
- `board --version` prints the installed release, from any folder and without
  a boardkit config.
- `board set --help` names the issue types that exist: `Initiative`,
  `Feature`, `Task` and `Bug`, not the retired `Coordination`.
- A development checkout's `board --version` follows new commits and tags; uv
  rebuilt the editable install only when `pyproject.toml` changed, so it kept
  reporting the version of its last rebuild.

## 0.3.5 — 2026-10-14

### Fixes
- `board init` in an organisation's repository configures an organisation's
  board. It recorded every owner as a user, so the app was later created on a
  personal account and the board was unreachable.
- `board auth app create` refuses an app GitHub created under a different
  account than the configured owner (a browser signed in as someone else), and
  records nothing, instead of failing three commands later.
- `board json` rows always carry `labels`, `assignees`, `milestone`,
  `issue_type` and `parent`, `""` when unset.
- `board add ... labels=… assignees=…` sets them on the new issue; they were
  looked up as board fields, which dropped every field given.
- `board json | head` no longer prints a `BrokenPipeError` traceback.

## 0.3.4 — 2026-10-12

### Every item has a type
- The `board` skill: every new issue is created with a type, and an untyped
  one is typed when next touched. Project management (a meeting, a decision, a
  request to the customer's IT) is a `Task` too, not a type of its own.
  Whether an untyped parent is an `Initiative` or a `Feature` is left to a
  person: a `Feature` is a capability of the product, on the board beside the
  work; an `Initiative` is an outcome on the roadmap.
- An agent picks its own work only from items labelled `dev`: work a
  developer or an agent can carry out. Everything else is a person's, so a
  forgotten label leaves work with a person rather than handing it to an
  agent. This replaces the `human` label, which marked the opposite; a
  repository using it labels its buildable items `dev` and deletes `human`.

## 0.3.3 — 2026-10-12

### The roadmap beside the work
- Issue types: `board set <n> type <name>` and `board add ... type=<name>`
  set an issue's type as the organisation names it, and `board json` carries
  it as `issue_type`. A name the organisation does not have is refused with
  the ones it does.
- The starter board has three tabs: `Current`, the work without the
  Initiatives; `All`, everything; and `Roadmap`, the Initiatives alone with
  their sub-issue progress and milestone. An organisation without an
  `Initiative` type loses nothing: the filters hide nothing and show nothing.
- The `board` skill: an `Initiative` is never proposed as next work, its
  startable sub-issues are; `Task` is any work, a meeting with the customer
  included; and only a person decides what goes on the roadmap.

### Fixes
- A view can show GitHub's own fields — parent issue, sub-issues progress —
  which a declared view used to be created without, silently. A field name
  that matches nothing is now said.

## 0.3.2 — 2026-10-12

### Phases and workstreams
- `board set <n> milestone "<title>"` puts an item in a phase, and `""` takes
  it out; `board add ... milestone=<title>` creates it in one. A phase is the
  repository's milestone rather than a field: ordered, one per item, and
  usable without a due date.
- The starter template's example field is `workstream`, the topic an item
  serves, in place of the vaguer `area`.

### Who owns the board's shape
- Written down in the README and the `board-admin` skill: the board owns what
  it is now, and config owns the minimum a board must have. A manual change
  is picked up, or warned about, and never reverted on its own; an agent
  reports drift and asks rather than settling it.

### Fixes
- A change to an issue that GitHub refused — a milestone that does not exist,
  say — was reported as "kept, it goes with the next sync", though it had
  been dropped. It is now reported as refused, and the command exits 1.

## 0.3.1 — 2026-10-12

### Epics and work only a person can do
- The `board` skill keeps "what next" on startable work: an item with open
  children is a container, so its startable children are proposed instead,
  and an item labelled `human` is skipped when an agent picks its own work
  but listed when a person asks. "Where does the roadmap stand" is answered
  from the parents and their children's status.
- `board json` carries each item's `parent`, so both rules are one pass over
  it rather than a `board item` per row.

### Fixes
- `board reopen` takes the item out of the closing column. The Project's
  automation moves a closed issue to `Done` and nothing moved it back, so a
  reopened issue sat there while open. It now goes to the column after
  intake (`Todo` on the starter board), read from config or from the board.
- A failed visibility probe is asked again instead of cached. One failed call
  read as being refused and reported "cannot see the projects" on every
  command until the token changed.

## 0.3.0 — 2026-10-12

### Lighter writes
- A comment, edit, close, reopen, label or sub-issue change re-reads only the
  issue it touched, and so does a new issue, draft or promoted card. Each used
  to pull the whole board — every item and body on it — after landing. A
  write is now one call to make it and one small one to read it back; the
  whole board is pulled only by `board sync` and the read-age refresh, which
  are what find other people's changes.
- A new issue or draft no longer vanishes from the snapshot when a sync
  follows within seconds. GitHub lists a new item on the board a moment after
  adding it; until it does, boardkit reads it by id.
- The credential check no longer runs `gh auth status` on every sync. That
  command asks GitHub about every stored login — a second or more each time —
  so the check is now cached under a fingerprint of the token in use, read
  without a call, and repeated only when the token changes.
- GitHub's "Could not resolve to a node" is reported as the refusal it is,
  instead of as GitHub being unreachable.

### Usage
- `board log --usage [days]`: GitHub calls and points spent per day and per
  command, the lowest budget seen, and the share of reads answered without
  calling GitHub. Totals live in `.boardkit/usage.json` for 90 days.
- Every GraphQL query asks for its own `rateLimit { cost }` and every
  `gh api` call reads its rate-limit headers, so the measurement costs no
  extra request and no extra points.

## 0.2.0 — 2026-10-11

Agents work a repository through `board` alone, under that repository's own
credential; the person's `gh` login is an approved, logged escape hatch.

### Credentials
- boardkit's `gh` calls never use the personal login by default. In order:
  `BOARDKIT_TOKEN`, a sign-in through the repository's own GitHub App, or a
  token for that repository alone.
- `board auth app create` creates the repository's app through GitHub's
  manifest flow and records its client ID; no app secret is kept.
- `board auth login` / `logout`: device-flow sign-in per app, renewed
  silently. `board auth setup`: a per-repository token, as the fallback.
- `--as-me` on any verb uses the personal login for one command; creating a
  board requires it. Every use, and each approved raw `gh` call (through a
  Claude Code hook), is in `board log --superuser`.
- Sign-ins and tokens live in the macOS keychain, the Linux Secret Service or
  Windows Credential Manager, with no file fallback.
- Messages name the credential in use and how to renew it.

### Working the issue
- `board comment`, `board close [--not-planned]`, `board reopen`,
  `board edit --title/--body`, and `board set <ref> labels|assignees|parent`;
  `board add … parent=<n>` makes a sub-issue. They go through the sync queue,
  so they work offline and are sent by the next sync.

### The cache
- Closed items stay in the snapshot, with why and when they closed.
- Every issue of the repository is cached, archived cards included: read
  whole once, then refreshed with only what changed.
- Each item carries its comments and the pull requests that close it; pull
  request cards carry review, mergeability and checks.
- `board find` searches comments too and lists open work before closed.
- A partial answer from GitHub is an error, not an empty board.

### Removed
- `board gh`: agents use `board`; other repositories are the escape hatch.

### Also
- Columns use GitHub's spelling, `In Progress` and `In Review`.
- `admin apply -n` reports option renames; `--help` on a verb prints help.
- The contract test covers the issue verbs on an organisation's board.

## 0.1.3 — 2026-10-11

- Fix `board admin apply` failing while reading saved views: the query carried
  an extra closing brace, so GitHub rejected it.
- `board admin apply --reconcile` updates a view's layout, not only its filter.
- Add `board admin apply --prune-views`, which deletes saved tabs the config
  does not name.
- Give the starter board an unfiltered `Current` board and an unfiltered `All`
  table, showing the same tasks in two layouts.

## 0.1.2 — 2026-10-04

- Add `board promote <ref>`, which converts a draft card into an issue in
  place — keeping every field value and its column — so the lifecycle step the
  skill describes has a command behind it. Moving a draft past the intake
  column is refused by default and names it; `--anyway` does it regardless,
  and a repo declaring no `status_order` is not second-guessed at all.
- Start every listing with the board's URL, so an answer about work says which
  board it came from. Not on `board json`, which feeds jq.

## 0.1.1 — 2026-10-04

- Bound how stale a read may be: a read refreshes a snapshot older than
  `max_read_age_seconds` (300 by default) before answering, so freshness is a
  guarantee rather than something an agent has to remember. `--offline`
  answers whatever the age, 0 disables it, and a refresh that cannot reach
  GitHub answers from disk and says so.
- Take the sub-issue list from the snapshot. Each item now carries its own
  parent, picked up by the pull it was already making, and children are that
  relation inverted locally — removing the one read that always spent API
  quota, grew with how many cards were opened, and could not work offline.
- Retry the queue on the refresh a read was already paying for, pushing before
  it pulls. A write left behind by an offline run no longer waits for someone
  to remember `board sync push`.
- Show queued writes in reads, marked as queued. Setting a field and reading it
  back no longer reports the old value, which was worst offline.
- Make a standing rejection guard its field: the next write to a field whose
  last write lost is refused once, naming both values, and the refusal is
  consumed so a deliberate repeat stands. Stops a blind overwrite, not a
  determined one.
- Read any single-value setting from `BOARDKIT_<SETTING>`, which wins over the
  config file.
- License under MIT, and ship the file in both distributions.
- Derive the version from the git tag with hatch-vcs, so no written-down
  version can disagree with it.
- Fix the saved-view lookup sending an extra closing brace in its GraphQL
  document, which stopped `board admin apply` after fields were created.
- Build the live acceptance board from the same canonical template as
  `board init`, then add only the fields needed to exercise every data type.
- Install the generated `board` and `board-admin` skills for both Claude Code
  and Codex, and check both copies for drift.
- Define the work-item lifecycle in the `board` skill while keeping board
  shape and setup in `board-admin` and `AGENTS.md`.
- Add `board admin apply --reconcile` to update declared view filters
  explicitly. Ordinary apply remains additive and preserves existing views.

## 0.1.0 — 2026-10-03

First tagged version. Boardkit has been in internal use throughout; this is
the point at which its artifacts are built and verified reproducibly.

- Prepare package metadata, documentation, and registry-neutral release
  artifacts for future public or internal distribution.
- Add `scripts/contract.py`, a live check that exercises every board mutation
  against a throwaway project it creates and deletes. The test suite mocks
  `gh`, so nothing until now confirmed GitHub accepts what boardkit sends.
- Add `python -m boardkit`, so a checkout can be run without being installed
  and without resolving to an installed copy on `PATH`.
- Fix a queued change that was already true on GitHub never leaving the queue.
  It could neither land nor be rejected, so it was retried on every push and
  reported as pending by every listing. Found by the first contract run.
- Fix a whole number field reading back as `3.0`. GitHub stores a NUMBER as a
  float, and a write is compared to the snapshot as text, so `effort=3` could
  never be seen as already true and was re-sent on every push. Found by the
  first contract run.
- Fix one queued write to a field the snapshot does not know taking the whole
  push down with it. `apply_all` raises before the document is built, so every
  other queued change was stranded. A push now re-reads the field definitions
  when some write needs them, and rejects a write whose field GitHub turns out
  not to have.
- Fix `board item` failing instead of answering when GitHub cannot be reached.
  The sub-issue list is the one read that is not local; it is now skipped with
  a note, after the rest of the item has already printed.
- Fix `board mirror` and `board links` silently looking at only the first 100
  open issues. Both passed `page_size` — a per-request page for the Project
  API — to `gh issue list --limit`, which is a total. They now scan up to 1000
  and say so if that is not all of them.
- Fix a timed-out `gh` or `git` printing a traceback. The 120s timeout was
  being set and never caught, so the one failure it was added to handle was
  the only one without a message. It is now reported as unreachable, and the
  two probes that treat failure as an answer answer no.
- Correct the documented command list, which still advertised `board ready`
  and `board group` after both were removed, and the claim that all six
  creatable field types can be set — `board set` refuses an `ITERATION`
  field, so declaring one creates a column nothing can fill (#20).
- Remove `docs/seed-issues.md`, a pre-board backlog that had become a second
  list disagreeing with the board. Its two live entries are #21 and #22.
