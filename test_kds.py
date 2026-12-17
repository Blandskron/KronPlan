"""Exercise the collected KDS bundle independently of the current KronPlan theme."""

import pytest
from django.core.management import call_command
from django.template import Context, Template
from django.templatetags.static import static

from config import settings as production
from rooms import test_e2e as room_e2e

room_table = room_e2e.table


@pytest.fixture
def collected_kds(settings, tmp_path):
    settings.DEBUG = False
    settings.STORAGES = production.STORAGES
    settings.STATIC_ROOT = tmp_path
    settings.STATICFILES_FINDERS = ["django.contrib.staticfiles.finders.FileSystemFinder"]
    settings.STATICFILES_DIRS = [("kds", settings.BASE_DIR / "static/kds")]
    call_command("collectstatic", interactive=False, verbosity=0)
    paths = {}
    for name in ("kronplan.css", "assets/inter.woff2", "assets/jetbrains-mono.woff2"):
        url = static(f"kds/{name}")
        assert url != f"/static/kds/{name}"
        path = tmp_path / url.removeprefix(settings.STATIC_URL)
        assert path.is_file()
        paths["https://kds.test/" + url.lstrip("/")] = path
    return paths


def test_collected_fonts_and_notices(collected_kds):
    css, inter, mono = collected_kds.values()
    contents = css.read_text(encoding="utf-8")
    for font in (inter, mono):
        assert font.name in contents
        assert font.read_bytes().startswith(b"wOF2")
    for notice in (
        "LICENSE",
        "THIRD_PARTY_NOTICES.md",
        "assets/inter.LICENSE",
        "assets/jetbrains-mono.LICENSE",
    ):
        assert (css.parent / notice).stat().st_size > 0


@pytest.mark.e2e
def test_kds_offline_isolation(browser, collected_kds):
    markup = Template("""
        {% load static %}
        <!doctype html><html lang="es"><head>
        <link rel="stylesheet" href="{% static 'kds/kronplan.css' %}">
        </head><body>
        <button class="k-button" id="outside">Control externo</button>
        {% for theme in themes %}
          <section class="kron" data-brand="kronplan" data-theme="{{ theme }}">
            <button class="k-button">Votar</button>
            <code>13</code>
          </section>
        {% endfor %}
        </body></html>
    """).render(Context({"themes": ["light", "dark"]}))
    origin = "https://kds.test/"
    requests = []

    def serve(route):
        url = route.request.url
        requests.append(url)
        if url == origin:
            route.fulfill(content_type="text/html; charset=utf-8", body=markup)
        elif url in collected_kds:
            path = collected_kds[url]
            mime = "text/css" if path.suffix == ".css" else "font/woff2"
            route.fulfill(path=path, content_type=mime)
        else:
            route.abort()

    context = browser.new_context(offline=True, java_script_enabled=False)
    try:
        page = context.new_page()
        page.route("**/*", serve)
        page.goto(origin)
        page.evaluate("document.fonts.ready.then(() => true)")
        assert set(requests) == {origin, *collected_kds}
        assert page.evaluate("Array.from(document.fonts, f => f.status)") == ["loaded", "loaded"]
        outside = page.locator("#outside")
        assert outside.evaluate("e => getComputedStyle(e).getPropertyValue('--kron-bg')") == ""
        assert outside.evaluate("e => getComputedStyle(e).display") != "inline-flex"
        for theme, bg, accent in (
            ("light", "rgb(255, 255, 255)", "#a35905"),
            ("dark", "rgb(13, 13, 13)", "#d97706"),
        ):
            root = page.locator(f"[data-theme={theme}]")
            assert root.evaluate("e => getComputedStyle(e).backgroundColor") == bg
            value = root.evaluate(
                "e => getComputedStyle(e).getPropertyValue('--kron-brand-foreground')"
            )
            assert value.strip().lower() == accent
            assert (
                root.locator("button").evaluate("e => getComputedStyle(e).display") == "inline-flex"
            )
    finally:
        context.close()


def test_theme_bootstrap_and_local_assets(client):
    response = client.get("/")
    html = response.content.decode()
    assert (
        html.index("kronplan-theme") < html.index("kds/kronplan.css") < html.index("css/style.css")
    )
    assert "fonts.googleapis" not in html and "fonts.gstatic" not in html
    policy = response["Content-Security-Policy"]
    assert "font-src 'self';" in policy and "fonts.googleapis" not in policy


@pytest.mark.e2e
def test_system_theme_before_paint_and_live_changes(live_server, page):
    page.emulate_media(color_scheme="light", reduced_motion="reduce")
    page.add_init_script("""
        if (!localStorage.getItem('kronplan-theme')) {
            localStorage.setItem('kronplan-theme','system');
        }
        requestAnimationFrame(() => {
            window.firstTheme = document.documentElement.dataset.theme;
        });
    """)
    requests = []
    page.on("request", lambda request: requests.append(request.url))
    page.goto(live_server.url)
    page.wait_for_function("window.firstTheme !== undefined")
    assert page.evaluate("window.firstTheme") == "light"
    root = page.locator("html.kron[data-brand=kronplan]")

    def check(mode, resolved):
        page.wait_for_selector(f"html[data-theme-mode={mode}][data-theme={resolved}]")
        assert root.evaluate("el => getComputedStyle(el).colorScheme") == resolved
        bg = root.evaluate("el => getComputedStyle(el).getPropertyValue('--kron-bg').trim()")
        assert page.locator('meta[name="theme-color"]').get_attribute("content") == bg
        assert page.locator("#theme-toggle").get_attribute("data-mode") == mode
        assert page.evaluate("localStorage.getItem('kronplan-theme')") == mode

    check("system", "light")
    page.emulate_media(color_scheme="dark")
    check("system", "dark")
    toggle = page.locator("#theme-toggle")
    toggle.focus()
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")
    assert toggle.evaluate("el => el.matches(':focus-visible')")
    assert toggle.evaluate("el => getComputedStyle(el).outlineStyle") == "solid"
    page.keyboard.press("Enter")
    page.emulate_media(color_scheme="light")
    check("dark", "dark")
    page.keyboard.press("Space")
    page.reload()
    page.emulate_media(color_scheme="dark")
    check("light", "light")
    page.evaluate("document.fonts.ready.then(() => true)")
    assert all(url.startswith(live_server.url + "/") for url in requests)
    assert any("inter.woff2" in url for url in requests)
    assert any("jetbrains-mono.woff2" in url for url in requests)


@pytest.mark.e2e
@pytest.mark.parametrize("denied", [False, True])
def test_theme_storage_fallback(live_server, page, denied):
    if denied:
        page.add_init_script("""
            Object.defineProperty(window, 'localStorage', {
                get() { throw new DOMException('blocked','SecurityError'); }
            });
        """)
    else:
        page.add_init_script("localStorage.setItem('kronplan-theme','invalid')")
    page.goto(live_server.url)
    assert page.locator("html").get_attribute("data-theme") == "dark"
    page.click("#theme-toggle")
    assert page.locator("html").get_attribute("data-theme") == "light"


@pytest.mark.e2e
@pytest.mark.django_db(transaction=True)
def test_room_controls_fit_at_tablet_width(live_server, page, room_table):
    page.set_viewport_size({"width": 720, "height": 450})
    room_e2e.enter_room(live_server, page, room_table)
    page.wait_for_selector(".room-top-actions")
    page.evaluate("document.fonts.ready.then(() => true)")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
