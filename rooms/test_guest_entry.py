"""Guest choices and room-scoped identity across validation and re-entry."""

import pytest
from django.urls import reverse

from .models import Participant, PokerRoom


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("width", [390, 1440])
def test_guest_entry(live_server, page, django_user_model, width):
    owner = django_user_model.objects.create_user("host")
    room = PokerRoom.objects.create(owner=owner, name="A" * 100)
    link = live_server.url + reverse("room_detail", args=[room.public_id])
    page.emulate_media(reduced_motion="reduce", color_scheme="dark")
    page.set_viewport_size({"width": width, "height": 844})
    page.goto(link)
    for size in (320, width):
        page.set_viewport_size({"width": size, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    name = page.locator("#id_display_name")
    name.fill("   ")
    page.get_by_role("radio", name="Gato").press("Space")
    page.get_by_role("radio", name="Violeta").press("Space")
    page.locator("#join-form button").press("Enter")
    page.locator('#id_display_name[aria-invalid="true"]:focus').wait_for(timeout=5000)
    assert page.get_by_role("alert").is_visible()
    assert page.get_by_role("radio", name="Gato").is_checked()
    assert page.get_by_role("radio", name="Violeta").is_checked()
    assert not Participant.objects.filter(room=room).exists()
    name.fill("Andrea")
    name.press("Enter")
    page.locator("#share-room").wait_for()
    first = Participant.objects.get(room=room)
    assert (first.display_name, first.pet, first.color_index) == ("Andrea", "gato", 0)
    page.goto(link)
    page.locator("#share-room").wait_for()
    assert not page.locator("#join-form").count()
    again = Participant.objects.get(room=room)
    assert again.pk == first.pk
    assert again.guest_token == first.guest_token
