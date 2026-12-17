"""Seat identity, reconnect snapshots and transient presence events."""

import pytest

from . import test_e2e

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]
table = test_e2e.table


def emit(page, kind, **data):
    page.evaluate("msg => ws.onmessage({data: JSON.stringify(msg)})", {"type": kind, **data})


@pytest.mark.parametrize("width", [390, 1440])
def test_seat_identity_after_reconnect(live_server, page, table, width):
    guest, removed = table["seat"](2)
    guest.display_name = "Tú <b>Equipo</b> " + "A" * 32
    guest.save()
    test_e2e.enter_room(live_server, page, table, width=width)
    me = table["me"]
    seat = page.locator(f"#participant-{guest.pk}")
    seat.locator(".seat-name").press("Enter")
    assert page.locator("#seat-details h2").text_content() == guest.display_name
    assert not page.locator("#seat-details h2 b").count()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.keyboard.press("Escape")
    assert seat.locator(".seat-name:focus").count() == 1
    emit(page, "participant.left", participant_id=guest.pk)
    assert seat.locator(".seat-state").inner_text() == "Ausente"
    assert seat.locator(".seat-reminder").is_hidden()
    assert seat.locator(".seat-avatar").is_disabled()
    person = dict(
        id=guest.pk,
        display_name=guest.display_name,
        is_online=True,
        has_voted=True,
        is_facilitator=False,
        avatar="pillo",
        pet="gato",
        color=0,
    )
    emit(page, "participant.joined", participant=person)
    assert seat.locator(".seat-state").inner_text() == "Votó"
    assert seat.locator(".seat-avatar").is_enabled()
    payload = dict(
        room=dict(
            voting_status="voting",
            allow_playful_actions=True,
            deck_expanded=False,
            recess_open=False,
        ),
        participants=[
            dict(person, id=me.pk, is_facilitator=True, display_name=me.display_name),
            person,
        ],
        active_issue=None,
        results=None,
        your_vote="5",
    )
    emit(page, "room.state", payload=payload)
    emit(page, "room.state", payload=payload)
    assert page.locator(".table-seat").count() == 2
    assert not page.locator(f"#participant-{removed.pk}").count()
    assert page.locator(".is-me .seat-crown").is_visible()
    assert seat.locator(".seat-avatar use").get_attribute("href") == "#face-pillo"
    assert seat.locator(".participant-front").text_content() == "—"
    assert page.locator('[data-card="5"]').get_attribute("aria-pressed") == "true"
