from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Role(models.IntegerChoices):
    STUDENT = 0, "Студент"
    MODERATOR = 1, "Модератор"
    EXPERT = 2, "Эксперт"


class State(models.IntegerChoices):
    NEW = 0, "На модерации"
    REVIEW = 1, "На рассмотрении"
    WORK = 2, "В работе"
    DONE = 3, "Реализовано"
    REJECTED = 4, "Отклонено"


PUBLIC = (State.REVIEW, State.WORK, State.DONE)
UNITS = {
    0: "Ректорат (ректор и проректоры)",
    1: "Руководители структурных подразделений",
    2: "Административно-хозяйственные подразделения и общежития",
    3: "Подразделение информационных технологий",
    5: "Комбинат питания",
    6: "Студсовет и старосты",
    8: "Преподаватель дисциплины",
    9: "Преподаватели",
}
UNIT_CHOICES = list(UNITS.items())


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.PositiveSmallIntegerField("Роль", choices=Role.choices, default=Role.STUDENT)
    unit = models.PositiveSmallIntegerField("Подразделение", choices=UNIT_CHOICES, null=True, blank=True)

    def clean(self):
        if self.role == Role.EXPERT and self.unit is None:
            raise ValidationError({"unit": "Назначьте эксперту подразделение."})
        if self.role != Role.EXPERT:
            self.unit = None

    def __str__(self):
        return self.user.username

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили участников"


class Appeal(models.Model):
    author = models.ForeignKey(User, on_delete=models.PROTECT)
    title = models.CharField(max_length=100)
    body = models.CharField(max_length=1500)
    category = models.PositiveSmallIntegerField()
    idea = models.BooleanField(default=False)
    state = models.PositiveSmallIntegerField(choices=State.choices, default=State.NEW)
    unit = models.PositiveSmallIntegerField(choices=UNIT_CHOICES, null=True)
    created = models.DateTimeField(auto_now_add=True)


class Event(models.Model):
    appeal = models.ForeignKey(Appeal, related_name="events", on_delete=models.CASCADE)
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    state = models.PositiveSmallIntegerField(choices=State.choices)
    text = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]


class Comment(models.Model):
    appeal = models.ForeignKey(Appeal, related_name="comments", on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.PROTECT)
    text = models.CharField(max_length=500)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]


class Feedback(models.Model):
    appeal = models.ForeignKey(Appeal, related_name="feedback", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    supported = models.BooleanField(default=False)
    emoji = models.PositiveSmallIntegerField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["appeal", "user"], name="one_feedback_per_student"),
        ]


class Notice(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE)
    appeal = models.ForeignKey(Appeal, on_delete=models.CASCADE)
    text = models.CharField(max_length=250)
    read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
