#!/usr/bin/env python3
"""Run inside dbus-run-session; exercise the actual TUI, mpv, and MPRIS."""

import fcntl
import json
import os
from pathlib import Path
import pty
import re
import select
import signal
import sqlite3
import struct
import subprocess
import sys
import tempfile
import termios
import time


def seed_collection(root, count):
    """Seed cached metadata, without touching music or the user's database."""
    tracks, albums = [], []
    for i in range(count):
        album_number = i // 15
        artist = f"Artist {album_number % 100:03}"
        album_id = f"a{album_number}"
        title = f"Album {album_number:04}"
        if i % 15 == 0:
            albums.append(dict(id=album_id, title=title, artist=artist, tracks=[],
                               inferred_artist=False, warning=False))
        albums[-1]["tracks"].append(f"t{i}")
        tracks.append(dict(id=f"t{i}", path=str(root / "music" / f"{i}.mp3"),
                           album_id=album_id, album=title, album_artist=artist,
                           title=f"Track {i:05}", artist=artist, contributors=[artist],
                           disc=1, number=i % 15 + 1, duration=120.0))
    albums.sort(key=lambda a: (a["artist"], a["title"], a["id"]))
    state = root / "state" / "omusic"
    state.mkdir(parents=True)
    with sqlite3.connect(state / "collection.sqlite3") as database:
        database.execute("CREATE TABLE snapshots(name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        database.execute("INSERT INTO snapshots VALUES (?, ?)",
                         ("collection", json.dumps(dict(tracks=tracks, albums=albums))))
    return len(albums)


