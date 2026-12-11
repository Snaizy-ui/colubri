"""Run a student's program in a separate process, limited in time and output.

This is not a sandbox: the code has the rights of whoever started the app.
That is fine on your own computer, not on a server open to other people.
"""

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from threading import Timer

MAX_OUTPUT = 20_000

HINTS = {
    "SyntaxError": "Python can't understand a line. Check the quotes, brackets and colons.",
    "IndentationError": "The indentation is wrong. The block under an if, a for or a def "
    "starts with 4 spaces.",
    "TabError": "Only use spaces to indent lines.",
    "NameError": "This name doesn't exist. A typo, or some missing quotes?",
    "TypeError": "These values don't go together, like text and a number.",
    "IndexError": "This slot of the list doesn't exist. The first one is number 0.",
    "ZeroDivisionError": "You can't divide by zero.",
    "ValueError": "This value isn't suitable.",
    "AttributeError": "This command doesn't exist for this value.",
    "EOFError": "input() isn't available here: give your variable a value instead.",
}


@dataclass
class Result:
    out: str
    error: str = ""


def run_student(code: str, timeout: float = 3) -> Result:
    with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(
            [sys.executable, "-I", "-X", "utf8", "-c", code],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=errors,
            cwd=folder,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        assert process.stdout
        stopped = False

        def stop() -> None:
            nonlocal stopped
            stopped = True
            process.kill()

        timer = Timer(timeout, stop)
        timer.start()
        with process.stdout:
            raw = process.stdout.read(MAX_OUTPUT + 1)
        if len(raw) > MAX_OUTPUT:
            process.kill()
        process.wait()
        timer.cancel()

        out = raw[:MAX_OUTPUT].decode("utf-8", "replace").replace("\r\n", "\n").rstrip("\n")
        if stopped:
            return Result(out, "The program never stops. Does your loop have an end?")
        if len(raw) > MAX_OUTPUT:
            return Result(out, "The program shows far too much.")
        if process.returncode:
            errors.seek(0)
            lines = errors.read().decode("utf-8", "replace").strip().splitlines()
            last = lines[-1] if lines else "The program stopped."
            hint = HINTS.get(last.split(":")[0], "")
            return Result(out, f"{hint}\n{last}" if hint else last)
        return Result(out)
