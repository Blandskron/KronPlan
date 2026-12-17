"""Public CTAs, offline demo and the static Pages distribution."""

import re
from pathlib import Path

import pytest
from django.urls import reverse

ROOT = Path(__file__).resolve().parent


def test_readme_and_gallery_assets():
    for target in re.findall(r"\]\(([^)]+)\)", (ROOT / "README.md").read_text(encoding="utf8")):
        if not target.startswith(("http:", "https:", "#")):
            assert (ROOT / target).exists(), target
    for view in (
        "inicio",
        "acceso",
        "registro",
        "crear",
        "invitacion",
        "salas",
        "votacion",
        "resultados",
    ):
        for theme in ("dark", "light"):
            for width in (390, 1440):
                image = ROOT / f"docs/screenshots/current/{view}-{theme}-{width}.png"
                assert int.from_bytes(image.read_bytes()[16:20], "big") == width


def exercise_demo(page):
    cards = page.locator(".sample-table strong")
    button = page.locator(".sample-controls button")
    assert cards.all_text_contents() == ["K"] * 4
    button.press("Enter")
    assert cards.all_text_contents() == ["3", "5", "5", "8"]
    assert page.locator(".sample-controls [role=status]").inner_text() == "Votos: 3, 5, 5, 8"
    button.press("Space")
    assert cards.all_text_contents() == ["K"] * 4


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
def test_public_ctas(live_server, page):
    sockets = []
    page.on("websocket", lambda socket: sockets.append(socket.url))
    page.goto(live_server.url)
    exercise_demo(page)
    assert not sockets
    for action, label in (("register", "Crear cuenta gratis"), ("login", "Ingresar")):
        page.goto(live_server.url)
        page.locator(".landing-actions").get_by_role("link", name=label).press("Enter")
        page.wait_for_url(live_server.url + reverse(action))


@pytest.mark.e2e
def test_static_site_offline(page):
    page.context.set_offline(True)
    page.emulate_media(color_scheme="light", reduced_motion="reduce")
    page.goto((ROOT / "index.html").as_uri())
    exercise_demo(page)
    page.select_option("#theme", "system")
    page.reload()
    assert page.locator("html").get_attribute("data-theme") == "light"
    page.emulate_media(color_scheme="dark")
    page.wait_for_selector('html[data-theme="dark"]')
    for width in (320, 390, 720, 1440):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    for target in ("capturas", "instalar"):
        page.locator(f'a[href="#{target}"]').click()
        assert page.url.endswith("#" + target)
    page.select_option("#view", "resultados")
    page.select_option("#size", "390")
    image = page.locator(".gallery-image")
    image.evaluate("img => img.decode()")
    assert image.get_attribute("src").endswith("resultados-dark-390.png")
    assert image.evaluate("img => img.naturalWidth") == 390
