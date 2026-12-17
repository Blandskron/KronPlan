import pytest

from . import test_e2e

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]
table = test_e2e.table


@pytest.mark.parametrize("width", [390, 1440])
def test_recess_keyboard_and_reduced_motion(live_server, page, table, width):
    table["seat"](3)
    page.emulate_media(reduced_motion="reduce")
    test_e2e.enter_room(live_server, page, table, width=width)
    page.evaluate("applyRecess(true)")
    floor = page.locator("#recess-floor")
    assert floor.is_visible()
    assert floor.get_attribute("tabindex") == "0"
    page.locator('[data-spot="cafetera"]').click()
    assert page.locator(".is-me.has-coffee").count() == 1
    floor.focus()
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    assert page.evaluate("walkerFrame === null && !document.querySelector('.is-walking')")
    assert not page.locator(".has-coffee").count()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("#deck .poker-card:enabled").count() == 8
    page.evaluate("applyRecess(false)")
    assert page.locator("#recess-switch:focus").count() == 1
    assert not floor.is_visible()


def test_recess_reopen_and_presence(live_server, page, table):
    guest = table["seat"](1)[0]
    test_e2e.enter_room(live_server, page, table)
    page.evaluate("applyRecess(true); moveMeTo(.5,.5); applyRecess(false); applyRecess(true)")
    page.evaluate(
        """id => {
        setEffects(false);
        moveMeTo(.11, .2);
        ws.onmessage({data: JSON.stringify({type: 'participant.left', participant_id: id})});
    }""",
        guest.id,
    )
    assert page.locator(".recess-walker").count() == 1
    assert page.locator(".is-me.has-coffee").count() == 1
    assert page.evaluate("walkerFrame === null")
    page.evaluate("applyRecess(false)")
    assert not page.locator(".recess-walker").count()
    assert page.locator(".is-me .seat-state").inner_text() != "En pausa"
