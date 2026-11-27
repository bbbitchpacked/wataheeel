from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Application, CustomUser, Review


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label='E-mail')
    full_name = forms.CharField(label='ФИО', max_length=150)
    birth_date = forms.DateField(
        label='Дата рождения',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    phone = forms.CharField(label='Контактный номер телефона', max_length=20)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'full_name', 'birth_date', 'phone', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Подтверждение пароля'
        self.fields['password1'].help_text = 'Минимум 8 символов. Не используйте слишком простой пароль.'
        self.fields['password2'].help_text = 'Повторите пароль ещё раз.'
        for field in self.fields.values():
            field.widget.attrs['class'] = 'field-input'
        self.fields['username'].widget.attrs['placeholder'] = 'Например: sailor2026'
        self.fields['email'].widget.attrs['placeholder'] = 'name@example.com'
        self.fields['full_name'].widget.attrs['placeholder'] = 'Иванов Иван Иванович'
        self.fields['phone'].widget.attrs['placeholder'] = '+7 900 000-00-00'


class LoginForm(AuthenticationForm):
    error_messages = {
        'invalid_login': 'Неверный логин или пароль. Проверьте данные и попробуйте снова.',
        'inactive': 'Эта учётная запись не активна.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['password'].label = 'Пароль'
        for field in self.fields.values():
            field.widget.attrs['class'] = 'field-input'
        self.fields['username'].widget.attrs['placeholder'] = 'Ваш логин'
        self.fields['password'].widget.attrs['placeholder'] = 'Ваш пароль'


class ApplicationForm(forms.ModelForm):
    start_date = forms.DateField(
        label='Дата начала обучения',
        input_formats=['%d.%m.%Y'],
        widget=forms.DateInput(
            format='%d.%m.%Y',
            attrs={'placeholder': 'ДД.ММ.ГГГГ', 'autocomplete': 'off'},
        ),
    )

    class Meta:
        model = Application
        fields = ['transport', 'start_date', 'payment']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['transport'].label = 'Вид транспорта'
        self.fields['payment'].label = 'Способ оплаты'
        self.fields['transport'].choices = [('', 'Выберите транспорт')] + list(Application.TRANSPORT_CHOICES)
        self.fields['payment'].choices = [('', 'Выберите способ оплаты')] + list(Application.PAYMENT_CHOICES)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'field-input'


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(attrs={'class': 'field-input'}),
            'text': forms.Textarea(attrs={'class': 'field-input', 'rows': 4, 'placeholder': 'Расскажите о своём опыте обучения'}),
        }
        labels = {
            'rating': 'Оценка',
            'text': 'Отзыв',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['rating'].choices = [(i, f'{i} из 5') for i in range(1, 6)]


class StatusForm(forms.Form):
    status = forms.ChoiceField(label='Статус', choices=Application.STATUS_CHOICES, widget=forms.Select(attrs={'class': 'field-input'}))
