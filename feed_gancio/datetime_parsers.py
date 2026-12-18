import dateparser
import datetime
import json

from llama_cpp import Llama
from loguru import logger
from openai import OpenAI
from typing import Dict

from feed_gancio.settings import Config


class LlamaDatetimeParser:
    """Extract and parse event datetimes with the configured language model."""

    config: Config
    llm: Llama | OpenAI

    def __init__(self, config: Config, llm: Llama | OpenAI):
        self.config = config
        self.llm = llm

    def parse_datetime_strs(self, text: str) -> Dict[str, str]:
        """Extract event start and end datetime strings from text."""
        now = datetime.datetime.now()
        prompt = self.config.datetime_strs_extraction_prompt_template.format(
            start_key=self.config.start_key,
            end_key=self.config.end_key,
            today_str=now.strftime(self.config.date_format),
            now_str=now.strftime(self.config.time_format),
        )
        logger.debug(prompt)
        messages = [
            {
                "role": "system",
                "content": prompt[: self.config.prompt_context_max_length],
            },
            {"role": "user", "content": text},
        ]
        schema = {
            "type": "object",
            "properties": {
                self.config.start_key: {"type": "string"},
                self.config.end_key: {"type": "string"},
            },
        }
        if self.config.llm_provider == "openai":
            response = self.llm.chat.completions.create(
                model=self.config.llm,
                messages=messages,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "event_datetimes",
                        "strict": True,
                        "schema": {
                            **schema,
                            "required": [
                                self.config.start_key,
                                self.config.end_key,
                            ],
                            "additionalProperties": False,
                        },
                    },
                },
                temperature=self.config.temperature,
            )
            response_content = response.choices[0].message.content
        else:
            response = self.llm.create_chat_completion(
                messages=messages,
                response_format={"type": "json_object", "schema": schema},
                temperature=self.config.temperature,
            )
            response_content = response["choices"][0]["message"]["content"]

        content = json.loads(response_content)

        assert isinstance(content, dict)
        assert self.config.start_key in content

        return content

    def parse_datetime(self, text: str) -> datetime.datetime:
        """Normalize a datetime expression to a Python datetime."""
        now = datetime.datetime.now()
        prompt = self.config.datetime_extraction_prompt_template.format(
            today_str=now.strftime(self.config.date_format),
            now_str=now.strftime(self.config.time_format),
        )
        messages = [
            {
                "role": "system",
                "content": prompt[: self.config.prompt_context_max_length],
            },
            {"role": "user", "content": text},
        ]
        schema = {
            "type": "object",
            "properties": {"iso_datetime": {"type": "string"}},
        }
        if self.config.llm_provider == "openai":
            response = self.llm.chat.completions.create(
                model=self.config.llm,
                messages=messages,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "iso_datetime",
                        "strict": True,
                        "schema": {
                            **schema,
                            "required": ["iso_datetime"],
                            "additionalProperties": False,
                        },
                    },
                },
                temperature=self.config.temperature,
            )
            response_content = response.choices[0].message.content
        else:
            response = self.llm.create_chat_completion(
                messages=messages,
                response_format={"type": "json_object", "schema": schema},
                temperature=self.config.temperature,
            )
            response_content = response["choices"][0]["message"]["content"]

        content = json.loads(response_content)

        assert isinstance(content, dict)
        assert "iso_datetime" in content

        return dateparser.parse(
            content["iso_datetime"],
            settings={"RETURN_AS_TIMEZONE_AWARE": False},
        )

    def parse_datetimes(self, text: str) -> Dict[str, datetime.datetime]:
        """Extract and parse event start and end datetimes from text."""
        datetimes = {}
        datetime_strs = self.parse_datetime_strs(text)
        datetimes[self.config.start_key] = self.parse_datetime(
            datetime_strs[self.config.start_key]
        )
        end_datetime_str = datetime_strs.get(self.config.end_key)
        if end_datetime_str:
            datetimes[self.config.end_key] = self.parse_datetime(
                end_datetime_str
            )
        return datetimes
