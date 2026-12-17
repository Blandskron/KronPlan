"""Browser coverage for registration, recovery from validation errors and sign-in."""

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]


@pytest.mark.parametrize("width", [390, 1440])
def test_create_account_and_sign_in(live_server, page, width):
    page.set_viewport_size({"width": width, "height": 844})
    page.emulate_media(reduced_motion="reduce")
    page.goto(live_server.url + "/accounts/register/")
    form = page.locator(".auth-card form")
    user = form.locator("[name=username]")
    passwords = form.locator("[autocomplete=new-password]")
    assert user.get_attribute("autocomplete") == "username"
    assert passwords.count() == 2
    password = "Mesa-ejemplo-2358!"
    user.fill("maria")
    passwords.first.fill(password)
    passwords.last.fill("distinta")
    toggle = form.get_by_role("checkbox")
    toggle.press("Space")
    assert form.locator("[autocomplete=new-password][type=text]").count() == 2
    toggle.press("Space")
    assert form.locator("[type=password]").count() == 2
    form.locator("button").press("Enter")
    form.locator('[aria-invalid="true"]:focus').wait_for()
    assert form.locator("[role=alert]").is_visible()
    assert user.input_value() == "maria"
    assert passwords.first.input_value() == ""
    assert passwords.last.input_value() == ""
    passwords.first.fill(password)
    passwords.last.fill(password)
    passwords.last.press("Enter")
    page.wait_for_url("**/accounts/dashboard/")
    page.locator("nav:visible").get_by_role("button", name="Salir").press("Enter")
    page.wait_for_url("**/accounts/login/")
    page.goto(live_server.url + "/accounts/login/?next=/create/")
    user.fill("maria")
    current = form.locator("[autocomplete=current-password]")
    current.fill("incorrecta")
    current.press("Enter")
    form.locator("[role=alert]:focus").wait_for()
    assert current.input_value() == ""
    current.fill(password)
    current.press("Enter")
    page.wait_for_url("**/create/")


def test_login_without_javascript(live_server, browser, django_user_model):
    django_user_model.objects.create_user(username="equipo", password="prueba-local")
    page = browser.new_page(java_script_enabled=False)
    try:
        page.goto(live_server.url + "/accounts/login/")
        assert page.locator(".auth-visibility").is_hidden()
        page.fill("[name=username]", "equipo")
        page.fill("[name=password]", "prueba-local")
        page.click(".auth-card button")
        page.wait_for_url("**/accounts/dashboard/")
    finally:
        page.close()
