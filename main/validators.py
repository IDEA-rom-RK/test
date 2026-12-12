
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class SpecialCharacterValidator:

    def validate(self, password, user=None):
        errors = []

        if not any(char.islower() for char in password):
            errors.append("строчную букву")

        if not any(char.isupper() for char in password):
            errors.append("заглавную букву")

        if not any(char.isdigit() for char in password):
            errors.append("цифру")

        if not any(
            not char.isalnum() and not char.isspace()
            for char in password
        ):
            errors.append("специальный символ")

        if errors:
            raise ValidationError(
                "Пароль должен содержать: "
                + ", ".join(errors)
                + ".",
                code="password_complexity"
            )

    def get_help_text(self):
        return (
            "Пароль должен содержать строчные и заглавные буквы, "
            "цифру и специальный символ."
        )
