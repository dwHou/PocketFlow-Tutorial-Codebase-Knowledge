"""Parse bounded model output without requiring Markdown formatting."""

import re

import yaml


def parse_yaml_response(response: str):
    """Accept plain YAML or a YAML Markdown block; never construct Python objects."""
    if not isinstance(response, str) or not response.strip():
        raise ValueError("LLM returned an empty YAML response")
    if len(response) > 2_000_000:
        raise ValueError("LLM YAML response is too large")
    block = re.search(
        r"```(?:yaml|yml)?[ \t]*\r?\n(.*?)```",
        response,
        flags=re.DOTALL | re.IGNORECASE,
    )
    content = block.group(1) if block else response
    try:
        return yaml.safe_load(content)
    except yaml.YAMLError:
        raise ValueError("LLM returned invalid YAML") from None
