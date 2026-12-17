from secrets import token_urlsafe

from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings

from .models import Appeal, Feedback, Notice, Profile, Role, State


@override_settings(ALLOWED_HOSTS=["testserver"])
class PlatformTests(TestCase):
    def setUp(self):
        self.author = self.participant("student")
        self.peer = self.participant("friend")
        self.moderator = self.participant("moderator", Role.MODERATOR)
        self.expert = self.participant("expert", Role.EXPERT, 3)
        self.outsider = self.participant("other", Role.EXPERT, 1)
        self.data = {"title": "Сеть в аудитории 403", "body": "В обед нет сигнала.",
                     "type": "issue", "cat": "3"}
        response = self.author.post("/api/posts/", self.data)
        self.assertEqual(response.status_code, 201)
        self.pk = response.json()["id"]

    def participant(self, username, role=Role.STUDENT, unit=None):
        user = User.objects.create_user(username=username)
        Profile.objects.create(user=user, role=role, unit=unit)
        client = Client()
        client.force_login(user)
        return client

    def send(self, client, action, expected=200, **fields):
        response = client.post(f"/api/posts/{self.pk}/{action}/", fields)
        self.assertEqual(response.status_code, expected, response.content)

    def state(self, client):
        return client.get("/api/session/").json()

    def test_complete_workflow(self):
        self.assertFalse(self.state(self.peer)["posts"])
        self.assertFalse(self.state(self.expert)["posts"])
        self.assertEqual(self.state(self.moderator)["posts"][0]["state"], State.NEW)
        self.send(self.moderator, "publish", unit=3)
        self.assertFalse(self.state(self.outsider)["posts"])
        self.assertEqual(self.state(self.expert)["posts"][0]["state"], State.REVIEW)

        self.send(self.peer, "like", value=1)
        self.send(self.peer, "like", value=1)
        self.send(self.peer, "emoji", value=0)
        self.send(self.peer, "emoji", value=1)
        self.assertEqual(Feedback.objects.count(), 1)
        self.send(self.peer, "comment", text="Вчера тоже не работало.")
        self.send(self.expert, "start", reply="Проверим сигнал.")
        self.send(self.expert, "finish", reply="Заменили точку доступа.")
        post = self.state(self.author)["posts"][0]
        self.assertEqual(post["state"], State.DONE)
        self.assertEqual(post["votes"], 1)
        self.assertEqual(post["emojis"], [0, 1, 0, 0, 0])
        self.assertEqual(len(post["comments"]), 1)
        self.assertEqual([e["state"] for e in post["history"]], [0, 1, 2, 3])
        self.assertEqual(post["history"][-1]["text"], "Заменили точку доступа.")
        self.assertEqual(len(self.state(self.author)["notices"]), 4)
        self.assertFalse(self.state(self.peer)["notices"])
        last = Notice.objects.latest("id").id
        self.peer.post("/api/read/", {"last": last})
        self.assertFalse(Notice.objects.filter(read=True).exists())
        self.author.post("/api/read/", {"last": last})
        self.assertFalse(Notice.objects.filter(read=False).exists())
        self.send(self.peer, "like", value=0)
        self.send(self.peer, "emoji", value=-1)
        post = self.state(self.author)["posts"][0]
        self.assertEqual(post["votes"], 0)
        self.assertEqual(sum(post["emojis"]), 0)

    def test_permissions_and_order(self):
        self.assertEqual(Client().post("/api/posts/", self.data).status_code, 401)
        self.assertEqual(self.expert.post("/api/posts/", self.data).status_code, 403)
        self.send(self.author, "publish", 403, unit=3)
        self.send(self.peer, "comment", 404, text="Пока скрыто")
        self.send(self.moderator, "publish", 400, unit=90)
        self.send(self.moderator, "publish", unit=3)
        self.send(self.moderator, "reject", 409, reply="Поздно")
        self.send(self.author, "like", 403, value=1)
        self.send(self.peer, "start", 403)
        self.send(self.outsider, "start", 404)
        self.send(self.expert, "finish", 409, reply="Сразу закрыто")
        self.send(self.expert, "start")
        self.send(self.expert, "start", 409)
        self.send(self.expert, "finish", 400, reply="   ")
        self.send(self.peer, "emoji", 400, value=8)
        self.assertEqual(Appeal.objects.get(pk=self.pk).state, State.WORK)

    def test_rejection(self):
        self.send(self.moderator, "reject", 400, reply="  ")
        self.send(self.moderator, "reject", reply="Уточните номер аудитории.")
        self.assertEqual(self.state(self.author)["posts"][0]["state"], State.REJECTED)
        self.assertFalse(self.state(self.peer)["posts"])
        self.assertFalse(self.state(self.expert)["posts"])
        self.send(self.author, "comment", 403, text="Пример")

    def test_registration_login_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertIsNone(self.state(client)["me"])
        password = token_urlsafe(24)
        data = {"username": "student42", "display": "Студент", "role": 1,
                "password1": password, "password2": password}
        self.assertEqual(client.post("/api/register/", data).status_code, 403)

        def post(path, fields):
            return client.post(path, fields, HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)

        self.assertEqual(post("/api/register/", data).status_code, 201)
        self.assertEqual(self.state(client)["me"]["role"], Role.STUDENT)
        self.assertEqual(post("/api/logout/", {}).status_code, 200)
        self.assertIsNone(self.state(client)["me"])
        self.assertEqual(post("/api/login/", {"username": "student42", "password": password}).status_code, 200)
        self.assertEqual(self.state(client)["me"]["username"], "student42")
