from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Application, Review

User = get_user_model()


def make_user(username='sailor2026', email='sailor@example.com'):
    return User.objects.create_user(
        username=username,
        email=email,
        full_name='Иванов Иван Иванович',
        birth_date=date(1995, 5, 20),
        phone='+7 900 123-45-67',
        password='StrongPass123',
    )


class RegistrationTests(TestCase):
    def test_valid_registration_logs_in(self):
        response = self.client.post(reverse('register'), {
            'username': 'sailor2026',
            'email': 'sailor@example.com',
            'full_name': 'Иванов Иван Иванович',
            'birth_date': '1995-05-20',
            'phone': '+7 900 123-45-67',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='sailor2026').exists())
        self.assertEqual(int(self.client.session['_auth_user_id']), User.objects.get(username='sailor2026').pk)

    def test_login_must_be_latin_and_digits(self):
        response = self.client.post(reverse('register'), {
            'username': 'моряк!',
            'email': 'sailor@example.com',
            'full_name': 'Иванов Иван Иванович',
            'birth_date': '1995-05-20',
            'phone': '+7 900 123-45-67',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('латинские буквы', response.content.decode('utf-8'))

    def test_short_password_is_rejected(self):
        response = self.client.post(reverse('register'), {
            'username': 'sailor2026',
            'email': 'sailor@example.com',
            'full_name': 'Иванов Иван Иванович',
            'birth_date': '1995-05-20',
            'phone': '+7 900 123-45-67',
            'password1': 'Short1',
            'password2': 'Short1',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='sailor2026').exists())


class LoginTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_valid_login_redirects_to_dashboard(self):
        response = self.client.post(reverse('login'), {'username': 'sailor2026', 'password': 'StrongPass123'})
        self.assertRedirects(response, reverse('dashboard'))

    def test_invalid_login_shows_message(self):
        response = self.client.post(reverse('login'), {'username': 'sailor2026', 'password': 'WrongPass123'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('Неверный логин или пароль', response.content.decode('utf-8'))


class ApplicationTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.login(username='sailor2026', password='StrongPass123')

    def test_application_created(self):
        response = self.client.post(reverse('apply'), {
            'transport': 'yacht',
            'start_date': '15.12.2026',
            'payment': 'card',
        })
        self.assertRedirects(response, reverse('dashboard'))
        application = Application.objects.get(user=self.user)
        self.assertEqual(application.status, 'new')
        self.assertEqual(application.start_date, date(2026, 12, 15))

    def test_application_requires_russian_date_format(self):
        response = self.client.post(reverse('apply'), {
            'transport': 'boat',
            'start_date': '2026-12-15',
            'payment': 'cash',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Application.objects.exists())


class ReviewTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.login(username='sailor2026', password='StrongPass123')

    def test_review_allowed_only_after_completion(self):
        application = Application.objects.create(
            user=self.user,
            transport='boat',
            start_date=date(2026, 12, 15),
            payment='cash',
            status='new',
        )
        response = self.client.post(reverse('dashboard'), {
            'application_id': application.pk,
            'rating': '5',
            'text': 'Отличный курс',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertFalse(Review.objects.exists())

        application.status = 'completed'
        application.save()
        response = self.client.post(reverse('dashboard'), {
            'application_id': application.pk,
            'rating': '5',
            'text': 'Отличный курс',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(Review.objects.filter(application=application).exists())


class AdminTests(TestCase):
    def setUp(self):
        self.admin = User.objects.get(username='Admin26')
        self.user = make_user()
        for index in range(8):
            Application.objects.create(
                user=self.user,
                transport='boat' if index % 2 else 'yacht',
                start_date=date(2026, 12, 1),
                payment='card',
                status='new' if index % 2 else 'completed',
            )

    def test_admin_login_credentials(self):
        self.assertTrue(self.client.login(username='Admin26', password='Demo20'))
        response = self.client.get(reverse('admin_panel'))
        self.assertEqual(response.status_code, 200)

    def test_regular_user_cannot_open_admin_panel(self):
        self.client.login(username='sailor2026', password='StrongPass123')
        response = self.client.get(reverse('admin_panel'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_status_change(self):
        self.client.login(username='Admin26', password='Demo20')
        application = Application.objects.first()
        response = self.client.post(reverse('admin_panel'), {
            'application_id': application.pk,
            'status': 'training',
        })
        self.assertRedirects(response, reverse('admin_panel'))
        application.refresh_from_db()
        self.assertEqual(application.status, 'training')

    def test_filters_and_pagination(self):
        self.client.login(username='Admin26', password='Demo20')
        response = self.client.get(reverse('admin_panel'), {'status': 'new'})
        self.assertEqual(len(response.context['page_obj'].object_list), 4)
        response = self.client.get(reverse('admin_panel'))
        self.assertEqual(len(response.context['page_obj'].object_list), 6)
        response = self.client.get(reverse('admin_panel'), {'page': 2})
        self.assertEqual(len(response.context['page_obj'].object_list), 2)
