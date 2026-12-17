"""Exercise real HTTP and WebSocket traffic in two isolated browser sessions."""

import json
import os
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.e2e


def serve():
    # Keep Daphne's reactor and the test database out of Playwright's process.
    import django
    from django.conf import settings
    from django.core.management import call_command

    settings.DATABASES["default"]["NAME"] = sys.argv[1]
    django.setup()
    call_command("migrate", verbosity=0)
    from daphne.cli import CommandLineInterface

    CommandLineInterface().run(["-b", "127.0.0.1", "-p", sys.argv[2], "config.asgi:application"])


@pytest.fixture
def asgi_server(tmp_path, unused_tcp_port):
    url = f"http://127.0.0.1:{unused_tcp_port}"
    env = dict(
        os.environ,
        DJANGO_SETTINGS_MODULE="config.settings",
        DJANGO_DEBUG="True",
        DJANGO_ALLOWED_HOSTS="127.0.0.1",
        DATABASE_URL="sqlite:",
        REDIS_URL="",
    )
    env.pop("DJANGO_ALLOW_ASYNC_UNSAFE", None)
    args = [
        sys.executable,
        "-m",
        "rooms.test_round_asgi",
        str(tmp_path / "db"),
        str(unused_tcp_port),
    ]
    with subprocess.Popen(args, env=env) as server:
        try:
            deadline = time.monotonic() + 30
            while server.poll() is None and time.monotonic() < deadline:
                try:
                    with urlopen(url + "/health/", timeout=1) as response:
                        assert json.load(response) == {"status": "ok"}
                except URLError:
                    time.sleep(0.1)
                    continue
                yield url
                return
            pytest.fail("Daphne did not become ready")
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


def capture(page):
    frames = []
    page.on(
        "websocket", lambda ws: ws.on("framereceived", lambda raw: frames.append(json.loads(raw)))
    )
    return frames


def assert_private(page, frames, own):
    states = [f["payload"] for f in frames if f["type"] == "room.state"]
    assert len(states) >= 2 and states[-1]["your_vote"] == own
    assert any(f["type"] == "participant.voted" for f in frames)
    for event in frames:
        if event["type"] == "participant.voted":
            assert set(event) == {"type", "participant_id", "has_voted"}
        elif event["type"] == "room.state":
            state = event["payload"]
            assert state["your_vote"] in (None, own)
            assert not state["results"]
            assert all(p["current_vote"] is None for p in state["participants"])
        elif event["type"] == "participant.joined":
            assert event["participant"]["current_vote"] is None
        else:
            assert event["type"] == "participant.left"
    expect(page.locator(".participant-front")).to_have_text(["—", "—"])


def test_private_round_across_reconnect(asgi_server, page, new_context):
    host = page
    guest = new_context().new_page()
    host_frames, guest_frames = capture(host), capture(guest)
    host.goto(asgi_server + "/accounts/register/")
    host.fill("[name=username]", "facilitador")
    for field in ("password1", "password2"):
        host.fill(f"[name={field}]", "Ronda-prueba-4051")
    host.click("main form button[type=submit]")
    host.wait_for_url("**/dashboard/")
    host.goto(asgi_server + "/create/")
    host.fill("#id_name", "Estimación")
    host.press("#id_name", "Enter")
    host.wait_for_url("**/p/*/")
    guest.goto(host.url)
    guest.fill("#id_display_name", "Invitada")
    guest.press("#id_display_name", "Enter")
    for client in (host, guest):
        expect(client.locator(".table-seat")).to_have_count(2)
        expect(client.get_by_text("En vivo", exact=True)).to_be_visible()
    expect(guest.locator("#reveal-button, #reset-button")).to_have_count(0)
    host.click('[data-card="5"]')
    expect(guest.locator(".table-seat.has-voted")).to_have_count(1)
    guest.click('[data-card="8"]')
    for client in (host, guest):
        expect(client.locator(".table-seat.has-voted")).to_have_count(2)
        expect(client.locator(".participant-front")).to_have_text(["—", "—"])
    for client, own in ((host, "5"), (guest, "8")):
        client.reload()
        expect(client.locator('[aria-pressed="true"][data-card]')).to_have_attribute(
            "data-card", own
        )
    assert_private(host, host_frames, "5")
    assert_private(guest, guest_frames, "8")
    host.click("#reveal-button")
    for client in (host, guest):
        expect(client.locator(".is-me .participant-front")).to_have_text(
            "5" if client == host else "8"
        )
        expect(client.locator(".table-seat:not(.is-me) .participant-front")).to_have_text(
            "8" if client == host else "5"
        )
    host.click("#reset-button")
    for client, frames in ((host, host_frames), (guest, guest_frames)):
        expect(client.locator(".participant-front")).to_have_text(["—", "—"])
        expect(client.locator(".has-voted, [data-card][aria-pressed=true]")).to_have_count(0)
        assert [f["type"] for f in frames if f["type"].startswith("room.")][-2:] == [
            "room.revealed",
            "room.resetted",
        ]


if __name__ == "__main__":
    serve()
