"""Custom tools for Monetizer and Momentum agents.

These tools extend the agents beyond pure conversation:
  - save_analysis: Persists Monetizer's Phase 2 output to disk
  - create_experiment: Logs structured experiments for Momentum tracking
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

try:
    from google.antigravity import ToolContext
except ImportError:
    ToolContext = None  # Allow standalone use without google-antigravity


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

def _output_dir() -> str:
    """Resolve the output directory, creating it if needed."""
    base = os.environ.get(
        "MONETIZE_OUTPUT_DIR",
        os.path.join(os.path.expanduser("~"), ".monetize-my-life", "output"),
    )
    os.makedirs(base, exist_ok=True)
    return base


def _experiments_file() -> str:
    """Path to the experiments log."""
    return os.path.join(_output_dir(), "experiments.jsonl")


# ---------------------------------------------------------------------------
# Tool: save_analysis
# ---------------------------------------------------------------------------

def save_analysis(
    analysis_json: str,
    filename: str = "",
    ctx: ToolContext = None,
) -> str:
    """Saves the Monetizer's full analysis to a JSON file on disk.

    Call this after producing the Phase 2 monetization analysis so the user
    has a persistent, machine-readable copy of the ranked plays.

    Args:
        analysis_json: The full analysis as a JSON string (matching the
            MonetizationAnalysis schema).
        filename: Optional custom filename. Defaults to a timestamped name.
        ctx: Tool context (injected automatically).
    """
    out_dir = _output_dir()

    if not filename:
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"monetization_analysis_{ts}.json"

    if not filename.endswith(".json"):
        filename += ".json"

    filepath = os.path.join(out_dir, filename)

    # Pretty-print if valid JSON, otherwise save raw
    try:
        parsed = json.loads(analysis_json)
        content = json.dumps(parsed, indent=2)
    except (json.JSONDecodeError, TypeError):
        content = analysis_json

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    # Track in tool context if available
    if ctx is not None:
        saved = ctx.get_state("saved_analyses", [])
        saved.append(filepath)
        ctx.set_state("saved_analyses", saved)

    return f"Analysis saved to {filepath}"


# ---------------------------------------------------------------------------
# Tool: create_experiment
# ---------------------------------------------------------------------------

def create_experiment(
    name: str,
    hypothesis: str,
    method: str,
    success_criteria: str,
    ctx: ToolContext = None,
) -> str:
    """Logs a structured experiment for tracking a Momentum play.

    Use this when the user and Momentum agree to test a specific assumption.
    Each experiment is appended to a JSONL log so experiments accumulate
    across sessions.

    Args:
        name: Short, descriptive name for the experiment.
        hypothesis: What we expect to learn or validate.
        method: How the experiment will be conducted.
        success_criteria: What counts as a positive signal.
        ctx: Tool context (injected automatically).
    """
    experiment = {
        "name": name,
        "hypothesis": hypothesis,
        "method": method,
        "success_criteria": success_criteria,
        "status": "planned",
        "result": "",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    filepath = _experiments_file()

    with open(filepath, "a", encoding="utf-8") as f:
        f.write(json.dumps(experiment) + "\n")

    # Track in tool context
    if ctx is not None:
        experiments = ctx.get_state("experiments", [])
        experiments.append(experiment)
        ctx.set_state("experiments", experiments)

    count = _count_experiments()
    return (
        f"Experiment '{name}' logged ({count} total). "
        f"Log: {filepath}"
    )


# ---------------------------------------------------------------------------
# Tool: list_experiments
# ---------------------------------------------------------------------------

def list_experiments(ctx: ToolContext = None) -> str:
    """Lists all logged experiments and their current status.

    Call this to review the experiment backlog and decide what to
    run, update, or kill next.

    Args:
        ctx: Tool context (injected automatically).
    """
    filepath = _experiments_file()

    if not os.path.exists(filepath):
        return "No experiments logged yet."

    experiments = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                experiments.append(json.loads(line))

    if not experiments:
        return "No experiments logged yet."

    lines = [f"**{len(experiments)} experiment(s) logged:**\n"]
    for i, exp in enumerate(experiments, 1):
        status = exp.get("status", "unknown").upper()
        lines.append(
            f"{i}. [{status}] **{exp['name']}**\n"
            f"   Hypothesis: {exp['hypothesis']}\n"
            f"   Method: {exp['method']}\n"
            f"   Success criteria: {exp['success_criteria']}"
        )
        if exp.get("result"):
            lines.append(f"   Result: {exp['result']}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Tool: update_experiment
# ---------------------------------------------------------------------------

def update_experiment(
    experiment_name: str,
    status: str = "",
    result: str = "",
    ctx: ToolContext = None,
) -> str:
    """Updates the status or result of an existing experiment.

    Use this when an experiment moves from planned to running, completes,
    or is killed.

    Args:
        experiment_name: Name of the experiment to update (case-insensitive match).
        status: New status: planned, running, completed, or killed.
        result: Outcome description (typically set when completing).
        ctx: Tool context (injected automatically).
    """
    filepath = _experiments_file()

    if not os.path.exists(filepath):
        return f"No experiments found. Cannot update '{experiment_name}'."

    experiments = []
    updated = False
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            exp = json.loads(line)
            if exp["name"].lower() == experiment_name.lower() and not updated:
                if status:
                    exp["status"] = status
                if result:
                    exp["result"] = result
                exp["updated_at"] = datetime.now(timezone.utc).isoformat()
                updated = True
            experiments.append(exp)

    if not updated:
        return f"Experiment '{experiment_name}' not found."

    with open(filepath, "w", encoding="utf-8") as f:
        for exp in experiments:
            f.write(json.dumps(exp) + "\n")

    return f"Experiment '{experiment_name}' updated."


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _count_experiments() -> int:
    """Count total experiments in the log."""
    filepath = _experiments_file()
    if not os.path.exists(filepath):
        return 0
    with open(filepath, "r", encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())
