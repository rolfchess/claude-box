# The claude-box container

You run inside a Linux container (Ubuntu) started by claude-box. The project is
mounted from the host, so the files you change are the same files the user sees.
The host, however, is a different machine with a different operating system. The
environment variable `CLAUDE_BOX_HOST_OS` names the host, for example
`macOS 15.2 (arm64)`. When it starts with `macOS`, the host is a Mac.

This matters whenever you write something that runs on the host and not in the
box: a command you ask the user to run, a script in the project, a Makefile
target or a path in a config file. On a Mac those run under zsh with the macOS
versions of `sed`, `find` and `date`, which take other options than the Linux
versions. Tools come from Homebrew, and serial ports
are named `/dev/cu.usbserial-*` or `/dev/cu.usbmodem*`, not `/dev/ttyUSB*`.
The project is mounted at the same path as on the host, unless it is mounted
at `/workspace`, but other paths in the box, such as `/home/claude`, do not exist
on the host.

## PlatformIO

PlatformIO Core (`pio`) is installed, so you can install platforms and
libraries, build firmware and run unit tests that do not need a board:

- Run `pio run` to build every environment in `platformio.ini`, or
  `pio run -e <env>` to build one.
- Run `pio test -e native` to run the tests of a `platform = native` environment
  with the box's own `gcc`.
- Run `pio check` for static analysis.

The box cannot reach boards plugged into the host, so it cannot upload firmware,
open a serial monitor or run tests on a board. For those, give the user the command to run on the
host, for example `pio run -e <env> -t upload` or `pio device monitor`.

The build folder is `$PLATFORMIO_WORKSPACE_DIR`, not `.pio` in the project, so
builds in the box do not overwrite the build on the host. Its contents are lost
when the box stops. Platforms and toolchains stay in the `~/.platformio` volume,
which all boxes share.
