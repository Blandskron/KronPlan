"""Keyboard and layout contracts for the shared navigation."""

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]


@pytest.mark.parametrize("width", [390, 1440])
def test_keyboard_session(live_server, page, django_user_model, width):
    username = "equipo" * 20
    django_user_model.objects.create_user(username=username, password="navigation-test")
    page.set_viewport_size({"width": width, "height": 844})
    page.emulate_media(reduced_motion="reduce")
    page.goto(live_server.url)
    nav = page.locator("nav:visible")
    assert nav.locator('[aria-current="page"]').inner_text() == "Inicio"
    page.keyboard.press("Tab")
    assert page.locator(".skip-link:focus-visible").count() == 1
    page.keyboard.press("Enter")
    page.wait_for_selector("#main-content:focus")
    page.goto(live_server.url + "/")
    page.locator(".site-brand").focus()
    for _ in range(5):
        page.keyboard.press("Tab")
        if nav.locator("a:focus").count() and nav.locator("a:focus").inner_text() == "Ingresar":
            break
    page.keyboard.press("Enter")
    page.wait_for_url("**/accounts/login/")
    assert nav.locator('[aria-current="page"]').inner_text() == "Ingresar"
    page.fill("[name=username]", username)
    page.fill("[name=password]", "navigation-test")
    page.keyboard.press("Enter")
    page.wait_for_url("**/accounts/dashboard/")
    assert nav.locator('[aria-current="page"]').inner_text() == "Mis salas"
    for size in (320, 820, 821, 1021, width):
        page.set_viewport_size({"width": size, "height": 844})
        assert nav.count() == 1
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert nav.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
    nav.get_by_role("link", name="Nueva sala").press("Enter")
    page.wait_for_url("**/create/")
    assert nav.locator('[aria-current="page"]').inner_text() == "Nueva sala"
    nav.get_by_role("button", name="Salir").press("Enter")
    page.wait_for_url("**/accounts/login/")
    assert nav.get_by_text("Crear cuenta").is_visible()


def test_picker_and_footer(live_server, page):
    page.set_viewport_size({"width": 390, "height": 640})
    page.emulate_media(color_scheme="light", reduced_motion="reduce")
    page.goto(live_server.url)
    picker = page.get_by_role("combobox", name="Elegir tema")
    page.locator("#theme-toggle").focus()
    page.keyboard.press("Tab")
    assert picker.evaluate("el => el.matches(':focus-visible')")
    picker.press("End")
    page.wait_for_selector('html[data-theme-mode="system"][data-theme="light"]')
    page.reload()
    assert picker.input_value() == "system"
    page.emulate_media(color_scheme="dark")
    page.wait_for_selector('html[data-theme="dark"]')
    page.locator("#theme-toggle").press("Space")
    assert picker.input_value() == "dark"
    footer = page.locator(".site-footer a")
    footer.focus()
    assert footer.evaluate("""el =>
        el.getBoundingClientRect().bottom <= document.querySelector(".app-tabbar")
            .getBoundingClientRect().top
    """)
