"""Deck changes, accessible selection and private vote events."""

import pytest
from django.contrib.auth import get_user_model

from . import test_e2e
from .decks import FULL_DECK, SHORT_DECK
from .models import Participant, PokerRoom
from .test_websockets import connect_guest, connect_participant, wait_for

table = test_e2e.table


def emit(page, kind, **data):
    page.evaluate("msg => ws.onmessage({data: JSON.stringify(msg)})", {"type": kind, **data})


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("width", [320, 390, 701, 1440])
def test_hand(live_server, page, table, width):
    page.emulate_media(reduced_motion="reduce")
    test_e2e.enter_room(live_server, page, table, width=width)
    me = table["me"].pk
    page.evaluate(
        "() => { window.sent = []; send = (action, payload) => sent.push(payload.value) }"
    )
    cards = page.locator("#deck .poker-card")
    selected = page.locator('#deck [aria-pressed="true"]')
    assert cards.count() == 8
    for value in ("3", "5", "5"):
        page.keyboard.press(value)
    assert page.evaluate("sent") == ["3", "5", None]
    assert selected.count() == 0
    cards.last.focus()
    emit(page, "room.deck_changed", deck=FULL_DECK, expanded=True, cleared_participant_ids=[])
    assert cards.count() == 13
    assert page.locator("#deck :focus").get_attribute("data-card") == "?"
    page.keyboard.press("End")
    assert cards.last.get_attribute("aria-label") == "Votar pausa para café"
    assert cards.last.evaluate("""el => {
        const box = el.getBoundingClientRect();
        return box.left >= 0 && box.right <= innerWidth + 1;
    }""")
    page.keyboard.press("Enter")
    assert selected.get_attribute("data-card") == "Coffee"
    emit(page, "participant.voted", participant_id=me, has_voted=True)
    emit(page, "room.deck_changed", deck=SHORT_DECK, expanded=False, cleared_participant_ids=[me])
    assert selected.count() == 0
    assert page.evaluate("confirmedVote === null")
    assert page.locator("#deck :focus").count() == 1
    page.keyboard.press("Home")
    page.keyboard.press("Enter")
    emit(page, "error", message="Voto rechazado")
    assert selected.count() == 0
    payload = dict(
        room=dict(
            voting_status="voting",
            deck=FULL_DECK,
            deck_expanded=True,
            allow_playful_actions=True,
            recess_open=False,
        ),
        participants=[dict(id=me, has_voted=True, is_online=True)],
        active_issue=None,
        results=None,
        your_vote="89",
    )
    emit(page, "room.state", payload=payload)
    assert cards.count() == 13
    assert selected.get_attribute("data-card") == "89"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    emit(page, "room.resetted")
    assert selected.count() == 0
    page.locator(".seat-name").first.press("Enter")
    page.keyboard.press("5")
    assert selected.count() == 0


@pytest.mark.asyncio
@pytest.mark.django_db(transaction=True)
async def test_private_changes():
    owner = await get_user_model().objects.acreate(username="owner")
    room = await PokerRoom.objects.acreate(owner=owner, name="Mesa")
    await Participant.objects.acreate(room=room, user=owner, display_name="Owner")
    guest = await Participant.objects.acreate(room=room, display_name="Guest")
    host, _ = await connect_participant(room, owner)
    voter = await connect_guest(room, guest)
    await voter.connect()
    try:
        for value in ("0", "13", "?", None):
            await voter.send_json_to({"type": "vote.cast", "value": value})
            assert await wait_for(host, "participant.voted") == {
                "type": "participant.voted",
                "participant_id": guest.pk,
                "has_voted": value is not None,
            }
            await guest.arefresh_from_db()
            assert guest.current_vote == value
    finally:
        await voter.disconnect()
        await host.disconnect()
