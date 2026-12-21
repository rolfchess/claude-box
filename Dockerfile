# syntax=docker/dockerfile:1
FROM maven:3.10-eclipse-temurin-25

ARG NODE_MAJOR=26
ARG GOSU_VERSION=1.20
ARG USERNAME=claude
ARG GO_VERSION=1.27.5
ARG SIGMAP_VERSION=8.89.0
ARG PLATFORMIO_VERSION=6.2.0
ARG GO_SHA256_AMD64=174b28eaedab04ef98bf14ee72d24122d14f66fcde618c76028b61d9f88fff91
ARG GO_SHA256_ARM64=6646f0fca41f88090aef3ebbfc2b93a80b33c329f16f8a140302809eea0ebbdb

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8

# ---------------------------------------------------------------------------
# Base tooling: git, curl, jq, ripgrep, gcc, g++, gosu, Node.js, Go, Docker CLI,
# glab, sigmap, PlatformIO, and Claude Code itself.
# ---------------------------------------------------------------------------
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        ca-certificates curl gnupg git jq less unzip ripgrep procps locales \
        python3 python-is-python3 python3-pip python3-venv gcc g++ libc6-dev; \
    \
    ARCH="$(dpkg --print-architecture)"; \
    \
    # --- gosu (used by the entrypoint to drop from root to the claude user) ---
    curl -fsSL "https://github.com/tianon/gosu/releases/download/${GOSU_VERSION}/gosu-${ARCH}" \
        -o /usr/local/bin/gosu; \
    chmod +x /usr/local/bin/gosu; \
    gosu --version; \
    \
    # --- Go (checksum from https://go.dev/dl/) ---
    case "${ARCH}" in \
        amd64) GO_SHA256="${GO_SHA256_AMD64}" ;; \
        arm64) GO_SHA256="${GO_SHA256_ARM64}" ;; \
        *) echo "no Go checksum for ${ARCH}" >&2; exit 1 ;; \
    esac; \
    curl -fsSL "https://go.dev/dl/go${GO_VERSION}.linux-${ARCH}.tar.gz" -o /tmp/go.tar.gz; \
    echo "${GO_SHA256}  /tmp/go.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/go.tar.gz -C /usr/local; \
    rm /tmp/go.tar.gz; \
    /usr/local/go/bin/go version; \
    \
    # --- Node.js (Claude Code is an npm package) ---
    curl -fsSL "https://deb.nodesource.com/setup_${NODE_MAJOR}.x" | bash -; \
    apt-get install -y --no-install-recommends nodejs; \
    \
    # --- Docker CLI (talks to the mounted host socket for Testcontainers) ---
    install -m 0755 -d /etc/apt/keyrings; \
    . /etc/os-release; \
    curl -fsSL "https://download.docker.com/linux/${ID}/gpg" -o /etc/apt/keyrings/docker.asc; \
    chmod a+r /etc/apt/keyrings/docker.asc; \
    echo "deb [arch=${ARCH} signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/${ID} ${VERSION_CODENAME} stable" \
        > /etc/apt/sources.list.d/docker.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends docker-ce-cli docker-compose-plugin; \
    \
    # --- glab (GitLab CLI), latest release for this arch ---
    GLAB_VERSION="$(curl -fsSL 'https://gitlab.com/api/v4/projects/gitlab-org%2Fcli/releases/permalink/latest' | jq -r .tag_name | sed 's/^v//')"; \
    curl -fsSL "https://gitlab.com/gitlab-org/cli/-/releases/v${GLAB_VERSION}/downloads/glab_${GLAB_VERSION}_linux_${ARCH}.tar.gz" \
        -o /tmp/glab.tar.gz; \
    tar -xzf /tmp/glab.tar.gz -C /tmp; \
    install /tmp/bin/glab /usr/local/bin/glab; \
    rm -rf /tmp/glab.tar.gz /tmp/bin; \
    glab --version; \
    \
    # --- Claude Code ---
    npm install -g @anthropic-ai/claude-code; \
    \
    # --- sigmap (code signature index for Claude, https://sigmap.io/) ---
    npm install -g "sigmap@${SIGMAP_VERSION}"; \
    sigmap --version; \
    \
    # --- PlatformIO Core, in its own virtualenv (Ubuntu forbids a system pip install) ---
    python3 -m venv /opt/platformio; \
    /opt/platformio/bin/pip install --no-cache-dir "platformio==${PLATFORMIO_VERSION}"; \
    ln -s /opt/platformio/bin/pio /usr/local/bin/pio; \
    ln -s /opt/platformio/bin/platformio /usr/local/bin/platformio; \
    pio --version; \
    \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------------
