"""
Quick check that both course APIs work, and what one call costs.

Before running:
    pip install openai
    export OPENAI_API_KEY="sk-..."          # your own key, created inside Alessandro's OpenAI project
    export OPENROUTER_API_KEY="sk-or-..."   # the shared key from Alessandro's email
Never paste the keys into this file, a notebook, or anything you push to GitHub.
(On Google Colab, store them under "Secrets" and read them with google.colab.userdata.get.)

Run:
    python test_apis.py
"""
import os
from openai import OpenAI

PROMPT = "Reply with exactly one word: OK"

# --- 1. OpenAI: GPT-6 Luna --------------------------------------------------
# Prices from OpenAI's model page (USD per 1M tokens): input 0.10, output 0.50.
openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
r = openai_client.responses.create(
    model="gpt-6-luna",
    input=PROMPT,
    reasoning={"effort": "none"},   # default is "medium", which costs far more
    max_output_tokens=16,
)
u = r.usage
cost = u.input_tokens * 0.10 / 1e6 + u.output_tokens * 0.50 / 1e6
print("GPT-6 Luna  :", repr(r.output_text), "| tokens in/out:", u.input_tokens, u.output_tokens,
      f"| cost ≈ ${cost:.6f}")

# --- 2. OpenRouter: Qwen3.5-9B -----------------------------------------------
# OpenRouter speaks the same protocol as OpenAI; only the base URL and key differ.
router = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
r = router.chat.completions.create(
    model="qwen/qwen3.5-9b",
    messages=[{"role": "user", "content": PROMPT}],
    max_tokens=16,
    extra_body={
        # Turn reasoning off. If the model rejects "none", its reasoning is mandatory:
        # use "low" instead, and keep the same setting for every experiment.
        "reasoning": {"effort": "none"},
        # Cheapest non-quantized host, no silent switching to another host.
        # If this fails with "no endpoints", remove the "quantizations" line and pick
        # a host by hand on https://openrouter.ai/qwen/qwen3.5-9b.
        "provider": {"sort": "price", "quantizations": ["bf16", "fp16"], "allow_fallbacks": False},
        # Once you have chosen a host, pin it instead, e.g.:
        # "provider": {"order": ["<host slug from the model page>"], "allow_fallbacks": False},
    },
)
u = r.usage
served_by = (r.model_extra or {}).get("provider", "unknown")
print("Qwen3.5-9B  :", repr(r.choices[0].message.content), "| tokens in/out:", u.prompt_tokens,
      u.completion_tokens, "| served by:", served_by)
