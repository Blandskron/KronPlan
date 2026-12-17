"""Brand exports and public sharing metadata."""

from struct import unpack

import pytest
from django.conf import settings
from django.templatetags.static import static


@pytest.mark.parametrize(
    ("asset", "dimensions"),
    [
        ("logo-light", (640, 208)),
        ("logo-dark", (640, 208)),
        ("icon-32", (32, 32)),
        ("icon-180", (180, 180)),
        ("social", (1200, 630)),
    ],
)
def test_brand_png(asset, dimensions):
    data = (settings.BASE_DIR / "static/brand/kp31" / f"{asset}.png").read_bytes()
    assert data.startswith(bytes.fromhex("89504e470d0a1a0a"))
    assert unpack(">II", data[16:24]) == dimensions


@pytest.mark.django_db
def test_public_preview(client):
    html = client.get("/accounts/login/?next=/p/secret/", secure=True).content.decode()
    image = "https://testserver" + static("brand/kp31/social.png")
    for key in ("og:image", "twitter:image"):
        assert f'"{key}" content="{image}"' in html
    assert "secret" not in html.split("</head>")[0]
    assert static("brand/kp31/favicon.svg") in html
    assert "KronPlan by Blandskron" in html


@pytest.mark.e2e
def test_brand_tracks_system_theme(live_server, page):
    page.add_init_script("localStorage.setItem('kronplan-theme', 'system')")
    page.goto(live_server.url)
    for theme in ("light", "dark"):
        page.emulate_media(color_scheme=theme)
        logo = page.locator(f".site-brand .brand-{theme}")
        logo.wait_for(state="visible")
        logo.evaluate("img => img.decode()")
        assert page.locator(".site-brand img:visible").count() == 1
        assert logo.evaluate("img => img.naturalWidth") == 640
