"""The current story and all seats stay usable at the room capacity."""

import pytest

from . import test_e2e
from .models import Issue
from .services import MAX_PARTICIPANTS

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]
table = test_e2e.table


@pytest.mark.parametrize("people", [8, 11, 14, 18, MAX_PARTICIPANTS])
def test_stage_geometry(live_server, page, table, people):
    table["seat"](people - 1)
    page.emulate_media(reduced_motion="reduce")
    test_e2e.enter_room(live_server, page, table)
    for width in (1440, 1101, 821, 701):
        page.set_viewport_size({"width": width, "height": 900})
        report = page.evaluate("""async () => {
            layoutSeats();
            await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
            const stage = document.querySelector('#table-stage').getBoundingClientRect();
            const boxes = seatList().map(s => s.getBoundingClientRect());
            return {
                count: boxes.length,
                outside: boxes.some(b => b.left < stage.left - 1 || b.right > stage.right + 1 ||
                    b.top < stage.top - 1 || b.bottom > stage.bottom + 1),
                overlap: boxes.some((a,i) => boxes.slice(i+1).some(b =>
                    a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom))
            };
        }""")
        assert report == {"count": people, "outside": False, "overlap": False}, width


def test_story_updates(live_server, page, table):
    story = Issue.objects.create(room=table["room"], title="A" * 100, description="B" * 300)
    test_e2e.enter_room(live_server, page, table, width=390)
    page.evaluate(
        """issue => ws.onmessage({data: JSON.stringify({type: 'issue.activated', issue})})""",
        {"id": story.pk, "title": story.title, "description": story.description},
    )
    assert page.locator(".room-issue small").text_content() == "En estimación"
    assert page.locator(".round-heading h1").inner_text() == story.title
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("#ws-status").get_attribute("role") == "status"
    page.evaluate(
        """id => ws.onmessage({data: JSON.stringify({
        type: 'issue.finished', issue: {id, final_result: '5'}
    })})""",
        story.pk,
    )
    assert page.locator(".room-issue small").text_content() == "Estimado · 5"
    assert not page.locator(".room-issue.is-active").count()
    assert page.locator(".round-heading h1").inner_text() == "Estimación libre"
