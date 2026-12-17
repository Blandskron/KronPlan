"""Creation, canonical invitation and manual clipboard fallback."""

import pytest
from django.urls import reverse

from .models import PokerRoom


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("width", [390, 1440])
def test_invite(live_server, page, browser, django_user_model, width):
    owner = django_user_model.objects.create_user("host", password="invite-test")
    page.set_viewport_size({"width": width, "height": 844})
    page.emulate_media(reduced_motion="reduce")
    page.goto(live_server.url + reverse("login"))
    page.fill("[name=username]", owner.username)
    page.fill("[name=password]", "invite-test")
    page.keyboard.press("Enter")
    page.wait_for_url("**/accounts/dashboard/")
    page.goto(live_server.url + reverse("create_room"))
    name = page.locator("#id_name")
    name.fill("   ")
    name.press("Enter")
    page.locator('[aria-invalid="true"]:focus').wait_for(timeout=5000)
    assert not owner.rooms.exists()
    name.fill("Mesa de prueba")
    page.locator(".create-panel form").evaluate(
        "form => { form.requestSubmit(); form.requestSubmit(); }"
    )
    page.wait_for_url("**/p/*/")
    room = PokerRoom.objects.get(owner=owner)
    link = live_server.url + reverse("room_detail", args=[room.public_id])
    assert page.url == link
    page.evaluate("history.replaceState(null, '', '?origen=test#privado')")
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    share = page.locator("#share-room")
    share.click()
    page.wait_for_function("async url => await navigator.clipboard.readText() === url", arg=link)
    page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined})")
    share.press("Enter")
    field = page.locator("#manual-invite input")
    field.wait_for()
    assert field.input_value() == link
    assert field.evaluate("e => e.selectionStart === 0 && e.selectionEnd === e.value.length")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.keyboard.press("Escape")
    assert share.evaluate("e => e === document.activeElement")
    guest = browser.new_page()
    try:
        guest.goto(link)
        assert guest.locator("[name=display_name]").is_visible()
    finally:
        guest.close()
