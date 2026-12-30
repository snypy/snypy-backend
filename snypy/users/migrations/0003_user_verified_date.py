from django.db import migrations, models
from django.db.models import F, Q


def set_verified_date(apps, schema_editor):
    User = apps.get_model("users", "User")
    User.objects.filter(Q(is_active=True) | Q(last_login__isnull=False)).update(verified_date=F("date_joined"))


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_alter_user_first_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="verified_date",
            field=models.DateTimeField(blank=True, editable=False, null=True, verbose_name="Registration verified"),
        ),
        migrations.RunPython(set_verified_date, migrations.RunPython.noop),
    ]
