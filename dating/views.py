from django.contrib.auth import get_user_model
from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import ContactRequest, Interaction, ProfilePhoto, ProfileView
from .permissions import IsOwnerOrReadOnly
from .serializers import (
    ContactRequestSerializer,
    InteractionSerializer,
    ProfilePhotoSerializer,
    ProfileViewSerializer,
    RegisterSerializer,
    UserDetailSerializer,
    UserShortSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserDetailSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user


class ProfileViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserShortSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)
    filter_backends = (
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    )
    filterset_fields = (
        "gender",
        "city",
        "relationship_status",
    )
    search_fields = (
        "full_name",
        "city",
        "hobbies",
    )
    ordering_fields = (
        "age",
        "likes_count",
        "created_at",
    )
    ordering = ("-created_at",)

    def get_queryset(self):
        queryset = (
            User.objects.filter(
                is_active=True,
                is_staff=False,
                is_superuser=False,
            )
            .exclude(privacy_status=User.PrivacyStatus.HIDDEN)
            .prefetch_related(
                Prefetch(
                    "photos",
                    queryset=ProfilePhoto.objects.order_by(
                        "-is_main",
                        "-created_at",
                    ),
                )
            )
            .order_by("-created_at")
        )

        user = self.request.user

        if user.is_authenticated:
            queryset = queryset.exclude(id=user.id)

        min_age = self.request.query_params.get("min_age")
        max_age = self.request.query_params.get("max_age")

        if min_age:
            queryset = queryset.filter(age__gte=min_age)

        if max_age:
            queryset = queryset.filter(age__lte=max_age)

        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return UserDetailSerializer

        return UserShortSerializer

    @action(
        detail=False,
        methods=["get"],
        permission_classes=(permissions.IsAuthenticated,),
        url_path="random",
    )
    def random_profile(self, request):
        profile = self.get_queryset().order_by("?").first()

        if not profile:
            return Response(
                {"detail": "Подходящий профиль не найден."},
                status=404,
            )

        ProfileView.objects.get_or_create(
            viewer=request.user,
            viewed_user=profile,
        )

        serializer = self.get_serializer(profile)
        return Response(serializer.data)


class ProfilePhotoViewSet(viewsets.ModelViewSet):
    serializer_class = ProfilePhotoSerializer
    permission_classes = (
        permissions.IsAuthenticated,
        IsOwnerOrReadOnly,
    )

    def get_queryset(self):
        return ProfilePhoto.objects.select_related("user").order_by(
            "-is_main",
            "-created_at",
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class InteractionViewSet(viewsets.ModelViewSet):
    serializer_class = InteractionSerializer
    permission_classes = (
        permissions.IsAuthenticated,
        IsOwnerOrReadOnly,
    )

    def get_queryset(self):
        return (
            Interaction.objects.select_related("from_user", "to_user")
            .prefetch_related("to_user__photos", "from_user__photos")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        serializer.save(from_user=self.request.user)


class ProfileViewHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = ProfileViewSerializer
    permission_classes = (
        permissions.IsAuthenticated,
        IsOwnerOrReadOnly,
    )

    def get_queryset(self):
        return (
            ProfileView.objects.select_related("viewer", "viewed_user")
            .prefetch_related("viewed_user__photos", "viewer__photos")
            .filter(viewer=self.request.user)
            .order_by("-viewed_at")
        )

    def perform_create(self, serializer):
        serializer.save(viewer=self.request.user)


class ContactRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ContactRequestSerializer
    permission_classes = (
        permissions.IsAuthenticated,
        IsOwnerOrReadOnly,
    )

    def get_queryset(self):
        return (
            ContactRequest.objects.select_related("from_user", "to_user")
            .prefetch_related("from_user__photos", "to_user__photos")
            .filter(from_user=self.request.user)
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        serializer.save(from_user=self.request.user)


class LikedProfilesView(generics.ListAPIView):
    serializer_class = UserShortSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        liked_user_ids = Interaction.objects.filter(
            from_user=self.request.user,
            interaction_type=Interaction.InteractionType.LIKE,
        ).values_list("to_user_id", flat=True)

        return (
            User.objects.filter(
                id__in=liked_user_ids,
                is_staff=False,
                is_superuser=False,
            )
            .prefetch_related("photos")
            .order_by("full_name")
        )


class DislikedProfilesView(generics.ListAPIView):
    serializer_class = UserShortSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        disliked_user_ids = Interaction.objects.filter(
            from_user=self.request.user,
            interaction_type=Interaction.InteractionType.DISLIKE,
        ).values_list("to_user_id", flat=True)

        return (
            User.objects.filter(
                id__in=disliked_user_ids,
                is_staff=False,
                is_superuser=False,
            )
            .prefetch_related("photos")
            .order_by("full_name")
        )


class LikesHistoryView(generics.ListAPIView):
    serializer_class = InteractionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return (
            Interaction.objects.select_related("from_user", "to_user")
            .prefetch_related("from_user__photos", "to_user__photos")
            .filter(
                to_user=self.request.user,
                interaction_type=Interaction.InteractionType.LIKE,
            )
            .order_by("-created_at")
        )
