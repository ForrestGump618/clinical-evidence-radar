import os
from unittest import TestCase
from unittest.mock import Mock, patch

from ce.chat import Chat


def respond(status=200, code=""):
    r = Mock(status_code=status)
    r.json.return_value = ({"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}]}
                           if status == 200 else {"error": {"code": code}})
    return r


@patch.dict(os.environ, {"DEEPSEEK_API_KEY": "primary-test", "CIYUAN_API_KEY": "secondary-test",
                         "DEEPSEEK_BASE_URL": ""})
@patch("ce.chat.requests.post")
class TestChat(TestCase):
    def test_quota_switch_preserves_batch_and_resets_next_run(self, post):
        for response in (respond(402), respond(429, "insufficient_quota"), respond(403, "余额不足")):
            post.reset_mock()
            post.side_effect = [response, respond(), respond(), respond()]
            api = Chat()
            for _ in range(2):
                self.assertEqual(api.complete({"messages": []}, (1, 2)), "{}")
            Chat().complete({}, (1, 2))
            calls = post.call_args_list
            self.assertEqual([c.args[0].split("/")[2] for c in calls],
                             ["api.deepseek.com", "ciyuanweb.cn", "ciyuanweb.cn", "api.deepseek.com"])
            self.assertEqual(calls[1].kwargs["json"]["model"], "deepseek-v4.1-flash")
            self.assertEqual(calls[1].kwargs["json"]["messages"], [])
            self.assertFalse(calls[1].kwargs["allow_redirects"])
            self.assertEqual(calls[1].kwargs["headers"]["Authorization"], "Bearer secondary-test")

    def test_other_failures_never_switch(self, post):
        for status in (400, 401, 403, 429, 503):
            post.return_value = respond(status, "rate_limit_exceeded")
            api = Chat()
            with self.assertRaises(RuntimeError):
                api.complete({}, (1, 1))
            self.assertEqual(api.provider, "deepseek")
        self.assertEqual(post.call_count, 5)

    def test_no_backup_or_no_balance(self, post):
        with patch.dict(os.environ, {"DEEPSEEK_API_KEY": ""}):
            self.assertFalse(Chat().enabled)
        post.side_effect = [respond(402), respond(402)]
        api = Chat()
        with self.assertRaises(RuntimeError):
            api.complete({}, (1, 1))
        self.assertFalse(api.enabled)
        self.assertEqual(post.call_count, 2)
