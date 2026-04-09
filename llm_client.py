from openai import AsyncOpenAI
import json

from typing import Dict, List, Any, Optional
from config import settings



class LLMClient:
    """
    Client for interacting with LLM APIs that follow the OpenAI format.
    """

    def __init__(self, api_url: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize the LLM client with API URL and key.

        Args:
            api_url: Optional override for the API URL
            api_key: Optional override for the API key
        """
        self.api_url = api_url or settings.api_url
        self.api_key = api_key or settings.api_key
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.api_url)

    async def generate_answer(self, question: str, type: Optional[str] = None, 
                             options: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate an answer for the given question using the LLM API.

        Args:
            question: The question to answer
            type: The type of the question (e.g., single, multiple)
            options: The options for the question

        Returns:
            The response from the LLM API
        """
        # Prepare messages
        messages = []

        # Add system message with format instructions from settings
        system_prompt = settings.default_format_prompt
        messages.append({
            "role": "system",
            "content": system_prompt
        })

        # Prepare user content with question, type, and options if available
        user_content = ""
        if type:
            user_content += f"题目类型: {type}\n\n"

        user_content += question
        if options:
            user_content += f"\n\n选项: {options}"

        # Add user question
        messages.append({
            "role": "user",
            "content": user_content
        })
        # print("LLMClient.generate_answer - messages:", json.dumps(messages, ensure_ascii=False, indent=2))

        try:
            # Make API request using OpenAI client
            response = await self.client.chat.completions.create(
                model=settings.model,
                messages=messages,
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
                stream=False
            )
            
            # Extract content and reasoning (thinking) from response
            message = response.choices[0].message
            content = message.content
            reasoning_content = getattr(message, 'reasoning_content', None)
            
            if reasoning_content:
                print(f"LLMClient.generate_answer - Thinking:\n{reasoning_content}\n")
            
            print(f"LLMClient.generate_answer - Answer: {content}")

            # Convert response to dict for compatibility with existing code
            response_dict = {
                "choices": [
                    {
                        "message": {
                            "content": content,
                            "reasoning_content": reasoning_content
                        }
                    }
                ]
            }

            return response_dict

        except Exception as e:
            # Handle errors
            raise Exception(f"LLM API request failed: {str(e)}")

    def extract_answer_text(self, response: Dict[str, Any]) -> str:
        """
        Extract the answer text from the LLM API response.

        Args:
            response: The response from the LLM API

        Returns:
            The extracted answer text
        """
        try:
            # Extract text from OpenAI-style response
            answer_text = response["choices"][0]["message"]["content"]
            # print(response)
            return answer_text
        except (KeyError, IndexError) as e:
            raise Exception(f"Failed to extract answer from LLM response: {str(e)}")
