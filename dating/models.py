from pathlib import Path

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .managers import UserManager
from .validators import validate_age, validate_not_empty


class User(AbstractUser):
    objects = UserManager()

    class Gender(models.TextChoices):
        MALE = "male", "Мужской"
        FEMALE = "female", "Женский"
        OTHER = "other", "Другой"

    class RelationshipStatus(models.TextChoices):
        SEARCHING = "searching", "В поиске"
        BUSY = "busy", "Занят"
        OPEN = "open", "Открыт к общению"
        NOT_SEARCHING = "not_searching", "Не ищу"

    class PrivacyStatus(models.TextChoices):
        OPEN = "open", "Открытый профиль"
        LIMITED = "limited", "Ограниченный профиль"
        HIDDEN = "hidden", "Скрытый профиль"

    email = models.EmailField(
        unique=True,
        verbose_name="Email",
    )
    username = models.CharField(
        max_length=150,
        unique=True,
        null=True,
        blank=True,
        verbose_name="Имя пользователя",
    )
    full_name = models.CharField(
        max_length=200,
        validators=[validate_not_empty],
        verbose_name="ФИО",
    )
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        verbose_name="Пол",
    )
    age = models.PositiveSmallIntegerField(
        validators=[validate_age],
        verbose_name="Возраст",
    )
    city = models.CharField(
        max_length=100,
        validators=[validate_not_empty],
        verbose_name="Город",
    )
    hobbies = models.TextField(
        blank=True,
        default="",
        verbose_name="Увлечения",
    )
    relationship_status = models.CharField(
        max_length=30,
        choices=RelationshipStatus.choices,
        default=RelationshipStatus.SEARCHING,
        verbose_name="Статус",
    )
    privacy_status = models.CharField(
        max_length=30,
        choices=PrivacyStatus.choices,
        default=PrivacyStatus.OPEN,
        verbose_name="Настройки приватности",
    )
    likes_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Количество лайков",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата регистрации",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = (
        "full_name",
        "gender",
        "age",
        "city",
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["gender", "age"]),
            models.Index(fields=["city"]),
            models.Index(fields=["relationship_status"]),
            models.Index(fields=["privacy_status"]),
        ]

    def __str__(self):
        return self.email


class ProfilePhoto(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="photos",
        verbose_name="Пользователь",
    )
    image = models.ImageField(
        upload_to="profiles/photos/",
        verbose_name="Фотография",
    )
    is_main = models.BooleanField(
        default=False,
        verbose_name="Главная фотография",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата загрузки",
    )

    class Meta:
        verbose_name = "Фотография профиля"
        verbose_name_plural = "Фотографии профиля"
        ordering = ["-is_main", "-created_at"]
        indexes = [
            models.Index(fields=["user", "-is_main"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(is_main=True),
                name="unique_main_photo_per_user",
            )
        ]

    def __str__(self):
        return f"Фото профиля {self.user.email}"


class Interaction(models.Model):
    class InteractionType(models.TextChoices):
        LIKE = "like", "Лайк"
        DISLIKE = "dislike", "Дизлайк"

    from_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="given_interactions",
        verbose_name="Кто поставил",
    )
    to_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_interactions",
        verbose_name="Кому поставили",
    )
    interaction_type = models.CharField(
        max_length=20,
        choices=InteractionType.choices,
        verbose_name="Тип взаимодействия",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата взаимодействия",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    class Meta:
        verbose_name = "Взаимодействие"
        verbose_name_plural = "Взаимодействия"
        unique_together = ("from_user", "to_user")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["from_user", "interaction_type"]),
            models.Index(fields=["to_user", "interaction_type"]),
            models.Index(fields=["created_at"]),
        ]

    def clean(self):
        if self.from_user == self.to_user:
            raise ValidationError("Нельзя поставить лайк или дизлайк самому себе.")

    def __str__(self):
        return (
            f"{self.from_user.email} → "
            f"{self.to_user.email}: {self.interaction_type}"
        )


