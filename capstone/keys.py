"""Reads the file .env beside this one into the environment, so the key never sits in the code.

.env holds two lines (copy .env.example and fill them in):
    ANTHROPIC_API_KEY=...        your own Claude key, or your class key from Argus ("ar-...")
    ANTHROPIC_BASE_URL=...       only with a class key: the Argus address followed by /gateway
"""
import os
import pathlib

for line in (pathlib.Path(__file__).with_name(".env").read_text().splitlines()
             if pathlib.Path(__file__).with_name(".env").exists() else []):
    name, sep, value = line.strip().partition("=")
    if sep and name and not name.startswith("#"):
        os.environ.setdefault(name.strip(), value.strip().strip('"'))

# US$ per million tokens (input, output), as charged in November 2026
PRICE = {"claude-sonnet-5-5": (2.00, 10.00), "claude-haiku-5-5": (0.10, 0.50)}


def usd(model: str, tokens_in: int, tokens_out: int) -> float:
    p_in, p_out = PRICE[model]
    return (tokens_in * p_in + tokens_out * p_out) / 1e6
