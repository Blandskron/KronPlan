"""Browser contracts for the shared Django controls."""

import pytest

from rooms import test_e2e as room_e2e

pytestmark = [pytest.mark.e2e, pytest.mark.django_db(transaction=True)]
room_table = room_e2e.table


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
    page.evaluate("""() => {
        window.closedDialog = new Promise(resolve => {
            const dialog = document.querySelector("#remove-player");
            dialog.addEventListener("close", () => resolve(true), {once: true});
        });
    }""")
    page.locator("#remove-player .button-danger").click()
    page.evaluate("window.closedDialog")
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
