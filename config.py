from pydantic_settings import BaseSettings
from typing import Optional


class LLMSettings(BaseSettings):
    """
    Configuration settings for the LLM API.
    """
    api_url: str = "https://api.deepseek.com"  # Default API URL
    api_key: str = ""  # API key/token - Set this via environment variable LLM_API_KEY
    model: str = "deepseek-chat"  # Model name
    temperature: float = 0.7  # Controls randomness
    max_tokens: int = 1000  # Maximum number of tokens to generate
    timeout: int = 30  # Request timeout in seconds
    debug_mode: bool = False  # Whether to include raw LLM responses in API responses

    # Default format prompt to ensure structured responses from the LLM
    default_format_prompt: str = """
    你需要解答用户提出的问题，用户会给出题目、题目类型。如果是选择题则也会给出选项。题目和选项中，可能存在乱码，请直接忽略，只考虑普通文本内容。你的回答中，请直接输出答案的内容，如果是选择题，请输出正确选项的内容（全文），如果是单选题，请只选出最正确的选项，不要选择多余选项。如果是多选题，请输出所有正确选项的选项文本。答案之间使用#作为间隔，如果是判断题，请输出“正确”或“错误”。
    """

    class Config:
        env_prefix = "LLM_"  # Environment variables prefix
        env_file = ".env"  # Load from .env file

# Global settings instance
settings = LLMSettings()