def run(binary, latency_tracks=None):
    with tempfile.TemporaryDirectory(prefix="omusic-smoke-") as temporary:
        root = Path(temporary)
        music = root / "music" / "Album"
        if latency_tracks is None:
            music.mkdir(parents=True)
        else:
            album_count = seed_collection(root, latency_tracks)
        runtime = root / "run"
        runtime.mkdir(mode=0o700)
        for number, title in ([] if latency_tracks else [(1, "First"), (2, "Last")]):
            subprocess.run(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                 "sine=frequency=440:duration=8", "-metadata", f"title={title}",
                 "-metadata", f"artist={'Aster' if number == 1 else 'Mira'}",
                 "-metadata", "album_artist=Zed",
                 "-metadata", "album=Signals", "-metadata", f"track={number}",
                 str(music / f"{number}.mp3")], check=True,
            )
        env = dict(os.environ, TERM="xterm-256color", XDG_STATE_HOME=str(root / "state"),
                   XDG_CONFIG_HOME=str(root / "config"), XDG_RUNTIME_DIR=str(runtime))
        stale_events = os.environ.get("OMUSIC_TEST_STALE_EVENTS") == "1"
        if stale_events:
            helpers = root / "helpers"
            helpers.mkdir()
            (helpers / "mpv").symlink_to(Path("tests/support/fake_mpv.py").resolve())
            env["PATH"] = str(helpers) + os.pathsep + env["PATH"]
        master, slave = pty.openpty()
        slave_path = os.ttyname(slave)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 120, 0, 0))
        process = subprocess.Popen([binary, "--root", str(music.parent), "--audio-null"],
                                   stdin=slave, stdout=slave, stderr=slave, env=env,
                                   start_new_session=True)
        os.close(slave)
        output = bytearray()

        def drain():
            while select.select([master], [], [], 0)[0]:
                try:
                    data = os.read(master, 65536)
                except OSError:
                    break
                if not data:
                    break
                output.extend(data)
                if b"\x1b[6n" in data:
                    os.write(master, b"\x1b[1;1R")

        def wait(condition, description):
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                drain()
                if condition():
                    return
                assert process.poll() is None, output.decode(errors="replace")
                time.sleep(0.002 if latency_tracks else 0.04)
            raise AssertionError(f"Timed out: {description}\n" + output.decode(errors="replace"))

        def bus(*args):
            return subprocess.run(["busctl", "--user", *args], env=env, capture_output=True, text=True)

        def property_value(name):
            return bus("get-property", "org.mpris.MediaPlayer2.omusic", "/org/mpris/MediaPlayer2",
                       "org.mpris.MediaPlayer2.Player", name).stdout

        def call(name, *args):
            result = bus("call", "org.mpris.MediaPlayer2.omusic", "/org/mpris/MediaPlayer2",
                         "org.mpris.MediaPlayer2.Player", name, *args)
            assert result.returncode == 0, result.stderr

        def redraw(width):
            # A resize forces a complete frame instead of incremental terminal updates.
            drain()
            output.clear()
            fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 30, width, 0, 0))
            process.send_signal(signal.SIGWINCH)
            wait(lambda: b"e errors" in output, "complete resized browser frame")
            return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output.decode(errors="replace"))

        def keys(value, expected):
            drain()
            output.clear()
            os.write(master, value)
            wait(lambda: expected.encode() in output, f"keyboard navigation to {expected}")

        try:
            if latency_tracks:
                # The unavailable fixture root preserves the seeded collection and
                # acknowledges completion of startup scanning before measurement.
                wait(lambda: b"Collection folder unavailable" in output, "startup scan finished")
                assert "Stopped" in property_value("PlaybackStatus")
                timings = []
                for _ in range(5):
                    drain()
                    output.clear()
                    started = time.monotonic()
                    os.write(master, b"j?")
                    wait(lambda: b"any key to close" in output, "scroll then Help")
                    timings.append(round((time.monotonic() - started) * 1000, 1))
                    os.write(master, b"\x1b")
                    time.sleep(0.15)
                    drain()
                print(json.dumps(dict(tracks=latency_tracks, albums=album_count,
                                      response_ms=timings, budget_ms=200)), flush=True)
                assert max(timings) < 200, "Scroll plus Help exceeded the 200 ms release-build budget"
                return
            wait(lambda: b"First" in output and b"Last" in output, "scanned tracks in TUI")
            assert "Stopped" in property_value("PlaybackStatus")
            wait(lambda: "true" in property_value("CanPlay"), "album playback available with an empty queue")
            artists = redraw(70)
            assert "Album artists" in artists, artists
            assert "Zed" in artists and "Aster" not in artists and "Mira" not in artists, artists
            keys(b"\r", "Signals")
            albums = redraw(71)
            assert "Albums · Zed" in albums and "Appears on" not in albums, albums
            keys(b"/Mira\r", "Appears on")
            albums = redraw(72)
            assert "Albums · Mira" in albums and "Appears on" in albums, albums
            keys(b"\r", "◆")
            tracks = redraw(73)
            assert "First" in tracks and "Last" in tracks and "◆" in tracks, tracks
            keys(b"h", "Appears on")
            keys(b"h", "artists")
            artists = redraw(75)
            assert "Album artists" in artists and "Mira" not in artists, artists
            os.write(master, b"k")
            redraw(120)
            os.write(master, b"jjj\r\r\r")
            wait(lambda: "Playing" in property_value("PlaybackStatus"), "keyboard playback")
            wait(lambda: "First" in property_value("Metadata"), "desktop track metadata")
            if stale_events:
                call("Next")
                wait(lambda: "Last" in property_value("Metadata"), "replacement track selected")
                time.sleep(0.4)
                assert "Playing" in property_value("PlaybackStatus"), "Old EOF must not stop the replacement track"
                os.write(master, b"q")
                process.wait(timeout=5)
                assert process.returncode == 0
                print("PASS: delayed EOF is not attributed to the replacement track")
                return
            # Browser playback has not implicitly populated the explicit queue.
            keys(b"Q", "0 entries")
            keys(b"\r?", "any key to close")
            assert "First" in property_value("Metadata"), "Enter on an empty queue must not switch playback"
            keys(b"xQ", "Tracks")
            # Add the highlighted track, then a complete album while queue playback runs.
            keys(b"jaQ", "1 entries")
            assert "First" in property_value("Metadata"), "Append must not interrupt album playback"
            os.write(master, b"\r")
            wait(lambda: "Last" in property_value("Metadata"), "explicit queue playback")
            keys(b"QhaQ", "3 entries")
            os.write(master, b"z")
            wait(lambda: "true" in property_value("Shuffle"), "queue shuffle exposed to desktop")
            # Manual browser playback preserves the queue and ignores its shuffle setting.
            os.write(master, b"Qlk\r")
            wait(lambda: "First" in property_value("Metadata"), "browser track exits queue mode")
            wait(lambda: "false" in property_value("Shuffle"), "album mode ignores queue shuffle")
            keys(b"Q", "3 entries")
            os.write(master, b"\r")
            wait(lambda: "Last" in property_value("Metadata"), "retained queue reactivation")
            # Clearing the active queue falls back to the browser's selected First track.
            os.write(master, b"C")
            wait(lambda: "First" in property_value("Metadata"), "clear active queue returns to album mode")
            keys(b"Q", "Tracks")
            call("Pause")
            wait(lambda: "Paused" in property_value("PlaybackStatus"), "MPRIS pause")
            call("Next")
            wait(lambda: "Last" in property_value("Metadata"), "MPRIS next")
            call("Play")
            wait(lambda: "Playing" in property_value("PlaybackStatus"), "MPRIS play")
            before = property_value("Position")
            call("Seek", "x", "1000000")
            wait(lambda: property_value("Position") != before, "MPRIS seek")
            repeat_launch = subprocess.run([binary], env=env, capture_output=True, text=True, timeout=5)
            assert repeat_launch.returncode == 0 and "already running" in repeat_launch.stdout
            keys(b"?", "any key to close")
            keys(b"xQ", "0 entries")
            fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 20, 60, 0, 0))
            process.send_signal(signal.SIGWINCH)
            wait(lambda: b"reorder" in output, "queue view")
            os.write(master, b"C")
            wait(lambda: "Last" in property_value("Metadata"), "clearing an empty queue preserves album playback")
            assert "Playing" in property_value("PlaybackStatus")
            os.write(master, b"q")
            process.wait(timeout=5)
            assert process.returncode == 0, output.decode(errors="replace")
            assert not (runtime / "omusic" / "mpv.sock").exists()
            assert bus("status", "org.mpris.MediaPlayer2.omusic").returncode != 0
            # Reopen through the real binary, verify it remains stopped, then SIGHUP.
            reopened = os.open(slave_path, os.O_RDWR)
            process = subprocess.Popen([binary, "--audio-null"], stdin=reopened, stdout=reopened,
                                       stderr=reopened, env=env, start_new_session=True)
            os.close(reopened)
            wait(lambda: "Stopped" in property_value("PlaybackStatus"), "stopped restoration")
            assert "Last" in property_value("Metadata"), "album track metadata survives restoration without a queue"
            call("Play")
            wait(lambda: "Playing" in property_value("PlaybackStatus"), "resume restored album mode")
            process.send_signal(signal.SIGHUP)
            process.wait(timeout=5)
            assert process.returncode == 0
            assert not (runtime / "omusic" / "mpv.sock").exists()
            print("PASS: terminal browsing, mpv playback, MPRIS metadata/controls, queue, resize, single instance, exit and SIGHUP cleanup")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
            os.close(master)


if __name__ == "__main__":
    binary = str(Path(sys.argv[1]).resolve())
    if sys.argv[2:] == ["--latency"]:
        for count in (1000, 3000, 10834):
            run(binary, latency_tracks=count)
    else:
        run(binary)
