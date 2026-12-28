# FeedGancio

This document will guide you through the necessary steps to get FeedGancio up
and running.

## Description

Use FeedGancio to feed a Gancio instance with events from an RSS source, using
a couple of language models to detect and parse events.

## Getting Started

### Dependencies

* [Poetry](https://python-poetry.org/)

### Installing

First, use Git to clone the repository or simply download the files.

Then, go to the root directory and download Llama if you want to use the
default local provider. Version 3.2.3B is the default but you may download
whatever you want and change the path via configuration:
```
cd feed-gancio/
wget https://huggingface.co/hugging-quants/Llama-3.2-3B-Instruct-Q8_0-GGUF/resolve/main/llama-3.2-3b-instruct-q8_0.gguf
```

Version 3.2.1B is significantly smaller and could be an alternative, although I
haven't tested it:
```
wget https://huggingface.co/hugging-quants/Llama-3.2-1B-Instruct-Q8_0-GGUF/resolve/main/llama-3.2-1b-instruct-q8_0.gguf
```

Then:
```
poetry install
```

To use a remote OpenAI model instead, skip downloading Llama, set
`LLM_PROVIDER="openai"`, and provide `OPENAI_API_KEY` in your environment or
the env file passed with `--env-file`. Set `LLM` to a compatible OpenAI model
ID, such as `gpt-4o-mini`.

### Configuring

The environment variables are listed and described [here](docs/configuration.md).

### Running

Go to the root directory:
```
cd feed-gancio/
```

Then, for an English feed, just pass feed URL followed by the Gancio instance URL:
```
PYTHONPATH=. poetry run typer feed-gancio.py run https://news.mit.edu/rss/feed https://vamosjuntes.com.ar/api/events/
```

For a Spanish feed, add an environment file:
```
PYTHONPATH=. poetry run typer feed-gancio.py run https://ffyh.unc.edu.ar/ciffyh/feed/ https://vamosjuntes.com.ar/api/events/ --env-file es.env
```

For an English feed, using [UNC's supercomputer](https://supercomputo.unc.edu.ar/), add environment file and API key:
```
PYTHONPATH=. OPENAI_API_KEY=<YOUR_API_KEY> poetry run typer feed-gancio.py run https://news.mit.edu/rss/feed https://vamosjuntes.com.ar/api/events/ --env-file en-with-unc-supercomputer.env
```

For a Spanish feed, using [UNC's supercomputer](https://supercomputo.unc.edu.ar/), add environment file and API key:
```
PYTHONPATH=. OPENAI_API_KEY=<YOUR_API_KEY> poetry run typer feed-gancio.py run https://ffyh.unc.edu.ar/ciffyh/feed/ https://vamosjuntes.com.ar/api/events/ --env-file es-with-unc-supercomputer.env
```

To send all the events without prompting the user:
```
PYTHONPATH=. poetry run typer feed-gancio.py run https://news.mit.edu/rss/feed https://vamosjuntes.com.ar/api/events/ --send-all
```

## Development

### Running tests

To run all tests (both unit and integration tests):
```
PYTHONPATH=. poetry run pytest
```

To show stdout:
```
PYTHONPATH=. poetry run pytest -s
```

To run integration tests only:
```
PYTHONPATH=. poetry run pytest -m integration
```

To run unit tests only:
```
PYTHONPATH=. poetry run pytest -m 'not integration'
```

### Updating configuration document

```
PYTHONPATH=. poetry run pydantic-settings-export
```

## Help

TODO

## Authors

[Javier Gallo](https://github.com/javiergallo)

## License

[Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)

## Acknowledgments

* Everyone at [Mariconear.social](https://mariconear.social/about),
but specially [Sondra](https://mariconear.social/@Sondra).
* [UNC Supercómputo](https://supercomputo.unc.edu.ar/) for giving us access to
their models via API.
