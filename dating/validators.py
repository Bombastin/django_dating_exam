from django.core.exceptions import ValidationError


def validate_age(value):
    if value < 18:
        raise ValidationError("Пользователь должен быть старше 18 лет.")

    if value > 100:
        raise ValidationError("Возраст не может быть больше 100 лет.")


def validate_not_empty(value):
    if not value or not value.strip():
        raise ValidationError("Поле не может быть пустым.")


def validate_not_self_interaction(from_user, to_user):
    if from_user == to_user:
        raise ValidationError("Нельзя взаимодействовать со своим профилем.")
