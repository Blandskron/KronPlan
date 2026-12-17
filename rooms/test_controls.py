"""Browser contracts for the shared Django controls."""

import pytest

from rooms import test_e2e as room_e2e

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]
room_table = room_e2e.table


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_round_button_contrast(live_server, page, room_table, theme):
    page.add_init_script(f"localStorage.setItem('kronplan-theme', '{theme}')")
    page.emulate_media(reduced_motion="reduce")
    room_e2e.enter_room(live_server, page, room_table)
    assert page.locator("html").get_attribute("data-theme") == theme
    for button in ("#reveal-button", "#reset-button"):
        ratio = page.locator(button).evaluate("""el => {
            function luminance(color) {
                const canvas = document.createElement("canvas");
                const ctx = canvas.getContext("2d");
                ctx.fillStyle = color;
                ctx.fillRect(0, 0, 1, 1);
                const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
                if (a !== 255) throw Error("Expected an opaque button");
                const linear = [r, g, b].map(x => x / 255).map(x =>
                    x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4);
                return .2126 * linear[0] + .7152 * linear[1] + .0722 * linear[2];
            }
            const style = getComputedStyle(el);
            const fg = luminance(style.color), bg = luminance(style.backgroundColor);
            return (Math.max(fg, bg) + .05) / (Math.min(fg, bg) + .05);
        }""")
        assert ratio >= 4.5, (button, theme, ratio)


def test_dialog_and_notifications(live_server, page, room_table):
    guest = room_table["seat"](1)[0]
    room_e2e.enter_room(live_server, page, room_table)
    page.evaluate("() => { window.commands = []; send = (...args) => commands.push(args); }")
    trigger = page.locator("[data-remove]").first
    trigger.evaluate("el => el.dataset.name = '<b>' + 'a'.repeat(120)")
    trigger.focus()
    trigger.press("Enter")
    page.wait_for_selector("#remove-player[open] [data-cancel]:focus")
    assert page.locator("#remove-player h2").inner_text().startswith("¿Expulsar a <b>")
    assert page.evaluate("document.querySelector('#remove-player').scrollWidth <= innerWidth")
    page.keyboard.press("Escape")
    page.wait_for_selector("[data-remove]:focus")
    trigger.press("Enter")
    page.locator("#remove-player [data-cancel]").click()
    page.wait_for_selector("[data-remove]:focus")
    assert page.evaluate("commands") == []
    trigger.press("Enter")
    page.locator("#remove-player .button-danger").click()
    assert not page.locator("#remove-player").is_visible()
    assert page.evaluate("commands") == [["participant.remove", {"participant_id": guest.pk}]]
    page.evaluate("showToast('Enlace copiado')")
    assert page.locator('#toast.show[role="status"]').inner_text() == "Enlace copiado"
    page.evaluate("showToast('Reintenta', true)")
    assert page.locator("#toast.is-error").inner_text() == "Reintenta"


def test_login_feedback_and_empty_dashboard(live_server, page, django_user_model):
    django_user_model.objects.create_user(username="nuevo", password=room_e2e.PASSWORD)
    page.goto(f"{live_server.url}/accounts/login/")
    page.fill("[name=username]", "nuevo")
    page.fill("[name=password]", "incorrecta")
    page.click(".stack-form .button-primary")
    page.wait_for_selector('[role="alert"] .errorlist')
    page.fill("[name=password]", room_e2e.PASSWORD)
    page.click(".stack-form .button-primary")
    page.goto(f"{live_server.url}/accounts/dashboard/")
    page.click(".empty-state .button-primary")
    page.wait_for_selector(".stack-form")
    page.fill(".stack-form input[name=name]", "Equipo")
    assert page.evaluate("""() => {
        const form = document.querySelector('.stack-form');
        form.addEventListener('submit', e => e.preventDefault(), {once: true});
        form.requestSubmit();
        return !form.dispatchEvent(new Event('submit', {cancelable: true}));
    }""")
    assert page.locator('.stack-form button[aria-busy="true"]:disabled').inner_text() == "Enviando…"
