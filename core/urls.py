from django.contrib.auth import views as auth
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register, name="register"),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("calendar/", views.calendar, name="calendar"),
    path("analytics/", views.analytics, name="analytics"),
    path("sessions/<int:pk>/complete/", views.complete, name="complete"),
]
for kind, page in views.PAGES.items():
    urlpatterns += [
        path(f"{page}/", views.manage, {"kind": kind}, name=page),
        path(f"{page}/<int:pk>/", views.manage, {"kind": kind}, name=f"edit_{kind}"),
        path(f"{page}/<int:pk>/delete/", views.delete, {"kind": kind}, name=f"delete_{kind}"),
    ]
