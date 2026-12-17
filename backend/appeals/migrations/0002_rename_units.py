from django.db import migrations, models


units = [
    (0, "Ректорат (ректор и проректоры)"),
    (1, "Руководители структурных подразделений"),
    (2, "Административно-хозяйственные подразделения и общежития"),
    (3, "Подразделение информационных технологий"),
    (5, "Комбинат питания"),
    (6, "Студсовет и старосты"),
    (8, "Преподаватель дисциплины"),
    (9, "Преподаватели"),
]


def rename_units(apps, schema_editor):
    database = schema_editor.connection.alias
    for model_name in ("Profile", "Appeal"):
        queryset = apps.get_model("appeals", model_name).objects.using(database)
        queryset.filter(unit=4).update(unit=2)
        queryset.filter(unit=7).update(unit=1)

    names = dict(units)
    old_names = {
        "Администрация": 0, "Деканат": 1, "Хозяйственная служба": 2,
        "ИТ-служба": 3, "Дирекция общежитий": 2, "Комбинат питания": 5,
        "Студсовет": 6, "Кафедра": 1,
    }
    events = apps.get_model("appeals", "Event").objects.using(database)
    for old, unit in old_names.items():
        old_prefix = f"Опубликовано. Ответственный — {old}."
        new_prefix = f"Опубликовано. Рассмотрение обращения · {names[unit]}."
        for event in events.filter(state=1, text__startswith=old_prefix).iterator():
            event.text = new_prefix + event.text[len(old_prefix):]
            event.save(update_fields=["text"], using=database)


class Migration(migrations.Migration):
    dependencies = [("appeals", "0001_initial")]
    operations = [
        migrations.RunPython(rename_units),
        migrations.AlterField(
            model_name="profile", name="unit",
            field=models.PositiveSmallIntegerField("Подразделение", choices=units, null=True, blank=True),
        ),
        migrations.AlterField(
            model_name="appeal", name="unit",
            field=models.PositiveSmallIntegerField(choices=units, null=True),
        ),
    ]