# Non-root user. Claude Code refuses to run with --dangerously-skip-permissions
# as root, so everything runs as this user (the entrypoint drops to it).
# ---------------------------------------------------------------------------
RUN useradd --create-home --shell /bin/bash "${USERNAME}" \
    && mkdir -p /home/${USERNAME}/.claude \
                /home/${USERNAME}/.config/glab-cli \
                /home/${USERNAME}/.m2 \
                /home/${USERNAME}/go \
                /home/${USERNAME}/.platformio \
                /workspace \
    && chown -R ${USERNAME}:${USERNAME} /home/${USERNAME} /workspace

# Mounted repositories can be owned by a user other than claude.
# Trust them in the system config, since ~/.gitconfig is mounted read-only.
RUN git config --system --add safe.directory '*'

# The owner and inode of a file differ between the host and the box, so git
# would see every file as changed and re-read the whole worktree. Compare only
# mtime, size and mode.
RUN git config --system core.checkStat minimal

# The box has no SSH key. Git reaches gitlab.com over HTTPS instead, with
# GITLAB_TOKEN as the password. The remote URLs in the repository do not change.
RUN git config --system url."https://gitlab.com/".insteadOf "git@gitlab.com:" \
    && git config --system --add url."https://gitlab.com/".insteadOf "ssh://git@gitlab.com/" \
    && git config --system credential."https://gitlab.com".helper \
        '!f() { echo username=oauth2; echo "password=$GITLAB_TOKEN"; }; f'

# git status and git diff do not refresh the index, so they never take
# index.lock. The repo is shared with the host, where other git processes run.
ENV GIT_OPTIONAL_LOCKS=0

# Every git process writes one trace2 event file here: its command line, its
# parent processes and its exit. A process with no exit event was killed.
# git-lock-report lists those. The directory is in the per-project Claude home,
# so it survives the container. The entrypoint creates it.
ENV GIT_TRACE2_EVENT=/home/claude/.claude/git-trace2

# Keep Maven's local repo + config under the claude user's home (mounted volume).
ENV MAVEN_CONFIG=/home/claude/.m2

# Go on the PATH. cgo is on, so `go test -race` works. The module cache and
# the build cache both live under ~/go (mounted volume).
ENV PATH=/usr/local/go/bin:/home/claude/go/bin:${PATH} \
    GOPATH=/home/claude/go \
    GOCACHE=/home/claude/go/cache \
    CGO_ENABLED=1 \
    CC=gcc

# PlatformIO keeps its platforms, toolchains and packages in ~/.platformio
# (mounted volume). The build folder (.pio) goes outside the mounted project,
# so builds in the box and on the host do not overwrite each other.
ENV PLATFORMIO_CORE_DIR=/home/claude/.platformio \
    PLATFORMIO_WORKSPACE_DIR=/home/claude/pio-workspace

# Instructions that Claude loads in every box, whatever the project or the
# host CLAUDE.md. They describe the box and the host it runs on.
COPY box-CLAUDE.md /etc/claude-code/CLAUDE.md

# MCP servers for every box. The start script passes this file to Claude with
# --mcp-config. `claude mcp add` at build time would not work: the box mounts
# its own ~/.claude.json over the one in the image.
RUN mkdir -p /etc/claude-box \
    && printf '%s\n' '{"mcpServers":{"sigmap":{"type":"stdio","command":"sigmap","args":["--mcp"]}}}' \
        > /etc/claude-box/mcp.json

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
COPY git-lock-report /usr/local/bin/git-lock-report
RUN chmod +x /usr/local/bin/entrypoint.sh /usr/local/bin/git-lock-report

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["claude", "--mcp-config", "/etc/claude-box/mcp.json", "--dangerously-skip-permissions"]
