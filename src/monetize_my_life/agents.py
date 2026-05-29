"""Agent factories for Monetizer and Momentum.

Each factory reads the corresponding skill prompt from disk and configures
a Google Antigravity agent with:
  - TemplatedSystemInstructions (persona from the skill prompt)
  - Custom tools (save_analysis, experiment tracker)
  - Conversation persistence (save_dir)
  - Skills directory for cross-referencing
  - Model defaulting to claude-opus-4.6 with quality disclaimer for others
"""

from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

from google.antigravity import Agent, LocalAgentConfig
from google.antigravity.types import TemplatedSystemInstructions

from .tools import (
    create_experiment,
    list_experiments,
    save_analysis,
    update_experiment,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_SKILLS_DIR = Path("../skills")

DEFAULT_MODEL = "claude-opus-4.6"

_SAVE_DIR = Path(
    os.environ.get("MONETIZE_SAVE_DIR", "")
) if os.environ.get("MONETIZE_SAVE_DIR") else Path.home() / ".monetize-my-life" / "sessions"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_skill_prompt(skill_name: str) -> str:
    """Read a skill markdown file and return its content as the system prompt.

    Strips the YAML frontmatter (added for AGY skill discovery) so the
    agent receives only the prompt body.
    """
    path = _SKILLS_DIR / f"{skill_name}.md"
    if not path.exists():
        raise FileNotFoundError(
            f"Skill file not found: {path}. "
            f"Ensure the skills/ directory is in the project root."
        )
    text = path.read_text(encoding="utf-8")

    # Strip YAML frontmatter if present (--- ... ---)
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            text = parts[2].strip()

    return text


def _resolve_model(model: str | None) -> str:
    """Resolve model identifier with quality disclaimer for non-default models."""
    if model is None:
        return DEFAULT_MODEL

    if model != DEFAULT_MODEL:
        warnings.warn(
            f"Using model '{model}' instead of the recommended '{DEFAULT_MODEL}'. "
            f"The quality of responses may be less than desired. "
            f"For best results, use '{DEFAULT_MODEL}'.",
            UserWarning,
            stacklevel=3,
        )

    return model


def _ensure_save_dir() -> str:
    """Create and return the session persistence directory."""
    os.makedirs(_SAVE_DIR, exist_ok=True)
    return _SAVE_DIR


# ---------------------------------------------------------------------------
# Agent Factories
# ---------------------------------------------------------------------------

def create_monetizer_agent(
    model: str | None = None,
    conversation_id: str | None = None,
    save_dir: str | None = None,
) -> tuple[LocalAgentConfig, type[Agent]]:
    """Create a configured Monetizer agent.

    The Monetizer conducts an adaptive discovery interview (up to 30
    questions), then delivers a ranked analysis of the 5 highest-ROI
    AI monetization plays specific to the user.

    Args:
        model: Model identifier. Defaults to claude-opus-4.6.
            A quality disclaimer is shown for non-default models.
        conversation_id: Resume a previous Monetizer session.
        save_dir: Directory for conversation persistence.
            Defaults to ~/.monetize-my-life/sessions/.

    Returns:
        A tuple of (config, Agent) ready for ``async with Agent(config)``.
    """
    resolved_model = _resolve_model(model)
    prompt = _load_skill_prompt("monetizer")

    config_kwargs = {
        "model": resolved_model,
        "system_instructions": TemplatedSystemInstructions(identity=prompt),
        "tools": [save_analysis],
        "skills_paths": [str(_SKILLS_DIR)],
        "save_dir": save_dir or _ensure_save_dir(),
    }

    if conversation_id:
        config_kwargs["conversation_id"] = conversation_id

    return LocalAgentConfig(**config_kwargs)


def create_momentum_agent(
    model: str | None = None,
    conversation_id: str | None = None,
    save_dir: str | None = None,
) -> LocalAgentConfig:
    """Create a configured Momentum agent.

    Momentum is the execution partner to Monetizer. It converts a
    monetization play into continuous forward motion through evidence,
    experiments, assets, and reality-facing action.

    Args:
        model: Model identifier. Defaults to claude-opus-4.6.
            A quality disclaimer is shown for non-default models.
        conversation_id: Resume a previous Momentum session.
        save_dir: Directory for conversation persistence.
            Defaults to ~/.monetize-my-life/sessions/.

    Returns:
        A LocalAgentConfig ready for ``async with Agent(config)``.
    """
    resolved_model = _resolve_model(model)
    prompt = _load_skill_prompt("momentum")

    config_kwargs = {
        "model": resolved_model,
        "system_instructions": TemplatedSystemInstructions(identity=prompt),
        "tools": [
            create_experiment,
            list_experiments,
            update_experiment,
            save_analysis,
        ],
        "skills_paths": [str(_SKILLS_DIR)],
        "save_dir": save_dir or _ensure_save_dir(),
    }

    if conversation_id:
        config_kwargs["conversation_id"] = conversation_id

    return LocalAgentConfig(**config_kwargs)


async def handoff_to_momentum(
    monetizer_output: str,
    model: str | None = None,
    save_dir: str | None = None,
) -> Agent:
    """Start a Momentum session pre-loaded with Monetizer output.

    Creates a seamless transition from Monetizer Phase 2 → Momentum.
    The Monetizer output is sent as the first user message so Momentum
    can immediately produce its Momentum Map.

    Args:
        monetizer_output: The full text output from a Monetizer session
            (typically the Phase 2 analysis).
        model: Model identifier. Defaults to claude-opus-4.6.
        save_dir: Directory for conversation persistence.

    Returns:
        An active Agent instance with the first Momentum response ready.
        Caller is responsible for managing the async context.
    """
    config = create_momentum_agent(model=model, save_dir=save_dir)
    agent = Agent(config)
    await agent.__aenter__()

    # Send Monetizer output as the opening message
    response = await agent.chat(
        f"Here is the Monetizer output for the play I want to execute:\n\n"
        f"{monetizer_output}"
    )

    # Print the Momentum Map
    async for chunk in response:
        print(chunk, end="", flush=True)
    print()

    return agent
