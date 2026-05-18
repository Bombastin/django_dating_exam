from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ContactRequestViewSet,
    DislikedProfilesView,
    InteractionViewSet,
    LikedProfilesView,
    LikesHistoryView,
    MeView,
    ProfilePhotoViewSet,
    ProfileViewHistoryViewSet,
    ProfileViewSet,
    RegisterView,
)

router = DefaultRouter()
router.register("profiles", ProfileViewSet, basename="profile")
router.register("photos", ProfilePhotoViewSet, basename="photo")
router.register("interactions", InteractionViewSet, basename="interaction")
router.register("views-history", ProfileViewHistoryViewSet, basename="view-history")
router.register("contact-requests", ContactRequestViewSet, basename="contact-request")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("users/me/", MeView.as_view(), name="me"),
    path("liked-profiles/", LikedProfilesView.as_view(), name="liked-profiles"),
    path(
        "disliked-profiles/",
        DislikedProfilesView.as_view(),
        name="disliked-profiles",
    ),
    path("likes-history/", LikesHistoryView.as_view(), name="likes-history"),
    path("", include(router.urls)),
]
