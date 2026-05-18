from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import ContactRequest, Interaction, ProfilePhoto, ProfileView

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "password",
            "full_name",
            "gender",
            "age",
            "city",
            "hobbies",
            "relationship_status",
            "privacy_status",
        )
        read_only_fields = ("id",)

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.username = validated_data["email"]
        user.set_password(password)
        user.save()
        return user


class ProfilePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfilePhoto
        fields = (
            "id",
            "user",
            "image",
            "is_main",
            "created_at",
        )
        read_only_fields = (
            "id",
            "user",
            "created_at",
        )

    def validate(self, attrs):
        request = self.context["request"]
        user = request.user
        is_main = attrs.get("is_main", False)

        if (
            is_main
            and not self.instance
            and ProfilePhoto.objects.filter(user=user, is_main=True).exists()
        ):
            raise serializers.ValidationError(
                "У пользователя уже есть главная фотография."
            )

        return attrs


class UserShortSerializer(serializers.ModelSerializer):
    main_photo = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "gender",
            "age",
            "city",
            "hobbies",
            "relationship_status",
            "privacy_status",
            "likes_count",
            "main_photo",
        )

    def get_main_photo(self, user):
        main_photo = next(
            (photo for photo in user.photos.all() if photo.is_main),
            None,
        )

        if not main_photo:
            return None

        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(main_photo.image.url)

        return main_photo.image.url


class UserDetailSerializer(serializers.ModelSerializer):
    photos = ProfilePhotoSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "gender",
            "age",
            "city",
            "hobbies",
            "relationship_status",
            "privacy_status",
            "likes_count",
            "photos",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "email",
            "likes_count",
            "created_at",
            "updated_at",
        )


class InteractionSerializer(serializers.ModelSerializer):
    from_user = UserShortSerializer(read_only=True)
    to_user_data = UserShortSerializer(source="to_user", read_only=True)

    class Meta:
        model = Interaction
        fields = (
            "id",
            "from_user",
            "to_user",
            "to_user_data",
            "interaction_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "from_user",
            "to_user_data",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        request = self.context["request"]
        to_user = attrs.get("to_user")

        if request.user == to_user:
            raise serializers.ValidationError(
                "Нельзя поставить лайк или дизлайк самому себе."
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        request = self.context["request"]

        interaction, _ = Interaction.objects.update_or_create(
            from_user=request.user,
            to_user=validated_data["to_user"],
            defaults={
                "interaction_type": validated_data["interaction_type"],
            },
        )

        return interaction


class ProfileViewSerializer(serializers.ModelSerializer):
    viewer = UserShortSerializer(read_only=True)
    viewed_user_data = UserShortSerializer(
        source="viewed_user",
        read_only=True,
    )

    class Meta:
        model = ProfileView
        fields = (
            "id",
            "viewer",
            "viewed_user",
            "viewed_user_data",
            "viewed_at",
        )
        read_only_fields = (
            "id",
            "viewer",
            "viewed_user_data",
            "viewed_at",
        )

    def validate(self, attrs):
        request = self.context["request"]
        viewed_user = attrs.get("viewed_user")

        if request.user == viewed_user:
            raise serializers.ValidationError(
                "Нельзя добавить свой профиль в историю просмотров."
            )

        return attrs


class ContactRequestSerializer(serializers.ModelSerializer):
    from_user = UserShortSerializer(read_only=True)
    to_user_data = UserShortSerializer(source="to_user", read_only=True)

    class Meta:
        model = ContactRequest
        fields = (
            "id",
            "from_user",
            "to_user",
            "to_user_data",
            "message",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "from_user",
            "to_user_data",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        request = self.context["request"]
        to_user = attrs.get("to_user")

        if request.user == to_user:
            raise serializers.ValidationError(
                "Нельзя отправить приглашение самому себе."
            )

        mutual_like_exists = (
            Interaction.objects.filter(
                from_user=request.user,
                to_user=to_user,
                interaction_type=Interaction.InteractionType.LIKE,
            ).exists()
            and Interaction.objects.filter(
                from_user=to_user,
                to_user=request.user,
                interaction_type=Interaction.InteractionType.LIKE,
            ).exists()
        )

        if not mutual_like_exists:
            raise serializers.ValidationError(
                "Приглашение доступно только при взаимном лайке."
            )

        return attrs
