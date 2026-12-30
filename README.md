# claude-box

Run Claude Code inside a Docker container with permission prompts turned off
(`--dangerously-skip-permissions`), where it can only reach one mounted directory. Each mounted
directory gets its own state, and each repository gets its own memory, shared by all of its
worktrees.

The image has `git`, `glab`, Maven 3.10 + Java 25, Go 1.27 + `gcc`, Node.js 26 + Claude Code,
[`sigmap`](https://sigmap.io/), PlatformIO Core 6.2, and the Docker CLI. cgo is on, so
`go test -race` works. The Docker CLI connects to the host daemon, so Testcontainers works.

## Requirements

- Docker must be installed and running. On a Mac, turn on _Settings → Advanced → "Allow the
  default Docker socket to be used"_, because without it `/var/run/docker.sock` does not exist and
  the box cannot mount it.
- The host needs `jq`, which the start script uses to merge settings and copy MCP servers.
- The notifications need macOS, because they use `say` and `afplay`. Everything else works on any
  host.

## Install

```bash
git clone git@github.com:rolfchess/claude-box.git ~/code/claude-box
~/code/claude-box/claude-box ~/code/my-app     # first run builds the image (a few minutes)
```

The script reads `docker-compose.yml` next to itself, so put the checkout on the `PATH` or make an
alias. A symlink from somewhere else does not work.

The rules and hooks in `suggestions/` are optional. Install them once on the host and every box
gets them — see [Shared defaults](#shared-defaults-rules-and-hooks).

## Usage

```bash
claude-box                       # mount the current directory
claude-box ~/code/my-app         # mount a specific directory
```

| Flag                  | What it does                                                                           |
| --------------------- | -------------------------------------------------------------------------------------- |
| `--shell`             | Open a bash shell instead of Claude                                                    |
| `--name NAME`         | Name the box, for the container name and the spoken notifications                      |
| `--workspace`         | Mount the project at `/workspace` instead of its host path                             |
| `--no-share`          | Do not overlay any host `~/.claude` config, merge its settings or copy its MCP servers |
| `--no-share-settings` | Do not merge the host `settings.json`, do not overlay `CLAUDE.md`                      |
| `--no-shared-auth`    | Keep the Claude login per directory                                                    |
| `--no-shared-memory`  | Keep memory per directory and not per repository                                       |
| `--no-share-glab`     | Give the box a GitLab login of its own and not the host login                          |
| `--no-notify`         | Do not speak notifications                                                             |
| `--ping`              | Play a sound for a notification instead of speaking it                                 |
| `--allow-commit`      | Allow `git commit` and run `git add` with no prompt; `git push` stays blocked          |
| `-r`, `--resume [ID]` | Resume a conversation, as `claude --resume`                                            |
| `-c`, `--continue`    | Continue the last conversation, as `claude --continue`                                 |
| `--rebuild`           | Rebuild the image, after editing the `Dockerfile`                                      |
| `--list`              | List the boxes on this daemon and exit                                                 |
| `--help`              | Print the options                                                                      |

By default the project is mounted at its **real host path** inside the container
(`~/code/my-app` → `/Users/you/code/my-app`), so a file path that Testcontainers mounts is the same
in the box and on the host. See [Testcontainers](#testcontainers). Claude starts in that directory.

The settings below can be given as environment variables or in a config file, see
[Config file](#config-file).

| Variable                      | Default                                | What it does                                                                 |
| ----------------------------- | -------------------------------------- | ---------------------------------------------------------------------------- |
| `CLAUDE_BOX_HOME`             | `~/.claude-box`                        | Where the per-project state lives                                            |
| `CLAUDE_BOX_BLOCK`            | `git commit,git push`                  | Blocked commands                                                             |
| `CLAUDE_BOX_BLOCK_PATHS`      | `.m2/repository`                       | Blocked paths                                                                |
| `CLAUDE_BOX_CONFIG_DIRS`      | `dticket sonarcloud`                   | Directories under `~/.config` to mount                                       |
| `CLAUDE_BOX_CONTAINER_NAME`   | from the directory name                | Container name                                                               |
| `CLAUDE_BOX_KEEP`             | `0`                                    | `1` leaves the container up on exit                                          |
| `CLAUDE_BOX_NOTIFY`           | `speak`                                | `speak` says a line, `ping` plays a sound, and `off` turns notifications off |
| `CLAUDE_BOX_SOUND`            | `/System/Library/Sounds/Ping.aiff`     | The sound that `ping` plays                                                  |
| `CLAUDE_BOX_SHARED_AUTH`      | `1`                                    | `0` keeps the login per directory                                            |
| `CLAUDE_BOX_CREDENTIALS`      | `~/.claude-box/credentials.json`       | The shared login file                                                        |
| `CLAUDE_BOX_CLAUDE_JSON`      | `~/.claude-box/claude.json`            | The shared onboarding state                                                  |
| `CLAUDE_BOX_SHARE_SETTINGS`   | `1`                                    | `0` skips the settings merge                                                 |
| `CLAUDE_BOX_SHARE`            | `1`                                    | `0` overlays no host config, as `--no-share`                                 |
| `CLAUDE_BOX_SHARED_MEMORY`    | `1`                                    | `0` keeps memory per directory                                               |
| `CLAUDE_BOX_MEMORY`           | one store per repository               | The memory store                                                             |
| `CLAUDE_BOX_SHARE_GLAB`       | `1`                                    | `0` keeps the GitLab login per directory                                     |
| `CLAUDE_BOX_WORKSPACE`        | `0`                                    | `1` mounts the project at `/workspace`, as `--workspace`                     |
| `CLAUDE_BOX_ALLOW_COMMIT`     | `0`                                    | `1` allows `git commit`, as `--allow-commit`                                 |
| `CLAUDE_BOX_NO_GIT_COMMONDIR` | `0`                                    | `1` skips the worktree git mount                                             |
| `CLAUDE_BOX_CONFIG_FILE`      | `~/.config/claude-box/claude-box.conf` | The config file                                                              |

### Config file

The start script reads its settings from `~/.config/claude-box/claude-box.conf`, or from
`$XDG_CONFIG_HOME/claude-box/claude-box.conf` when `XDG_CONFIG_HOME` is set, so a preference such as
the notification sound is set once and not in the shell profile. `claude-box.example.conf` lists
every setting with its default. Copy it and remove the `#` in front of each setting to change:

```bash
mkdir -p ~/.config/claude-box
cp claude-box.example.conf ~/.config/claude-box/claude-box.conf
```

Each line is `NAME=value`, the same format as a dotenv file. A value may be quoted, a `#` at the
start of a line or after a space starts a comment, and a leading `~` is the home directory. The
script reads the file as data and does not run it as a shell script, so `$VAR` and command
substitution are not expanded. A name that is not a known setting stops the script with the file
name and line number, because a misspelled guardrail setting would otherwise be ignored with no
warning.

A flag wins over an environment variable, and an environment variable wins over the file. For
example, with `CLAUDE_BOX_NOTIFY=ping` in the file, `CLAUDE_BOX_NOTIFY=speak claude-box` speaks the
notification for one run, and `--no-notify` turns it off. A `CLAUDE_BOX_NOTIFY` other than `speak`,
`ping` or `off` stops the script, in the file and in the environment alike. `CLAUDE_BOX_CONFIG_FILE`
names another file, which must then be set in the environment.

### First-time setup inside the container

- **Claude login:** Claude prints an OAuth URL. Open it in a browser, approve, and paste the code
  back. All boxes share the login, so this is needed only once. See [Shared login](#shared-login).
- **GitLab:** No setup is needed. The box uses the host login. See [GitLab login](#gitlab-login).
- The host `~/.gitconfig` is mounted read-only, so commits get the right author. The image sets
  `safe.directory = *` in the system git config, so git does not refuse a mounted repository owned
  by another user.

### Names, `--list` and shutdown

The container is named `claude-box-<name-or-directory>` (`claude-box-my-app`) instead of the random
name compose would pick, so `docker ps` and `docker exec` stay readable with several boxes up. A
`-2`, `-3`, … suffix is added if the name is taken. Every box also has a `claude-box=1` label, so
`claude-box --list` (or `docker ps --filter label=claude-box`) finds them all, even a renamed one.

The container is stopped and removed when the script exits, including when the terminal window is
closed. `docker compose run --rm` on its own leaves the box running in that case. Set
`CLAUDE_BOX_KEEP=1` to leave it up.

### Spoken notifications

On macOS the box speaks a line through `say` when Claude finishes a turn or needs input, so nobody
has to watch the terminal. It says the `--name` value, or the directory name. The 60-second "waiting
for your input" notification is left out: it is not actionable and it misfires while background
agents are still running.

With `--ping`, or `CLAUDE_BOX_NOTIFY=ping`, the box plays a sound through `afplay` instead of
speaking, so a notification does not interrupt a call or music with a spoken sentence. The sound is
the macOS "Ping" sound, and `CLAUDE_BOX_SOUND` names another file, for example
`/System/Library/Sounds/Glass.aiff`. When that file does not exist, the start script says so and
plays nothing. The sound does not say which box finished, so with several boxes up the spoken line
is the clearer choice.

### Resume a conversation

The box passes `--resume` and `--continue` to Claude, with the same meaning as in `claude`:

```bash
claude-box --continue            # continue the last conversation here
claude-box --resume              # pick a conversation from a list
claude-box --resume <session-id> # resume that conversation
```

The transcripts are in the Claude home of the directory, on the host (see
[State and memory](#state-and-memory)), so they stay when the container stops. Run the command from
the same directory, and with `--workspace` if the first run used it: Claude lists only the
conversations of the path it starts in. Claude deletes transcripts older than `cleanupPeriodDays`
(30 days by default).

The box stores the options of each Claude run in the directory, in
`~/.claude-box/projects/<dir>-<hash>/last-args`. With no other options, `--resume` and `--continue`
use them again, so `claude-box --continue` starts the box as the last run did. Other options given
on the command line replace them. `--rebuild` is not stored, and a `--shell` run does not change the
file. Settings such as `CLAUDE_BOX_BLOCK` are not stored either, so the environment and the config
file at the time of the new run apply.

If a box for the directory is still running, for example after `CLAUDE_BOX_KEEP=1` and a closed
terminal, `--continue` attaches to the Claude process in it, with `docker attach`, instead of
starting a new container. The box keeps the settings it started with. `--rebuild` always starts a
new container.

### Git worktrees

In a worktree, `.git` is a file pointing at the parent repository, outside the mounted directory, so
git in the box cannot find its repository. `claude-box` bind-mounts that one parent `.git` directory
at its real host path. Nothing else from the parent repository is mounted, and the guardrails below
still apply.

### Stuck git lock files

Git leaves a lock file such as `.git/index.lock` behind when a git process is killed with SIGKILL
during a write. Every git process in the box writes a trace2 event file to `~/.claude/git-trace2`.
On the host, the path is `~/.claude-box/projects/<key>/claude/git-trace2`. Files older than two days
are deleted when the box starts.

When a lock is stuck, run `/usr/local/bin/git-lock-report` in the box. It is on the `PATH`:

```bash
git-lock-report          # git processes with no exit event, newest last
git-lock-report --all    # every git process
```

The newest process marked `NO EXIT` that ran a write command (`add`, `checkout`, `stash` and so on)
made the lock. `parents` shows what started it. `RUNNING` means the process is still alive and still
has the lock.

## Code navigation with sigmap

The image has [`sigmap`](https://sigmap.io/) installed globally. It builds an index of the function
and class signatures in a project. Claude uses the index to find the right files without reading the
whole codebase. It works offline.

Build the index once in the project, from Claude or from `--shell`:

```bash
sigmap                                 # index the project
sigmap ask "explain the auth flow"     # rank the files that answer a question
```

Claude also has the sigmap tools as a Model Context Protocol (MCP) server, with no setup. The image
has the server in `/etc/claude-box/mcp.json`, and the box starts Claude with
`--mcp-config /etc/claude-box/mcp.json`. Run `/mcp` in Claude to see it.

To start Claude by hand from `--shell`, pass the same flag:

```bash
claude --mcp-config /etc/claude-box/mcp.json --dangerously-skip-permissions
```

The box also gets the MCP servers that were added on the host with `claude mcp add`. Claude stores
those in the host `~/.claude.json`, which the box does not mount, so on every start the script
copies the user-scope servers, and the host's project-scope servers for the mounted directory, into
`~/.claude-box/projects/<dir>-<hash>/claude/host-mcp.json`. Claude loads that file as a second
`--mcp-config`. The file can contain tokens from the server config, so only its owner can read it. A
stdio server runs its command inside the Linux container, which means a server whose command is a
macOS path, such as `/opt/homebrew/bin/npx`, fails to start in the box. Remote servers over HTTP
work as they do on the host. `--no-share` skips the copy.

To add more MCP servers to every box, add them to `/etc/claude-box/mcp.json` in the `Dockerfile` and
run `claude-box --rebuild`. Do not use `sigmap mcp install claude`: it writes an absolute path into
the project's `.claude/settings.json`.

sigmap writes files into the project: `.context/` and `.github/copilot-instructions.md`.
`sigmap --adapter claude` adds a section to `CLAUDE.md`. Add these to `.gitignore`, or commit them
on purpose.

## State and memory

State lives on the host under `~/.claude-box/`:

```
~/.claude-box/
  projects/
    my-app-1a2b3c4d/
      claude/   <- Claude's home (settings, transcripts, credentials)
      glab/      <- glab config, only with --no-share-glab
      glab-host/ <- copy of the host glab config, made on every start
  memory/
    my-app-3bb5210e/  <- memory, one store per repository
```

The `<hash>` comes from the full path, so two directories with the same name do not collide, and
re-mounting a directory always reuses its state. The Maven cache (`~/.m2`), the Go cache (`~/go`)
and the PlatformIO cache (`~/.platformio`) are Docker volumes shared by all projects.

Memory is the one thing that is not per directory. Claude keeps it in
`~/.claude/projects/<working directory>/memory`, so the store depends on the path the project is
mounted at: every worktree, and `--workspace`, would start with an empty one. `claude-box` binds one
directory per repository onto that path instead, so every worktree of a project reads and writes the
same memory. What Claude learns about the project is there on the next branch.

This is the right scope, because memory holds the user's preferences, the project's goals and its
constraints, which belong to the project and not to a branch.

The repository is found with `git rev-parse --git-common-dir`, which gives the same answer from the
main checkout and from every worktree. Outside a git repository the store is per directory.

| Variable / flag           | Effect                                                    |
| ------------------------- | --------------------------------------------------------- |
| `CLAUDE_BOX_MEMORY=<dir>` | Use this directory as the store.                          |
| `--no-shared-memory`      | Keep memory per directory (`CLAUDE_BOX_SHARED_MEMORY=0`). |

A store left from before memory moved out of the per-directory Claude home is moved into the shared
one on the first run, if the shared one is still empty.

## GitLab login

`glab` reads its configuration from `$GLAB_CONFIG_DIR`, else `$XDG_CONFIG_HOME/glab-cli`, else
`~/.config/glab-cli`. On macOS it uses `~/Library/Application Support/glab-cli` when
`~/.config/glab-cli` does not exist. The script finds the host directory the same way. On every
start it copies `config.yml` and `aliases.yml` to `~/.claude-box/projects/<key>/glab-host` and
mounts that at `~/.config/glab-cli` in the box, so `glab` in the box is logged in as the host user
and needs no setup. A change to the config in the box does not reach the host, and the next start
replaces it.

The copy has `use_keyring: "false"`. The container has no keyring, and with `"true"` glab fails on
the missing keyring before it reads `GITLAB_TOKEN`.

The token itself is often not in that directory. `glab auth login` puts it in the operating system
keyring whenever there is one, which is the default on macOS, and the container has no keyring. So
when the config file has no token, the script asks the host's own `glab` for it and passes it in as
`GITLAB_TOKEN`:

```bash
glab auth status --show-token
```

That runs in the project directory, so a project on a self-managed instance gets that instance's
token and not the one for whatever host is the default. When `GITLAB_TOKEN` is set, the script uses
that value and does no keyring lookup. `GITLAB_HOST` is passed through when it is set.

The token is passed with `docker run -e`, so it is in the host's process list while the `docker`
command runs, and in `docker inspect` for the life of the container. Both are on the user's own
machine, where the token is readable anyway.

`git` uses the same token. The box has no SSH key, so the image rewrites `git@gitlab.com:` remotes
to HTTPS and gives git `GITLAB_TOKEN` as the password. This is in git's system config in the image.
The remote URLs in the repository do not change.

| Flag / variable    | Effect                                                                                                                                |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| `--no-share-glab`  | Use a login of its own, under `~/.claude-box/projects/<key>/glab`. Run `glab auth login` in the box once (`CLAUDE_BOX_SHARE_GLAB=0`). |
| `GITLAB_TOKEN=...` | Use this token, whatever the host config says.                                                                                        |

## Host config sharing

The host `~/.claude` is **not** used as the container's home. That would break Claude, which needs
to _write_ credentials, memory and runtime state, and it would undo the per-directory isolation.
Instead the static parts are overlaid **read-only** on top of the per-project home:

| Shared by default (read-only)                                                          | Not shared      |
| -------------------------------------------------------------------------------------- | --------------- |
| `skills/`, `commands/`, `agents/`, `rules/`, `scripts/`, `output-styles/`, `CLAUDE.md` | everything else |

`projects/`, `todos/` and the rest stay **writable and per-project**; memory is writable and
per-repository (see [State and memory](#state-and-memory)). `--no-share` overlays none of the host
config.

The host `settings.json` is not mounted. It is merged into the generated box settings, so the box
guardrails stay in force. The merged file sits at the **user** level, so a project's own
`.claude/settings.json` and `.claude/settings.local.json` still win and keep their model,
permissions and hooks. Hooks from every level all run, and permissions are a union where `deny`
beats `allow`. So a hook or `deny` rule set once on the host applies in every box, and the box
guardrails are merged last so they always win. `--no-share-settings` skips the merge and the
`CLAUDE.md` overlay.

One host setting is left out: `blockReadsOutsideWorkingDirectories`, at the top level or under
`permissions`. On the host it keeps Claude inside the project. In the box, Claude can only reach the
project and the mounts, so the setting would only stop it from using the container's own files. A
project's own `.claude/settings.json` can still set it.

### Shared login

The state key comes from the directory path, so every worktree of a repository is a separate
project, which would mean logging in again in each one. So the login is shared: one credentials file
at `~/.claude-box/credentials.json` is bind-mounted into every box at `~/.claude/.credentials.json`,
on top of the per-project home. The onboarding state (`~/.claude.json`) is shared the same way, so
the theme and login prompts do not come back either.

The shared file keeps working after a token refresh. Claude writes the file in place on login, and
on refresh its atomic rename fails with `EBUSY` against the bind-mount and falls back to an in-place
copy, so the host file stays in sync.

`--no-shared-auth` keeps both files per directory instead.

### App config (`~/.config/...`)

So that tools find their config at the usual path, `~/.config/dticket` and `~/.config/sonarcloud`
are mounted (if they exist on the host) at the same path in the box, read-write. No flag is needed.
Mount more with `CLAUDE_BOX_CONFIG_DIRS="dticket sonarcloud othertool"`. This is unaffected by
`--no-share`, which applies only to `~/.claude`. Add `:ro` to the line in `claude-box` to make a
mount read-only.

## Blocking specific commands

The box runs with `--dangerously-skip-permissions`, but `deny` rules **and** `PreToolUse` hooks are
still enforced in bypass mode. So the box shows no permission prompts, and specific commands stay
blocked. There are two lists, both written into the per-project Claude home and enforced by a
`PreToolUse` hook (`hooks/block-cmds.sh`) that reads the real command and blocks it with `exit 2`,
which catches compound commands and aliases. The deny rules are a second check, visible in
`settings.json`.

```bash
# Commands: each entry is a list of words that must appear in order
# ("git commit" matches "git … commit").
CLAUDE_BOX_BLOCK="git commit,git push" claude-box ~/code/app
CLAUDE_BOX_BLOCK="" claude-box ~/code/app          # off
claude-box --allow-commit ~/code/app               # allow only git commit

# Paths: any command whose text mentions one of these is blocked. This stops
# Claude decompiling jars or reading classes in the Maven repo, while `mvn`
# itself still works, because Maven never writes that path into the command.
CLAUDE_BOX_BLOCK_PATHS=".m2/repository,/secrets" claude-box ~/code/app
CLAUDE_BOX_BLOCK_PATHS="" claude-box ~/code/app    # off
```

The box rewrites its `settings.json` on each launch, so do not hand-edit it. Edit the two variables
instead.

> **Note:** `glab` and `git` reach the real remotes over the network with the user's token. The box
> limits access to the _filesystem_, not network actions. `git push` is blocked by default. To block
> calls such as `glab api --method POST` too, add them to `CLAUDE_BOX_BLOCK`.

## Testcontainers

Testcontainers works: the box bind-mounts the host Docker socket (`/var/run/docker.sock`), so
`mvn test` can start containers. They are **siblings** on the host daemon, not children of the box,
which is why three things matter.

1. **Networking is already set up.** The compose file sets
   `TESTCONTAINERS_HOST_OVERRIDE=host.docker.internal` and adds a `host-gateway` host entry, so
   Testcontainers reaches the ports the test containers expose. `getMappedPort()` and `getHost()`
   work as usual.
2. **File mounts work by default.** When a test bind-mounts a file (`MountableFile`,
   `withFileSystemBind`, `withClasspathResourceMapping`), the **host daemon** resolves the source
   path, not the box. The project is mounted at its real host path, so any path under it resolves
   the same on both sides. Under `--workspace` that no longer holds — nothing under `/workspace`
   exists on the host — so use `withCopyFileToContainer` / `withCopyToContainer`, which copy
   through the Docker API. Mounts of files _outside_ the project tree still have to exist on the
   host either way.
3. **Ryuk** cleans up leftover containers over the mounted socket. Set
   `TESTCONTAINERS_RYUK_DISABLED=true` in `docker-compose.yml` only when Ryuk fails.

Mounting the Docker socket gives the container root-level control of the host's Docker. That is the
deliberate trade-off for Testcontainers. When a project does not need Testcontainers, remove the
`/var/run/docker.sock` volume from `docker-compose.yml`.

## PlatformIO

The box has PlatformIO Core (`pio`) and `g++`, so Claude can build firmware with `pio run`, run the
tests of a `platform = native` environment with `pio test`, and run `pio check`. Platforms and
toolchains are downloaded on first use into the `claude-box-platformio` volume, which all boxes
share, so the next project does not download them again.

The box cannot reach boards plugged into the Mac, because Docker Desktop on a Mac does not pass such
devices into containers. Uploading firmware, the serial monitor and tests on a board therefore run
on the host, and Claude gives the command to run there.

The build folder is moved out of the project to `~/pio-workspace` in the box, with
`PLATFORMIO_WORKSPACE_DIR`. Without that, the Linux build in the box and the macOS build on the host
would share `.pio` in the project and overwrite each other. The folder is lost when the box stops,
so the first build in a new box compiles everything again.

## Host OS

Claude runs on Linux in the box, but the commands it gives the user, and the scripts it writes, run
on the host. The start script therefore passes the host OS to the box in `CLAUDE_BOX_HOST_OS`, for
example `macOS 15.2 (arm64)`, and the image puts `box-CLAUDE.md` at `/etc/claude-code/CLAUDE.md`.
Claude loads that file in every box, also with `--no-share`, and it tells Claude what differs on the
host: zsh, the macOS versions of `sed` and `find`, Homebrew, and the names of serial ports.

## Scrolling and copying text

Claude's fullscreen renderer draws its own screen and takes over the mouse, so the terminal cannot
scroll back through the output, and selecting text copies it straight away. The box turns that
renderer off with `CLAUDE_CODE_DISABLE_ALTERNATE_SCREEN=1` and `CLAUDE_CODE_DISABLE_MOUSE=1` in
`docker-compose.yml`, which means output goes to the terminal's normal scrollback, and text is
selected and copied in the host terminal as usual. The start script also sets `copyOnSelect` to
`false` in the box's `claude.json`, because Claude reads that key only from `~/.claude.json`.

## Shared defaults: rules and hooks

`suggestions/` holds a starting set of rules — how to write, what a commit message may say, and how
to reach GitLab — and the hooks that enforce them. The directory mirrors `~/.claude`, so the files can be copied by
hand, or installed with:

```bash
./install-defaults.sh              # install into ~/.claude
./install-defaults.sh --dry-run    # show what would change, write nothing
```

It needs `jq` on the host to merge the settings and `python3` to run the hooks. It merges, never
replaces: existing `allow`/`deny`/`ask` entries and hooks are kept, a hook is added only if its command is
not registered already, and a hook from an earlier install has its matcher brought up to date
instead of duplicated. A timestamped backup of `settings.json` is written first. Running it twice
changes nothing the second time, and an edited `allowlist.txt` is left alone. An older
`rules/gitlab-mr-review.md` is renamed to `gitlab-mr-review.md.bak-<date>`, because
`rules/gitlab.md` replaces it.

Installing on the host is enough for every box: `claude-box` mounts `~/.claude/rules`,
`~/.claude/skills` and `~/.claude/scripts` read-only and merges `~/.claude/settings.json`. Every hook is registered as
`$HOME/.claude/scripts/...`, which resolves on the host and inside a box alike, and each does
nothing when its file is absent, so a box started with `--no-share` has none of these rules and
hooks.

| Script (`scripts/`)                      | Runs                                                                         | What it reads                                                                                                                                                                                                                                                                                                                                           |
| ---------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `writing-style/check-forbidden-words.py` | before `Write`, `Edit`, `MultiEdit`, `NotebookEdit`                          | The text the call would write. A banned word blocks the write, and Claude rewords before anything reaches disk                                                                                                                                                                                                                                          |
| `writing-style/scan-changed-files.py`    | after every `Bash` call, and when Claude or a subagent stops                 | The added lines in `git diff`. The write has happened, so it names the file and line and Claude fixes it afterwards                                                                                                                                                                                                                                     |
| `bash/check-bash-command.py`             | before every `Bash` call                                                     | The command. It runs the three checks below in one process                                                                                                                                                                                                                                                                                               |
| `gitlab-mr/check-command.py`             | called by the above                                                          | A GitLab call. Raw HTTP to GitLab, a `glab api` call that changes data and `glab mr note` are blocked, and the message names the `post-draft.py` command to use                                                                                                                                                                                         |
| `git/commit-message.py`                  | called by the above                                                          | The message in a commit, a pull request or a merge request. A line that credits Claude blocks the call                                                                                                                                                                                                                                                  |
| `writing-style/review-notes.py`          | called by the above                                                          | The note text inside a `glab` or `post-draft.py` command, before it reaches GitLab                                                                                                                                                                                                                                                                      |
| `writing-style/inject-rules.py`          | on a user message, after a tool batch, before a file edit, before compaction | Nothing. It prints the rules again at the end of the context, without the word list a hook already enforces, but only when the last print is far back. It refuses an edit when the last print is five or more steps old, and prints on a user message when it is ten or more steps old. The refusal contains the rules, and Claude makes the edit again |
| `writing-style/check-prose-style.py`     | when the turn ends                                                           | The changed documentation lines and code comments, judged by a small model. Off by default                                                                                                                                                                                                                                                              |

`settings.json` registers the hooks, denies reads of `.env` and secrets, and asks before
`git commit` and `git push`. It allows `glab` reads and the `gitlab-mr` scripts, and denies
`glab api` calls with `POST`, `PUT`, `PATCH` or `DELETE`. `rules/writing-style.md`,
`rules/git-commits.md` and `rules/gitlab.md` are the guidance itself, loaded as global instructions
in every session.

Claude reaches GitLab only through `glab` and the scripts in `scripts/gitlab-mr/`. The rule is loaded
in every session, and the `gitlab-mr-review` skill in `skills/` has the review workflow.
`post-draft.py` posts, lists, edits and deletes draft notes, which only their author sees until they
publish them from the GitLab UI. Its `edit` mode sends the draft's position again, because a `PUT`
with only the text drops the position and the draft no longer shows on its line in the diff.
`find-line.py`, `diff-refs.py` and `unresolved-threads.py` only read.

The words to avoid are in `scripts/writing-style/words.txt`, and nowhere else. Each line gives the
word, the regex that matches every form of it, and the plain replacement. The hook builds its
regexes from that file and names the replacement when it blocks, so the next attempt does not have
to guess. `render-words.py` writes the list into the "Words to avoid" section of
`rules/writing-style.md`, and `install-defaults.sh` runs it. Add a word to `words.txt`, run the
installer, and both the hook and the rules are up to date.

A group marked `hook-only` is blocked but left out of the rules file. Latin, idioms and jargon nouns
are marked that way: a model hardly ever writes them, so a reminder in every session costs more than
the rare block does.

What each hook sees and misses, the allowlist, and the settings for the model-backed check are in
[`suggestions/README.md`](suggestions/README.md).

## Files

| File                      | Purpose                                                                           |
| ------------------------- | --------------------------------------------------------------------------------- |
| `claude-box`              | Start script: build, run, mounts, memory routing, guardrails                      |
| `claude-box.example.conf` | Every setting with its default, to copy to `~/.config/claude-box/claude-box.conf` |
| `docker-compose.yml`      | Service, volumes, Testcontainers env                                              |
| `Dockerfile`              | Image: git, glab, Maven, Java 25, Go, gcc, Node, Claude Code, sigmap, PlatformIO  |
| `box-CLAUDE.md`           | Instructions Claude loads in every box: the host OS and PlatformIO                |
| `entrypoint.sh`           | Fixes socket permissions, drops root → the `claude` user                          |
| `git-lock-report`         | Lists git processes that were killed, from the trace2 log                         |
| `install-defaults.sh`     | Installs `suggestions/` into `~/.claude`                                          |
| `suggestions/`            | Shared rules and hooks, laid out like `~/.claude`                                 |
