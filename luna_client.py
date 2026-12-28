"""OpenAI settings shared by the three solvers."""
from openai import OpenAI

MODEL = "gpt-6-luna"

# The experiment runner records calls. Offline tests use saved answers instead.
handler = None


def ask_openai(client, prompt, proposal=False):
    options = {}
    if proposal:
        options["reasoning"] = {"effort": "none"}

    return client.responses.create(
        model=MODEL,
        input=prompt,
        max_output_tokens=1024,
        store=False,
        **options
    )


def generate(prompt, proposal=False):
    if handler is not None:
        return handler(model=MODEL, contents=prompt, proposal=proposal)

    client = OpenAI(max_retries=0)
    response = ask_openai(client, prompt, proposal)
    if response.status != "completed":
        return ""
    return response.output_text or ""