class ProfileView(models.Model):
    viewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="profile_views",
        verbose_name="Кто посмотрел",
    )
    viewed_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="viewed_by_users",
        verbose_name="Просмотренный пользователь",
    )
    viewed_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата просмотра",
    )

    class Meta:
        verbose_name = "Просмотр профиля"
        verbose_name_plural = "История просмотров профилей"
        ordering = ["-viewed_at"]
        indexes = [
            models.Index(fields=["viewer", "-viewed_at"]),
            models.Index(fields=["viewed_user", "-viewed_at"]),
        ]

    def clean(self):
        if self.viewer == self.viewed_user:
            raise ValidationError("Нельзя добавить свой профиль в историю просмотров.")

    def __str__(self):
        return f"{self.viewer.email} посмотрел {self.viewed_user.email}"


class ContactRequest(models.Model):
    class RequestStatus(models.TextChoices):
        PENDING = "pending", "Ожидает ответа"
        ACCEPTED = "accepted", "Принято"
        DECLINED = "declined", "Отклонено"

    from_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_contact_requests",
        verbose_name="Кто отправил",
    )
    to_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_contact_requests",
        verbose_name="Кому отправили",
    )
    message = models.TextField(
        blank=True,
        verbose_name="Сообщение",
    )
    status = models.CharField(
        max_length=20,
        choices=RequestStatus.choices,
        default=RequestStatus.PENDING,
        verbose_name="Статус приглашения",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    class Meta:
        verbose_name = "Приглашение"
        verbose_name_plural = "Приглашения / обмен контактами"
        unique_together = ("from_user", "to_user")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["from_user", "status"]),
            models.Index(fields=["to_user", "status"]),
            models.Index(fields=["created_at"]),
        ]

    def clean(self):
        if self.from_user == self.to_user:
            raise ValidationError("Нельзя отправить приглашение самому себе.")

    def __str__(self):
        return f"{self.from_user.email} → {self.to_user.email}"


def update_user_likes_count(user):
    likes_count = user.received_interactions.filter(
        interaction_type=Interaction.InteractionType.LIKE
    ).count()

    user.likes_count = likes_count
    user.save(update_fields=["likes_count", "updated_at"])


@receiver(pre_save, sender=Interaction)
def remember_old_interaction_type(sender, instance, **kwargs):
    if not instance.pk:
        instance._old_interaction_type = None
        return

    try:
        old_instance = Interaction.objects.get(pk=instance.pk)
    except Interaction.DoesNotExist:
        instance._old_interaction_type = None
        return

    instance._old_interaction_type = old_instance.interaction_type


@receiver(post_save, sender=Interaction)
def update_likes_count_after_interaction_save(sender, instance, **kwargs):
    old_interaction_type = getattr(instance, "_old_interaction_type", None)

    if (
        old_interaction_type == Interaction.InteractionType.LIKE
        or instance.interaction_type == Interaction.InteractionType.LIKE
    ):
        update_user_likes_count(instance.to_user)


@receiver(post_delete, sender=Interaction)
def update_likes_count_after_interaction_delete(sender, instance, **kwargs):
    update_user_likes_count(instance.to_user)


@receiver(post_delete, sender=ProfilePhoto)
def delete_profile_photo_file(sender, instance, **kwargs):
    if instance.image:
        image_path = Path(instance.image.path)

        if image_path.exists():
            image_path.unlink()


@receiver(pre_save, sender=ProfilePhoto)
def delete_old_profile_photo_file(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_instance = ProfilePhoto.objects.get(pk=instance.pk)
    except ProfilePhoto.DoesNotExist:
        return

    old_image = old_instance.image
    new_image = instance.image

    if old_image and old_image != new_image:
        image_path = Path(old_image.path)

        if image_path.exists():
            image_path.unlink()
