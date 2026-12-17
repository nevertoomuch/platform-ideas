from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.db.models import Prefetch, Q
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import (
    PUBLIC, UNITS, Appeal, Comment, Event, Feedback, Notice, Profile, Role, State,
)


def error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def name(user):
    return user.get_full_name() or user.username


def millis(date):
    return int(date.timestamp() * 1000)


def number(value, allowed):
    if value in {str(n) for n in allowed}:
        return int(value)
    return None


def profile(user):
    initial = Role.MODERATOR if user.is_superuser else Role.STUDENT
    return Profile.objects.get_or_create(user=user, defaults={"role": initial})[0]


def visible(user, person):
    posts = Appeal.objects.all()
    if person.role == Role.MODERATOR:
        return posts
    if person.role == Role.EXPERT:
        return posts.filter(state__in=PUBLIC, unit=person.unit, unit__isnull=False)
    return posts.filter(Q(author=user) | Q(state__in=PUBLIC))


def serialize(post, user, names):
    names[post.author_id] = name(post.author)
    comments = []
    for comment in post.comments.all():
        names[comment.author_id] = name(comment.author)
        comments.append({"by": comment.author_id, "text": comment.text, "time": millis(comment.created)})

    votes = 0
    emojis = [0] * 5
    supported = False
    my_emoji = None
    for feedback in post.feedback.all():
        votes += int(feedback.supported)
        if feedback.emoji is not None:
            emojis[feedback.emoji] += 1
        if feedback.user_id == user.id:
            supported = feedback.supported
            my_emoji = feedback.emoji

    return {
        "id": post.id, "author": post.author_id, "time": millis(post.created),
        "title": post.title, "body": post.body, "cat": post.category,
        "idea": post.idea, "state": post.state,
        "unit": UNITS[post.unit] if post.unit is not None else "",
        "votes": votes, "supported": supported, "emojis": emojis, "myEmoji": my_emoji,
        "comments": comments,
        "history": [
            {"time": millis(event.created), "state": event.state, "text": event.text}
            for event in post.events.all()
        ],
    }


@require_GET
def health(request):
    return JsonResponse({"ok": True})


@never_cache
@ensure_csrf_cookie
@require_GET
def session(request):
    user = request.user
    if not user.is_authenticated:
        return JsonResponse({"me": None})

    person = profile(user)
    names = {user.id: name(user)}
    posts = visible(user, person).select_related("author").prefetch_related(
        "events", "feedback", Prefetch("comments", queryset=Comment.objects.select_related("author"))
    ).order_by("-id")
    result = {
        "me": {"id": user.id, "role": person.role, "unit": person.unit,
               "username": user.username, "admin": user.is_superuser},
        "names": names, "units": UNITS,
        "posts": [serialize(post, user, names) for post in posts],
        "notices": [],
    }
    if person.role == Role.STUDENT:
        notices = Notice.objects.filter(recipient=user).order_by("-id")[:50]
        result["notices"] = [
            {"noticeId": n.id, "id": n.appeal_id, "text": n.text, "read": n.read,
             "time": millis(n.created)} for n in notices
        ]
    if person.role == Role.MODERATOR:
        result["students"] = Profile.objects.filter(role=Role.STUDENT, user__is_active=True).count()
    return JsonResponse(result)


@require_POST
def register(request):
    if request.user.is_authenticated:
        return error("Сначала выйдите из текущей учётной записи.", 409)
    display = request.POST.get("display", "").strip()
    if not 1 <= len(display) <= 64 or "\x00" in display:
        return error("Укажите имя длиной до 64 символов.")
    if "\x00" in request.POST.get("username", ""):
        return error("Недопустимый символ в логине.")
    form = UserCreationForm(request.POST)
    if not form.is_valid():
        return error(next(iter(form.errors.values()))[0])
    try:
        with transaction.atomic():
            user = form.save(commit=False)
            user.first_name = display
            user.save()
            Profile.objects.create(user=user)
    except IntegrityError:
        return error("Логин уже занят.", 409)
    login(request, user)
    return JsonResponse({"ok": True}, status=201)


@require_POST
def sign_in(request):
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "")
    if not username or not password or "\x00" in username:
        return error("Укажите логин и пароль.")
    user = authenticate(request, username=username, password=password)
    if not user:
        return error("Проверьте логин и пароль.", 401)
    login(request, user)
    return JsonResponse({"ok": True})


@require_POST
def sign_out(request):
    logout(request)
    return JsonResponse({"ok": True})


