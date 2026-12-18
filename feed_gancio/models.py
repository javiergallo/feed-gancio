from typing import Tuple

from llama_cpp import Llama
from openai import OpenAI
from transformers import pipeline
from transformers.pipelines.base import Pipeline

from feed_gancio.settings import Config


def load_models(config: Config) -> Tuple[Pipeline, Llama | OpenAI]:
    """Load and return the event classifier and language model."""
    classifier = pipeline(
        "zero-shot-classification", model=config.classifier_model
    )
    if config.llm_provider == "openai":
        api_key = (
            config.openai_api_key.get_secret_value()
            if config.openai_api_key
            else None
        )
        if config.openai_base_url:
            llm = OpenAI(api_key=api_key, base_url=config.openai_base_url)
        else:
            llm = OpenAI(api_key=api_key)
    else:
        llm = Llama(
            model_path=config.llm,
            chat_format="chatml",
            n_ctx=config.prompt_context_max_length,
            verbose=False,
        )
    return classifier, llm
