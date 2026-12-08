from typing import Any, Optional, Sequence

from openai import AsyncOpenAI

from config import settings


class LLMClient:
    """Client for OpenAI-compatible chat completions."""

    def __init__(self, api_url: Optional[str] = None, api_key: Optional[str] = None):
        self.api_url = api_url or settings.api_url
        self.api_key = api_key or settings.api_key
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.api_url)

    async def close(self) -> None:
        await self.client.close()

    async def generate_answer(
        self,
        question: str,
        type: Optional[str] = None,
        options: Optional[str] = None,
        images: Sequence[str] = (),
    ) -> dict[str, Any]:
        system_prompt = settings.default_format_prompt
        user_text = question
        if type:
            user_text = f"题目类型: {type}\n\n{user_text}"
        if options:
            user_text += f"\n\n选项: {options}"

        model = settings.model
        user_content = user_text
        if images:
            system_prompt += (
                "\n请按 [图片1]、[图片2] 等编号结合附图和公式作答。"
                "如果答案是带图的选项，请原样保留选项全文和 [图片N] 标记，多选答案仍用 # 分隔。"
            )
            user_content = [{"type": "text", "text": user_text}]
            for index, image in enumerate(images, start=1):
                user_content.extend(
                    [
                        {"type": "text", "text": f"[图片{index}]"},
                        {"type": "image_url", "image_url": {"url": image}},
                    ]
                )

            model = settings.vision_model or model
            if not settings.vision_model and self.client.base_url.host == "api.deepseek.com":
                model = "deepseek-flash"

        response = await self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            stream=False,
        )

        if not response.choices:
            raise ValueError("The model did not return a choice")
        message = response.choices[0].message
        content = message.content
        reasoning_content = getattr(message, "reasoning_content", None)

        if reasoning_content:
            print(f"LLMClient.generate_answer - Thinking:\n{reasoning_content}\n")
        print(f"LLMClient.generate_answer - Answer: {content}")

        return {"choices": [{"message": {"content": content, "reasoning_content": reasoning_content}}]}

    def extract_answer_text(self, response: dict[str, Any]) -> str:
        try:
            answer = response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("The model did not return an answer") from exc
        if not isinstance(answer, str):
            raise ValueError("The model did not return text")
        return answer
