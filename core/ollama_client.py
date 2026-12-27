"""Chat with a local model through Ollama, letting it call PC commands."""

import inspect
import json
import urllib.request

from config import settings

TYPES = {str: "string", int: "integer", bool: "boolean"}
MAX_ROUNDS = 3


def describe(function):
    """Turn a command function into Ollama's tool format."""
    parameters = inspect.signature(function).parameters

    return {
        "type": "function",
        "function": {
            "name": function.__name__,
            "description": inspect.getdoc(function),
            "parameters": {
                "type": "object",
                "properties": {
                    name: {"type": TYPES[p.annotation]}
                    for name, p in parameters.items()
                },
                "required": list(parameters),
            },
        },
    }


def _post(body):
    request = urllib.request.Request(
        settings.OLLAMA_URL + "/api/chat",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["message"]


def _run(tool, arguments):
    wanted = inspect.signature(tool).parameters
    values = {}

    for name, value in arguments.items():
        if name not in wanted:
            continue
        kind = wanted[name].annotation
        # Small models often send numbers and booleans as text.
        if kind is bool and isinstance(value, str):
            value = value.lower() == "true"
        values[name] = kind(value)

    return tool(**values)


def chat(message, system, history, tools):
    messages = [{"role": "system", "content": system}]

    for turn in history:
        role = "assistant" if turn["role"] == "model" else "user"
        messages.append({"role": role, "content": turn["parts"][0]["text"]})

    messages.append({"role": "user", "content": message})

    by_name = {tool.__name__: tool for tool in tools}
    body = {
        "model": settings.OLLAMA_MODEL,
        "messages": messages,
        "tools": [describe(tool) for tool in tools],
        "stream": False,
        "keep_alive": "30m",
        "options": {"temperature": 0.3, "num_ctx": 4096, "num_predict": 200},
    }
    results = []

    for _ in range(MAX_ROUNDS):
        answer = _post(body)
        calls = answer.get("tool_calls")

        if not calls:
            return answer.get("content", "")

        messages.append(answer)

        for call in calls:
            name = call["function"]["name"]
            try:
                result = _run(by_name[name], call["function"]["arguments"])
            except Exception as error:
                result = f"{name} failed: {error}"

            results.append(result)
            messages.append(
                {"role": "tool", "tool_name": name, "content": result}
            )

    return " ".join(results)
