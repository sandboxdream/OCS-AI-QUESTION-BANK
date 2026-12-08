import json
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from openai import AsyncOpenAI

from config import settings
from main import app

PNG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aBOwAAAAASUVORK5CYII="
)
GIF = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"


class AnswerApiTest(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.answer = "甲"
        self.upstream_status = 200
        config = patch.multiple(
            settings,
            api_url="https://api.deepseek.com",
            api_key="test-key",
            model="text-model",
            vision_model=None,
        )
        config.start()
        self.addCleanup(config.stop)

        sdk = patch("llm_client.AsyncOpenAI", side_effect=self.create_client)
        sdk.start()
        self.addCleanup(sdk.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def create_client(self, **kwargs):
        transport = httpx.MockTransport(self.respond)
        http_client = httpx.AsyncClient(transport=transport)
        return AsyncOpenAI(**kwargs, http_client=http_client, max_retries=0)

    def respond(self, request):
        self.requests.append(json.loads(request.content))
        if self.upstream_status != 200:
            return httpx.Response(
                self.upstream_status, json={"error": {"message": "private provider details"}}
            )
        return httpx.Response(
            200,
            json={
                "choices": [{"index": 0, "message": {"role": "assistant", "content": self.answer}}]
            },
        )

    def test_legacy_text_requests(self):
        payload = {
            "question": "选择甲",
            "type": "single",
            "options": "甲\n乙",
            "suggestion_title": "没有附图时保留题干",
        }
        for content_type in ("application/json", "text/plain; charset=utf-8"):
            with self.subTest(content_type=content_type):
                response = self.client.post(
                    "/api/answer",
                    content=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                    headers={"Content-Type": content_type},
                )
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json(), {"code": 1, "question": payload["question"], "answer": "甲"})
                request = self.requests[-1]
                self.assertEqual(request["model"], "text-model")
                self.assertEqual(request["messages"][1]["content"], "题目类型: single\n\n选择甲\n\n选项: 甲\n乙")

    def test_image_question_and_options_keep_ocs_numbering(self):
        self.answer = "甲 [图片2]#乙"
        original = "求这个公式 https://example.com/formula"
        response = self.client.post(
            "/api/answer",
            json={
                "question": original,
                "type": "multiple",
                "options": "甲 https://example.com/plot\n乙",
                "suggestion_title": "求这个公式 [图片1]",
                "suggestion_options": "甲 [图片2]\n乙",
                "images": [PNG, GIF],
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {"code": 1, "question": original, "answer": self.answer})
        request = self.requests[-1]
        self.assertEqual(request["model"], "deepseek-flash")
        self.assertEqual(
            request["messages"][1]["content"],
            [
                {"type": "text", "text": "题目类型: multiple\n\n求这个公式 [图片1]\n\n选项: 甲 [图片2]\n乙"},
                {"type": "text", "text": "[图片1]"},
                {"type": "image_url", "image_url": {"url": PNG}},
                {"type": "text", "text": "[图片2]"},
                {"type": "image_url", "image_url": {"url": GIF}},
            ],
        )

    def test_vision_model_override_and_missing_suggestion(self):
        with patch.object(settings, "vision_model", "custom-vision"):
            response = self.client.post(
                "/api/answer",
                json={
                    "question": "原题",
                    "options": "原选项",
                    "suggestion_title": "",
                    "images": [PNG],
                },
            )
        self.assertEqual(response.status_code, 200, response.text)
        request = self.requests[-1]
        self.assertEqual(request["model"], "custom-vision")
        self.assertEqual(request["messages"][1]["content"][0]["text"], "原题\n\n选项: 原选项")

    def test_malformed_images_are_rejected_before_model_call(self):
        for invalid in ("https://example.com/a.png", "data:image/png;base64,not-base64!"):
            with self.subTest(invalid=invalid):
                response = self.client.post("/api/answer", json={"images": [invalid]})
                self.assertEqual(response.status_code, 422, response.text)
                self.assertNotIn(invalid, response.text)
        self.assertEqual(self.requests, [])

    def test_upstream_error_does_not_echo_provider_body(self):
        self.upstream_status = 400
        response = self.client.post("/api/answer", json={"images": [PNG]})
        self.assertEqual(response.status_code, 502, response.text)
        self.assertEqual(response.json(), {"detail": "Model API request failed (upstream HTTP 400)"})


if __name__ == "__main__":
    unittest.main()
