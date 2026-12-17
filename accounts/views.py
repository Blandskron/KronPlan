# Copyright (c) 2026 Blandskron. All rights reserved.
# Author: Bastian Landskron (Cybersecurity, DevOps & AI)

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import CustomUserCreationForm


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)
        # Log the user in after successful registration
        login(self.request, self.object)
        return response


@login_required
def dashboard(request):
    rooms = request.user.rooms.order_by("-created_at", "-pk")
    counts = dict(rooms.values_list("status").annotate(total=Count("pk")).order_by())
    filters = [
        ("", "Todas", sum(counts.values())),
        ("activas", "Activas", counts.get("active", 0)),
        ("cerradas", "Cerradas", counts.get("closed", 0)),
    ]
    state = request.GET.get("estado")
    status = {"activas": "active", "cerradas": "closed"}.get(state)
    return render(
        request,
        "accounts/dashboard.html",
        {
            "rooms": rooms.filter(status=status) if status else rooms,
            "filters": filters,
            "state": state if status else "",
            "has_rooms": bool(counts),
        },
    )
