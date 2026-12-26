"""Check preedit background restoration and mouse reports in a Hangul PTY."""

import fcntl
import os
import pathlib
import pty
import select
import struct
import sys
import tempfile
import termios
import time

CHILD = """
import os, sys, tty
tty.setraw(0)
with open(sys.argv[1], 'ab', buffering=0) as output:
    print('READY\\033[2J\\033[H\\033[48;2;32;34;36m   \\033[0m\\033[H', end='', flush=True)
    while True:
        data = os.read(0, 4096)
        if not data:
            break
        output.write(data)
"""


def check(binary, tmp):
    keys = tmp / 'keys.scm'
    keys.write_text('(define-key byeoru-on-key? \'("<Control> "))\n'
                    '(define-key byeoru-latin-key? \'("<Control> "))\n')
    output = tmp / 'output'
    output.touch()
    pid, fd = pty.fork()
    if not pid:
        for name in ('UIM_FEP_PID', 'LIBUIM_VANILLA', 'STY', 'WINDOW'):
            os.environ.pop(name, None)
        os.environ.update(TERM=sys.argv[2] if len(sys.argv) > 2 else 'linux', LC_ALL='C.UTF-8', LIBUIM_USER_SCM_FILE=str(keys))
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', 30, 160, 0, 0))
        os.execl(binary, binary, '-u', 'byeoru', '-e', sys.executable, '-c',
                 CHILD, str(output))

    queries = 0
    display = bytearray()

    def pump(seconds, ready=False):
        nonlocal queries
        deadline = time.monotonic() + seconds
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([fd], [], [], left)[0]:
                return
            display.extend(os.read(fd, 8192))
            # Emulate terminal cursor position replies.
            while display.count(b'\033[6n') > queries:
                os.write(fd, b'\033[2;2R' if queries in (1, 2) else b'\033[1;1R')
                queries += 1
            if ready and b'READY' in display:
                return

    def send(data, delay=0.05):
        os.write(fd, data)
        pump(delay)

    def expect_display(data, start):
        deadline = time.monotonic() + 5
        while data not in display[start:] and time.monotonic() < deadline:
            pump(0.02)
        assert data in display[start:], display[start:]

    def expect(data):
        deadline = time.monotonic() + 1
        while len(output.read_bytes()) < len(data) and time.monotonic() < deadline:
            pump(0.02)
        assert output.read_bytes() == data, (data, output.read_bytes())

    try:
        pump(60, ready=True)
        assert b'READY' in display, display[-200:]
        # 조합을 취소하면 한글이 차지했던 두 칸에 원래 배경색을 복원한다.
        pump(0.1)
        send(b'\0')
        for keys, syllable in ((b'r', 'ㄱ'), (b'k', 'ㅏ'), (b'rk', '가'), (b'gks', '한')):
            start = len(display)
            send(keys)
            expect_display(syllable.encode(), start)
            start = len(display)
            for _ in keys:
                send(b'\x7f')
            expect_display(b'48;2;32;34;36m  ', start)
            expect(b'')
        send(b'\0')
        move = b'\033[<35;89;17M'
        wheel = b'\033[<65;144;30M'
        click = b'\033[<0;7;1M\033[<0;7;1m'
        legacy = b'\033[M !!'
        send(move)
        expected = move
        for event in (wheel, click, legacy, move * 20):
            send(b'\0')
            send(b'gks')
            send(event)
            send(b'rmf')
            send(b'\0')
            expected += event + '한글'.encode()
            expect(expected)
        send(b'\0')
        send(b'gk' + move + b's')
        send(wheel[:5], 0.003)
        send(wheel[5:])
        send(b'\0')
        expected += move + wheel + '한'.encode()
        expect(expected)
    finally:
        os.close(fd)
        os.waitpid(pid, 0)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        check(sys.argv[1], pathlib.Path(directory))
