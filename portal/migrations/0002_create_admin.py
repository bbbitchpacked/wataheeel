from datetime import date

from django.contrib.auth.hashers import make_password
from django.db import migrations


def create_admin(apps, schema_editor):
    User = apps.get_model('portal', 'CustomUser')
    if User.objects.filter(username='Admin26').exists():
        return
    admin = User(
        username='Admin26',
        email='admin@vodit.rf',
        full_name='Администратор портала',
        birth_date=date(2000, 1, 1),
        phone='+7 900 000-00-00',
        is_staff=True,
        is_superuser=True,
        is_active=True,
        password=make_password('Demo20'),
    )
    admin.save()


def remove_admin(apps, schema_editor):
    User = apps.get_model('portal', 'CustomUser')
    User.objects.filter(username='Admin26').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('portal', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_admin, remove_admin),
    ]
