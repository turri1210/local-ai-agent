"""Two-turn local tool-calling agent for synthetic incident lookups."""

import argparse
import http.client
import json
import sys

FIXTURES = {
    "DEMO-01": {"state": "completed", "attempts": 1},
    "DEMO-02": {"state": "awaiting_review", "attempts": 2},
}
TOOL = {
    "type": "function",
    "function": {
        "name": "lookup_status",
        "description": "Look up one fictional job by exact reference.",
        "parameters": {
            "type": "object",
            "properties": {"reference": {"type": "string", "enum": list(FIXTURES)}},
            "required": ["reference"],
            "additionalProperties": False,
        },
    },
}


def local_chat(messages, tools):
    payload = {"model": "qwen3", "stream": False, "think": False,
               "messages": messages, "options": {"temperature": 0}}
    if tools:
        payload["tools"] = tools
    client = http.client.HTTPConnection("127.0.0.1", 11434, timeout=90)
    try:
        client.request("POST", "/api/chat", json.dumps(payload),
                       {"Content-Type": "application/json"})
        response = client.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Ollama returned HTTP {response.status}")
        return json.loads(response.read(65536))["message"]
    finally:
        client.close()


def lookup(calls, reference):
    if not isinstance(calls, list) or len(calls) != 1:
        raise ValueError("Expected one tool call")
    fn = calls[0]["function"]
    if fn["name"] != "lookup_status" or fn["arguments"] != {"reference": reference}:
        raise ValueError("Rejected tool or arguments")
    return {"reference": reference, **FIXTURES[reference]}


def run(reference, language="pt", chat=local_chat):
    if reference not in FIXTURES or language not in ("pt", "en"):
        raise ValueError("Invalid scenario")
    question = (f"Consulte a situação de {reference}. Responda em português."
                if language == "pt" else f"Check {reference}. Answer in English.")
    history = [
        {"role": "system", "content": "Call lookup_status exactly once. Then summarize "
         "only the returned status and attempt count in one sentence."},
        {"role": "user", "content": question},
    ]
    first = chat(history, [TOOL])
    evidence = lookup(first.get("tool_calls"), reference)
    result = {"role": "tool", "tool_name": "lookup_status",
              "content": json.dumps(evidence)}
    last = chat([*history, first, result], [])
    if last.get("tool_calls") or not isinstance(last.get("content"), str) or not last["content"].strip():
        raise ValueError("Expected a final answer")
    return {"evidence": evidence, "model_summary": last["content"].strip()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", choices=FIXTURES)
    parser.add_argument("--lang", choices=["pt", "en"], default="pt")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.reference, args.lang), ensure_ascii=False, indent=2))
    except (OSError, http.client.HTTPException, RuntimeError, ValueError,
            KeyError, TypeError, AttributeError) as exc:
        sys.exit(f"Agent stopped ({type(exc).__name__}). Check local Ollama and qwen3.")
