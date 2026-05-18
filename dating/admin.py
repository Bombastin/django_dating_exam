from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import ContactRequest, Interaction, ProfilePhoto, ProfileView, User


class ProfilePhotoInline(admin.TabularInline):
    model = ProfilePhoto
    extra = 1


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User

    list_display = (
        "email",
        "full_name",
        "gender",
        "age",
        "city",
        "relationship_status",
        "privacy_status",
        "likes_count",
        "is_staff",
    )
    list_filter = (
        "gender",
        "relationship_status",
        "privacy_status",
        "is_staff",
        "is_active",
    )
    search_fields = (
        "email",
        "full_name",
        "city",
    )
    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Профиль",
            {
                "fields": (
                    "full_name",
                    "gender",
                    "age",
                    "city",
                    "hobbies",
                    "relationship_status",
                    "privacy_status",
                    "likes_count",
                )
            },
        ),
        (
            "Права доступа",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Важные даты",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    readonly_fields = (
        "likes_count",
        "created_at",
        "updated_at",
        "last_login",
        "date_joined",
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "full_name",
                    "gender",
                    "age",
                    "city",
                    "hobbies",
                    "relationship_status",
                    "privacy_status",
                    "password1",
                    "password2",
                    "is_staff",
                    "is_superuser",
                    "is_active",
                ),
            },
        ),
    )

    inlines = (ProfilePhotoInline,)


@admin.register(ProfilePhoto)
class ProfilePhotoAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "image",
        "is_main",
        "created_at",
    )
    list_filter = (
        "is_main",
        "created_at",
    )
    search_fields = (
        "user__email",
        "user__full_name",
    )


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = (
        "from_user",
        "to_user",
        "interaction_type",
        "created_at",
    )
    list_filter = (
        "interaction_type",
        "created_at",
    )
    search_fields = (
        "from_user__email",
        "to_user__email",
    )


@admin.register(ProfileView)
class ProfileViewAdmin(admin.ModelAdmin):
    list_display = (
        "viewer",
        "viewed_user",
        "viewed_at",
    )
    search_fields = (
        "viewer__email",
        "viewed_user__email",
    )


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = (
        "from_user",
        "to_user",
        "status",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "status",
        "created_at",
    )
    search_fields = (
        "from_user__email",
        "to_user__email",
        "message",
    )
