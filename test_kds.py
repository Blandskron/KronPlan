"""Exercise the collected KDS bundle independently of the current KronPlan theme."""

import pytest
from django.core.management import call_command
from django.template import Context, Template
from django.templatetags.static import static

from config import settings as production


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
        path = tmp_path / url.removeprefix("/static/")
        assert path.is_file()
        paths["https://kds.test" + url] = path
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
