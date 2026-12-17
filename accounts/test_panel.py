"""Navegación del panel con teclado y nombres sin espacios."""

import pytest
from django.urls import reverse

from rooms.models import PokerRoom


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
def test_panel_keyboard(live_server, page, django_user_model):
    owner = django_user_model.objects.create_user("demo", password="panel-test")
    PokerRoom.objects.create(owner=owner, name="A" * 100)
    history = PokerRoom.objects.create(owner=owner, name="Cierre", status="closed")
    page.emulate_media(reduced_motion="reduce")
    page.goto(live_server.url + reverse("login"))
    page.fill("[name=username]", owner.username)
    page.fill("[name=password]", "panel-test")
    page.keyboard.press("Enter")
    page.wait_for_url("**/accounts/dashboard/")
    filters = page.get_by_role("navigation", name="Filtrar salas por estado")
    filters.get_by_role("link", name="Activas").press("Enter")
    page.wait_for_url("**/?estado=activas")
    cards = page.locator(".dashboard-room-card")
    assert cards.count() == 1
    for width in (1440, 390, 320):
        page.set_viewport_size({"width": width, "height": 800})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert cards.evaluate("el => el.scrollWidth <= el.clientWidth")
    filters.get_by_role("link", name="Cerradas").press("Enter")
    page.wait_for_url("**/?estado=cerradas")
    assert cards.count() == 1
    cards.press("Enter")
    page.wait_for_url(live_server.url + reverse("room_detail", args=[history.public_id]))
