
from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm
)
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import (
    validate_password
)


class RegisterForm(UserCreationForm):

    username = forms.CharField(
        label="Логин",
        min_length=4,
        max_length=150,
        required=True,
        help_text="Придумайте уникальный логин.",
        error_messages={
            "required": "Введите логин.",
            "min_length": "Логин должен содержать минимум 4 символа.",
            "max_length": "Логин слишком длинный.",
            "unique": "Этот логин уже занят."
        },
        widget=forms.TextInput(attrs={
            "placeholder": "Ваш логин",
            "autocomplete": "username"
        })
    )
    
    email = forms.EmailField(
        label="Электронная почта",
        required=False,
        max_length=254,
        error_messages={
            "invalid": "Введите корректный адрес электронной почты.",
        },
        widget=forms.EmailInput(attrs={
            "placeholder": "example@mail.com (необязательно)",
            "autocomplete": "email"
        })
    )
    

    password1 = forms.CharField(
        label="Пароль",
        required=True,
        help_text="Минимум 8 символов.",
        error_messages={
            "required": "Введите пароль."
        },
        widget=forms.PasswordInput(attrs={
            "placeholder": "Придумайте пароль",
            "autocomplete": "new-password"
        })
    )

    password2 = forms.CharField(
        label="Повторите пароль",
        required=True,
        help_text="Введите пароль ещё раз для проверки.",
        error_messages={
            "required": "Повторите пароль."
        },
        widget=forms.PasswordInput(attrs={
            "placeholder": "Повторите пароль",
            "autocomplete": "new-password"
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if not email:
            return ""

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Этот адрес электронной почты уже используется."
            )

        return email

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_password1(self):
        password = self.cleaned_data.get("password1")

        if password:
            validate_password(
                password,
                user=User(username=self.cleaned_data.get("username"))
            )

        return password


class LoginForm(AuthenticationForm):

    username = forms.CharField(
        label="Логин или электронная почта",
        required=True,
        error_messages={
            "required": "Введите логин или электронную почту."
        },
        widget=forms.TextInput(attrs={
            "placeholder": "Логин или электронную почту",
            "autocomplete": "username"
        })
    )

    password = forms.CharField(
        label="Пароль",
        required=True,
        error_messages={
            "required": "Введите пароль."
        },
        widget=forms.PasswordInput(attrs={
            "placeholder": "Ваш пароль",
            "autocomplete": "current-password"
        })
    )

    def clean_username(self):
        username = self.cleaned_data.get("username")

        if username and "@" in username:
            user = User.objects.filter(
                email__iexact=username
            ).first()

            if user:
                return user.username

        return username
