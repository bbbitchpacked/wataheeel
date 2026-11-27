from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator, RegexValidator
from django.db import models


class CustomUser(AbstractUser):
    username = models.CharField(
        'Логин',
        max_length=30,
        unique=True,
        validators=[
            MinLengthValidator(6),
            RegexValidator(r'^[A-Za-z0-9]+$', 'Логин может содержать только латинские буквы и цифры.'),
        ],
        help_text='От 6 символов: латинские буквы и цифры.',
    )
    email = models.EmailField('E-mail', unique=True)
    full_name = models.CharField('ФИО', max_length=150)
    birth_date = models.DateField('Дата рождения')
    phone = models.CharField(
        'Контактный телефон',
        max_length=20,
        validators=[
            RegexValidator(r'^\+?[0-9\s()\-]{10,20}$', 'Введите корректный номер телефона.'),
        ],
    )

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'full_name', 'birth_date', 'phone']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f'{self.username} ({self.full_name})'


class Application(models.Model):
    TRANSPORT_CHOICES = [
        ('boat', 'Катер'),
        ('cruiser', 'Круизный лайнер'),
        ('yacht', 'Яхта'),
    ]
    PAYMENT_CHOICES = [
        ('card', 'Банковская карта'),
        ('cash', 'Наличные'),
        ('transfer', 'Банковский перевод'),
    ]
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('training', 'Идет обучение'),
        ('completed', 'Обучение завершено'),
    ]

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name='Пользователь',
    )
    transport = models.CharField('Вид транспорта', max_length=20, choices=TRANSPORT_CHOICES)
    start_date = models.DateField('Дата начала обучения')
    payment = models.CharField('Способ оплаты', max_length=20, choices=PAYMENT_CHOICES)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField('Создана', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлена', auto_now=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f'Заявка №{self.pk} — {self.user.username}'

    def get_transport_display_value(self):
        return dict(self.TRANSPORT_CHOICES).get(self.transport, self.transport)

    def get_payment_display_value(self):
        return dict(self.PAYMENT_CHOICES).get(self.payment, self.payment)

    def get_status_display_value(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)


class Review(models.Model):
    application = models.OneToOneField(
        Application,
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name='Заявка',
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Пользователь',
    )
    rating = models.PositiveSmallIntegerField(
        'Оценка',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    text = models.TextField('Текст отзыва')
    created_at = models.DateTimeField('Добавлен', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Отзыв на заявку №{self.application_id}'

    def clean(self):
        if self.application_id and self.application.status != 'completed':
            raise ValidationError({'application': 'Отзыв можно оставить только после завершения обучения.'})
        if self.user_id and self.application_id and self.user_id != self.application.user_id:
            raise ValidationError({'user': 'Отзыв может оставить только владелец заявки.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
