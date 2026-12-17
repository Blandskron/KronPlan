"""Round summary, cancellation and authorization contracts."""

import pytest
from django.contrib.auth import get_user_model

from . import test_e2e
from .decks import FULL_DECK
from .models import Participant, PokerRoom
from .test_websockets import connect_guest, wait_for

table = test_e2e.table
pytestmark = pytest.mark.django_db(transaction=True)


@pytest.mark.asyncio
@pytest.mark.parametrize("action", ["room.reveal", "room.reset"])
async def test_guest_cannot_manage_round(action):
    owner = await get_user_model().objects.acreate(username="owner")
    room = await PokerRoom.objects.acreate(owner=owner, name="Mesa")
    voter = await Participant.objects.acreate(room=room, display_name="Ana", current_vote="5")
    guest = await connect_guest(room, voter)
    await guest.connect()
    try:
        await guest.send_json_to({"type": action})
        error = await wait_for(guest, "error")
        assert error["code"] == "invalid_action"
        await voter.arefresh_from_db()
        await room.arefresh_from_db()
        assert voter.current_vote == "5"
        assert room.voting_status == "voting"
    finally:
        await guest.disconnect()


@pytest.mark.e2e
def test_reset_cancels_countdown(live_server, page, table):
    test_e2e.enter_room(live_server, page, table)
    page.evaluate("""() => {
        const timers = new Map();
        let next = 0;
        const schedule = window.setTimeout, cancel = window.clearTimeout;
        window.setTimeout = fn => { timers.set(++next, fn); return next; };
        window.clearTimeout = id => timers.delete(id);
        try {
            playReveal([{id: myParticipantId, has_voted: true, current_vote: '8', is_online: true}],
                       {vote_count: 1, numeric_vote_count: 1, average: 8, has_consensus: true});
            ws.onmessage({data: JSON.stringify({type: 'room.resetted'})});
            for (const fn of timers.values()) fn();
        } finally {
            window.setTimeout = schedule;
            window.clearTimeout = cancel;
        }
    }""")
    assert page.locator("#round-result").is_hidden()
    assert page.locator("#table-count").text_content() == ""
    assert not page.locator(".table-seat.is-revealed").count()
    assert page.locator("#round-label").text_content() == "Votación abierta"
    assert page.locator("#reveal-button").is_visible()


@pytest.mark.e2e
@pytest.mark.parametrize("width", [320, 1440])
def test_result_breakdown_and_cleanup(live_server, page, table, width):
    page.emulate_media(reduced_motion="reduce")
    test_e2e.enter_room(live_server, page, table, width=width)
    page.evaluate("""() => setResults({vote_count: 0, numeric_vote_count: 0,
        average: null, has_consensus: false}, [])""")
    assert page.locator("#result-verdict").inner_text() == "Sin votos"
    page.evaluate("""() => setResults({vote_count: 2, numeric_vote_count: 0,
        average: null, has_consensus: true}, ['?', '?'].map(current_vote =>
            ({has_voted: true, current_vote})))""")
    assert page.locator("#result-average").inner_text() == "—"
    assert page.locator("#result-verdict").inner_text() == "Consenso"
    assert page.locator("#result-bars li").count() == 1
    assert page.locator("#result-bars small").text_content() == "2 votos · 100 %"
    page.evaluate(
        """cards => setResults({vote_count: cards.length, numeric_vote_count: 11,
        average: 21.0, has_consensus: false},
        cards.map(current_vote => ({has_voted: true, current_vote})))""",
        FULL_DECK,
    )
    assert page.locator("#result-bars li").count() == 13
    assert page.locator("#result-range").inner_text() == "0–89"
    if width == 1440:
        assert page.locator("#result-bars").evaluate("""el =>
            el.clientWidth > el.parentElement.clientWidth * 0.4""")
    assert page.locator("#result-bars").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    assert "11" in page.locator("#result-note").inner_text()
    page.evaluate("""() => {
        ws.onmessage({data: JSON.stringify({type: 'room.resetted'})});
    }""")
    assert page.locator("#round-result").is_hidden()
    assert page.locator("#result-bars").text_content() == ""
    for key in ["average", "range", "count", "verdict", "note"]:
        assert page.locator("#result-" + key).text_content() == ""
