"""Export the static brand layouts using the existing Playwright test dependency."""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "static/brand/kp31"


def render():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 1100})
        page.goto((ROOT / "scripts/brand.html").as_uri())
        page.evaluate("document.fonts.ready.then(() => true)")
        assert page.evaluate("Array.from(document.images).every(img => img.naturalWidth)")
        page.locator("main").screenshot(path=OUT / "social.png")
        for theme in ("light", "dark"):
            page.locator(f"#{theme}").screenshot(
                path=OUT / f"logo-{theme}.png", omit_background=True
            )
        page.goto((OUT / "favicon.svg").as_uri())
        for size in (32, 180):
            page.set_viewport_size({"width": size, "height": size})
            page.screenshot(path=OUT / f"icon-{size}.png", omit_background=True)
        browser.close()


if __name__ == "__main__":
    render()
