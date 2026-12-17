from django.conf import settings
from django.db import migrations, models

units = [(0, "Администрация"), (1, "Деканат"), (2, "Хозяйственная служба"), (3, "ИТ-служба"),
         (4, "Дирекция общежитий"), (5, "Комбинат питания"), (6, "Студсовет"), (7, "Кафедра")]
states = [(0, "На модерации"), (1, "На рассмотрении"), (2, "В работе"),
          (3, "Реализовано"), (4, "Отклонено")]
roles = [(0, "Студент"), (1, "Модератор"), (2, "Эксперт")]


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Profile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("user", models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)),
                ("role", models.PositiveSmallIntegerField("Роль", choices=roles, default=0)),
                ("unit", models.PositiveSmallIntegerField("Подразделение", choices=units, null=True, blank=True)),
            ],
            options={"verbose_name": "Профиль", "verbose_name_plural": "Профили участников"},
        ),
        migrations.CreateModel(
            name="Appeal",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("author", models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
                ("title", models.CharField(max_length=100)),
                ("body", models.CharField(max_length=1500)),
                ("category", models.PositiveSmallIntegerField()),
                ("idea", models.BooleanField(default=False)),
                ("state", models.PositiveSmallIntegerField(choices=states, default=0)),
                ("unit", models.PositiveSmallIntegerField(choices=units, null=True)),
                ("created", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("appeal", models.ForeignKey("appeals.appeal", related_name="events", on_delete=models.CASCADE)),
                ("actor", models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
                ("state", models.PositiveSmallIntegerField(choices=states)),
                ("text", models.TextField()),
                ("created", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Comment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("appeal", models.ForeignKey("appeals.appeal", related_name="comments", on_delete=models.CASCADE)),
                ("author", models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)),
                ("text", models.CharField(max_length=500)),
                ("created", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.CreateModel(
            name="Feedback",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("appeal", models.ForeignKey("appeals.appeal", related_name="feedback", on_delete=models.CASCADE)),
                ("user", models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)),
                ("supported", models.BooleanField(default=False)),
                ("emoji", models.PositiveSmallIntegerField(null=True)),
            ],
            options={"constraints": [models.UniqueConstraint(fields=["appeal", "user"], name="one_feedback_per_student")]},
        ),
        migrations.CreateModel(
            name="Notice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("recipient", models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)),
                ("appeal", models.ForeignKey("appeals.appeal", on_delete=models.CASCADE)),
                ("text", models.CharField(max_length=250)),
                ("read", models.BooleanField(default=False)),
                ("created", models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