@require_POST
def read_notices(request):
    if not request.user.is_authenticated:
        return error("Войдите на сайт.", 401)
    last = request.POST.get("last", "")
    if not last.isascii() or not last.isdigit() or len(last) > 18:
        return error("Некорректный номер уведомления.")
    Notice.objects.filter(recipient=request.user, id__lte=int(last)).update(read=True)
    return JsonResponse({"ok": True})


@require_POST
@transaction.atomic
def create(request):
    user = request.user
    if not user.is_authenticated:
        return error("Войдите на сайт.", 401)
    if profile(user).role != Role.STUDENT:
        return error("Только студент может подать обращение.", 403)
    title = request.POST.get("title", "").strip()
    body = request.POST.get("body", "").strip()
    category = number(request.POST.get("cat"), range(1, 7))
    kind = request.POST.get("type")
    if category is None or kind not in ("issue", "idea"):
        return error("Выберите тип и категорию.")
    if not title or not body or len(title) > 100 or len(body) > 1500 or "\x00" in title + body:
        return error("Проверьте заголовок и описание.")
    post = Appeal.objects.create(author=user, title=title, body=body, category=category, idea=kind == "idea")
    Event.objects.create(appeal=post, actor=user, state=post.state, text="Обращение отправлено на проверку.")
    return JsonResponse({"id": post.id}, status=201)


def notify(post, text):
    Notice.objects.create(recipient_id=post.author_id, appeal=post, text=text[:250])


def workflow(request, post, action, person):
    reply = request.POST.get("reply", "").strip()
    if len(reply) > 1000 or "\x00" in reply:
        return error("Проверьте текст ответа. Максимальная длина — 1000 символов.")

    if action in ("publish", "reject"):
        if person.role != Role.MODERATOR:
            return error("Нужны права модератора.", 403)
        if post.state != State.NEW:
            return error("Модератор уже обработал обращение.", 409)
        if action == "reject":
            if not reply:
                return error("Объясните автору причину отклонения.")
            post.state = State.REJECTED
            text = reply
        else:
            unit = number(request.POST.get("unit"), UNITS)
            if unit is None:
                return error("Выберите ответственное подразделение.")
            post.state = State.REVIEW
            post.unit = unit
            text = f"Опубликовано. Рассмотрение обращения · {UNITS[unit]}. {reply}".strip()
    elif action in ("start", "finish"):
        if person.role != Role.EXPERT or post.unit is None or person.unit != post.unit:
            return error("Нужны права эксперта назначенного подразделения.", 403)
        expected = State.REVIEW if action == "start" else State.WORK
        if post.state != expected:
            return error("Статус изменился. Откройте обращение заново.", 409)
        if action == "finish" and not reply:
            return error("Для завершения укажите результат работы.")
        post.state = State.WORK if action == "start" else State.DONE
        text = reply or "Эксперт приступил к работе."
    else:
        return error("Неизвестное действие.", 404)

    post.save(update_fields=["state", "unit"])
    Event.objects.create(appeal=post, actor=request.user, state=post.state, text=text)
    notify(post, "Новый статус · " + post.get_state_display())
    return JsonResponse({"id": post.id})


@require_POST
@transaction.atomic
def change(request, pk, action):
    user = request.user
    if not user.is_authenticated:
        return error("Войдите на сайт.", 401)
    person = profile(user)
    # Блокируем одну заявку на время записи, чтобы два участника не сменили статус одновременно.
    post = visible(user, person).select_for_update().filter(pk=pk).first()
    if post is None:
        return error("Обращение недоступно.", 404)
    if action not in ("comment", "like", "emoji"):
        return workflow(request, post, action, person)
    if post.state not in PUBLIC:
        return error("Обращение ещё не опубликовано.", 403)
    if action == "comment":
        text = request.POST.get("text", "").strip()
        if not text or len(text) > 500 or "\x00" in text:
            return error("Введите комментарий длиной до 500 символов.")
        Comment.objects.create(appeal=post, author=user, text=text)
        if user.id != post.author_id:
            notify(post, "Новый комментарий · " + name(user))
    else:
        if person.role != Role.STUDENT:
            return error("Оценки доступны только студентам.", 403)
        value = request.POST.get("value")
        if action == "like":
            if post.author_id == user.id:
                return error("Своё обращение поддержать нельзя.", 403)
            if value not in ("0", "1"):
                return error("Некорректное значение поддержки.")
            changes = {"supported": value == "1"}
        else:
            emoji = number(value, range(5))
            if value != "-1" and emoji is None:
                return error("Выберите реакцию.")
            changes = {"emoji": emoji}
        Feedback.objects.update_or_create(appeal=post, user=user, defaults=changes)
    return JsonResponse({"id": post.id})
