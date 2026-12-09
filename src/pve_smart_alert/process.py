# SPDX-License-Identifier: AGPL-3.0-or-later
"""Running an external program with a timeout.

Programs are started with an argument list, never through a shell, and in
their own process group, so that a timeout ends everything they started,
except a process stuck in disk I/O, whose wait is bounded (see
`run_with_timeout`); every component that runs a program uses this module
(ARCHITECTURE.md section 14).
"""

from __future__ import annotations

import contextlib
import os
import signal
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Protocol

# A process in disk I/O (D state) survives SIGKILL; the wait after the kill
# is limited so that it cannot hold the run.
KILL_GRACE_SECONDS: Final = 2.0


@dataclass(frozen=True)
class ProcessResult:
    """What running a program left behind."""

    returncode: int | None
    stdout: str
    stderr: str
    timed_out: bool

    @property
    def ok(self) -> bool:
        """Whether the program ran and ended with exit status 0."""
        return self.returncode == 0 and not self.timed_out

    @property
    def lines(self) -> tuple[str, ...]:
        """The standard error of the program, line by line; the standard output is not included."""
        return tuple(line for line in self.stderr.splitlines() if line.strip())


class ProcessRunner(Protocol):
    """Runs an external program.

    A protocol so that the code that runs programs can be tested on a machine
    that has none of them: no bridge, no mail command, no `pvesh` (ADR 0014,
    ADR 0016).
    """

    def __call__(
        self,
        command: Sequence[str | Path],
        *,
        input_text: str | None = ...,
        timeout: float,
    ) -> ProcessResult: ...


def run_with_timeout(
    command: Sequence[str | Path],
    *,
    input_text: str | None = None,
    timeout: float,
) -> ProcessResult:
    """Run a program and return its output.

    A program that does not end within `timeout` is killed with its process
    group and returned with `timed_out` set. A process in disk I/O (D state)
    survives the kill; the wait after it is limited, then the run continues.
    Raises `OSError` when it cannot be started.
    """
    process = subprocess.Popen(
        [str(argument) for argument in command],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        # Drive data is untrusted; output that is not valid UTF-8 must not
        # end the run (ARCHITECTURE.md section 14).
        encoding="utf-8",
        errors="replace",
        start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(input_text, timeout=timeout)
    except subprocess.TimeoutExpired:
        _kill_process_group(process)
        try:
            stdout, stderr = process.communicate(timeout=KILL_GRACE_SECONDS)
        except subprocess.TimeoutExpired:
            # The process is in disk I/O (D state) and survives SIGKILL; leave
            # it behind instead of waiting for it without a bound.
            _close_pipes(process)
            return ProcessResult(returncode=None, stdout="", stderr="", timed_out=True)
        return ProcessResult(returncode=None, stdout=stdout, stderr=stderr, timed_out=True)

    return ProcessResult(
        returncode=process.returncode, stdout=stdout, stderr=stderr, timed_out=False
    )


def _close_pipes(process: subprocess.Popen[str]) -> None:
    """Close the pipes of a process that survived the kill (D state)."""
    for stream in (process.stdin, process.stdout, process.stderr):
        if stream is not None:
            with contextlib.suppress(OSError):
                stream.close()


def _kill_process_group(process: subprocess.Popen[str]) -> None:
    """Kill a program and everything it started."""
    # A ProcessLookupError means it ended between the timeout and the kill.
    with contextlib.suppress(ProcessLookupError):
        os.killpg(os.getpgid(process.pid), signal.SIGKILL)
