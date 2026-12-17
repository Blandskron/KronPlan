"""Páginas de error con DEBUG apagado, que es como las ve la gente.

La 404 es el error más probable del producto: se entra por un enlace pegado a mano.
La 500 tiene que poder dibujarse aunque falle todo lo demás, así que no hereda la
base, no carga estáticos y no depende de la request.
"""

import pytest
from django.contrib.auth import get_user_model
from django.template import loader
from django.urls import path, reverse

PASSWORD = "pwd-12345"


def explode(request):
    raise RuntimeError("fallo simulado")


urlpatterns = [path("explota/", explode)]


@pytest.fixture(autouse=True)
def production(settings):
    settings.DEBUG = False


@pytest.mark.django_db
class TestNotFound:
    def test_a_mistyped_room_link_keeps_the_code_and_offers_the_home(self, client):
        response = client.get("/p/no-existe-esta-sala/")
        body = response.content.decode()
        assert response.status_code == 404
        assert "Aquí no hay nada" in body
        assert f'href="{reverse("home")}"' in body
        assert "Ir al inicio" in body
        assert "is-info" in body

    def test_an_account_goes_back_to_its_rooms(self, client):
        get_user_model().objects.create_user(username="ana", password=PASSWORD)
        client.login(username="ana", password=PASSWORD)
        body = client.get("/no/existe/").content.decode()
        assert f'href="{reverse("dashboard")}"' in body
        assert "Ir a Mis salas" in body

    def test_it_keeps_the_site_navigation(self, client):
        body = client.get("/no/existe/").content.decode()
        assert 'class="app-tabbar"' in body


def test_a_server_error_answers_500_with_its_own_page(client, settings):
    settings.ROOT_URLCONF = __name__
    client.raise_request_exception = False
    response = client.get("/explota/")
    body = response.content.decode()
    assert response.status_code == 500
    assert "Algo se rompió de nuestro lado" in body
    assert 'href="/"' in body


def test_the_500_page_needs_nothing_behind_it():
    body = loader.get_template("500.html").render({})
    assert "<script" not in body
    assert "/static/" not in body
    assert "http" not in body.split("<body>", 1)[1]
    assert "prefers-color-scheme: dark" in body
    assert "#7C3AED" not in body
