"""Las puertas de la sala: confirmar el cierre, sala cerrada, llena y expulsión.

Cada pantalla tiene que decir la verdad sobre el estado de la sala y ofrecer una
salida que sirva a quien la ve: una cuenta vuelve a Mis salas, un invitado al inicio.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from rooms.models import Participant, PokerRoom
from rooms.services import MAX_PARTICIPANTS, remove_participant

User = get_user_model()
PASSWORD = "pwd-12345"


@pytest.fixture
def room(db):
    owner = User.objects.create_user(username="owner", password=PASSWORD)
    room = PokerRoom.objects.create(owner=owner, name="Refinamiento <b>")
    Participant.objects.create(room=room, user=owner, display_name="owner", connection_count=1)
    return room


def url(room):
    return f"/p/{room.public_id}/"


def html(response):
    return response.content.decode()


@pytest.mark.django_db
class TestCloseConfirm:
    def test_it_counts_who_will_be_sent_out_and_lists_the_consequences(self, client, room):
        Participant.objects.create(room=room, display_name="Ana", connection_count=1)
        Participant.objects.create(room=room, display_name="Bruno", connection_count=2)
        Participant.objects.create(room=room, display_name="Ausente", connection_count=0)
        client.login(username="owner", password=PASSWORD)

        page = html(client.get(reverse("close_room", args=[room.public_id])))

        assert "2 personas conectadas" in page
        assert "Refinamiento &lt;b&gt;" in page, "el nombre de la sala no se escapó"
        assert 'class="decision-list"' in page
        assert "Mis salas" in page
        assert page.index("Cancelar") < page.index("Sí, cerrar sala")

    def test_an_empty_table_says_so_instead_of_zero_people(self, client, room):
        client.login(username="owner", password=PASSWORD)
        page = html(client.get(reverse("close_room", args=[room.public_id])))
        assert "No hay nadie más conectado" in page

    def test_an_already_closed_room_is_not_offered_for_closing_again(self, client, room):
        room.close_room()
        client.login(username="owner", password=PASSWORD)
        response = client.get(reverse("close_room", args=[room.public_id]))
        assert response.status_code == 302
        assert response["Location"] == reverse("dashboard")

    def test_nobody_else_reaches_the_confirmation(self, client, room):
        User.objects.create_user(username="other", password=PASSWORD)
        client.login(username="other", password=PASSWORD)
        assert client.get(reverse("close_room", args=[room.public_id])).status_code == 403


@pytest.mark.django_db
class TestClosedDoor:
    def test_a_guest_is_sent_home_with_the_closing_date(self, client, room):
        room.close_room()
        page = html(client.get(url(room)))
        assert "Esta mesa ya cerró" in page
        assert f'datetime="{room.closed_at.isoformat()}"' in page
        assert f'href="{reverse("home")}"' in page

    def test_an_account_goes_back_to_its_rooms(self, client, room):
        User.objects.create_user(username="member", password=PASSWORD)
        room.close_room()
        client.login(username="member", password=PASSWORD)
        page = html(client.get(url(room)))
        assert f'href="{reverse("dashboard")}"' in page


@pytest.mark.django_db
class TestFullDoor:
    def test_it_states_the_cap_and_offers_to_try_again(self, client, room):
        Participant.objects.bulk_create(
            [
                Participant(room=room, display_name=f"P{i}", guest_token=f"t-{i}")
                for i in range(MAX_PARTICIPANTS - 1)
            ]
        )
        response = client.post(url(room), {"display_name": "Tarde"})
        page = html(response)
        assert "rooms/room_full.html" in [t.name for t in response.templates]
        assert f"{MAX_PARTICIPANTS} de {MAX_PARTICIPANTS} asientos ocupados" in page
        assert f'href="{url(room)}"' in page, "no hay forma de volver a intentarlo"
        assert "sois" not in page


@pytest.mark.django_db
class TestRemovedDoor:
    def test_the_room_stays_open_and_an_account_goes_back_to_its_rooms(self, client, room):
        member = User.objects.create_user(username="member", password=PASSWORD)
        seat = Participant.objects.create(room=room, user=member, display_name="member")
        remove_participant(room.id, seat.id, room.owner)
        client.login(username="member", password=PASSWORD)

        page = html(client.get(url(room)))

        assert "sigue abierta" in page
        assert f'href="{reverse("dashboard")}"' in page
        assert f'href="{url(room)}"' not in page, "invita a reintentar una entrada vetada"
