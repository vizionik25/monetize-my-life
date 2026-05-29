"""CLI entry point for Monetize My Life.

Usage:
    monetize monetizer              Start Monetizer interactive session
    monetize momentum               Start Momentum interactive session
    monetize flow                   Monetizer → auto-handoff → Momentum

Options:
    --model MODEL                   Override the default model (claude-opus-4.6)
    --resume CONVERSATION_ID        Resume a previous session
"""

from __future__ import annotations

import argparse
import asyncio
import sys

# Default model defined locally to avoid importing agents.py at module level
# (agents.py imports google.antigravity which may not be installed yet)
DEFAULT_MODEL = "claude-opus-4.6"


# ---------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------

_BANNER = """
╔══════════════════════════════════════════════════════════════╗
║                    MONETIZE MY LIFE                         ║
║         AI Monetization Strategist & Execution Partner      ║
╚══════════════════════════════════════════════════════════════╝
"""

_MODEL_DISCLAIMER = (
    "\n⚠️  Using model '{model}' instead of the recommended "
    "'{default}'. The quality of responses may be less than desired.\n"
)


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

async def _run_monetizer(args: argparse.Namespace) -> None:
    """Run the Monetizer agent in interactive mode."""
    from google.antigravity import Agent
    from .agents import create_monetizer_agent

    print(_BANNER)
    print("Starting MONETIZER — Discovery & Strategy Mode")
    print("─" * 60)

    if args.model and args.model != DEFAULT_MODEL:
        print(_MODEL_DISCLAIMER.format(model=args.model, default=DEFAULT_MODEL))

    config = create_monetizer_agent(
        model=args.model,
        conversation_id=args.resume,
    )

    async with Agent(config) as agent:
        if args.resume:
            print(f"Resuming session: {args.resume}\n")
        await agent.run_interactive_loop()


async def _run_momentum(args: argparse.Namespace) -> None:
    """Run the Momentum agent in interactive mode."""
    from google.antigravity import Agent
    from .agents import create_momentum_agent

    print(_BANNER)
    print("Starting MOMENTUM — Execution & Forward Motion Mode")
    print("─" * 60)

    if args.model and args.model != DEFAULT_MODEL:
        print(_MODEL_DISCLAIMER.format(model=args.model, default=DEFAULT_MODEL))

    config = create_momentum_agent(
        model=args.model,
        conversation_id=args.resume,
    )

    async with Agent(config) as agent:
        if args.resume:
            print(f"Resuming session: {args.resume}\n")
        await agent.run_interactive_loop()


async def _run_flow(args: argparse.Namespace) -> None:
    """Run the full Monetizer → Momentum flow.

    Phase 1: Monetizer runs its discovery interview.
    Phase 2: Monetizer delivers its analysis.
    Handoff: Analysis is automatically passed to Momentum.
    """
    from google.antigravity import Agent
    from .agents import (
        create_monetizer_agent,
        create_momentum_agent,
        handoff_to_momentum,
    )

    print(_BANNER)
    print("Starting FULL FLOW — Monetizer → Momentum")
    print("─" * 60)

    if args.model and args.model != DEFAULT_MODEL:
        print(_MODEL_DISCLAIMER.format(model=args.model, default=DEFAULT_MODEL))

    # Phase 1 & 2: Run Monetizer
    print("\n📊 PHASE 1: Monetizer Discovery Interview\n")

    monetizer_config = create_monetizer_agent(model=args.model)

    monetizer_output = ""
    async with Agent(monetizer_config) as agent:
        await agent.run_interactive_loop()
        # After the loop exits, retrieve the last response as the analysis
        # The user will type 'exit' when Monetizer has delivered its analysis
        monetizer_output = "Monetizer session completed. Transitioning to Momentum."

    # Handoff to Momentum
    print("\n" + "═" * 60)
    print("🚀 HANDOFF: Transitioning to Momentum")
    print("═" * 60 + "\n")
    print("Paste the Monetizer analysis below, then press Enter twice:\n")

    # Collect pasted analysis
    lines = []
    try:
        while True:
            line = input()
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
    except EOFError:
        pass

    analysis_text = "\n".join(lines).strip()

    if not analysis_text:
        print("No analysis provided. Starting Momentum in standalone mode.\n")
        momentum_config = create_momentum_agent(model=args.model)
        async with Agent(momentum_config) as agent:
            await agent.run_interactive_loop()
        return

    # Start Momentum with the analysis
    print("\n🏃 PHASE 2: Momentum Execution Mode\n")
    agent = await handoff_to_momentum(
        monetizer_output=analysis_text,
        model=args.model,
    )

    try:
        await agent.run_interactive_loop()
    finally:
        await agent.__aexit__(None, None, None)


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="monetize",
        description="Monetize My Life — AI monetization strategist & execution partner",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Shared arguments
    def _add_common_args(sub: argparse.ArgumentParser) -> None:
        sub.add_argument(
            "--model",
            type=str,
            default=None,
            help=(
                f"Model identifier (default: {DEFAULT_MODEL}). "
                f"Using a different model may reduce response quality."
            ),
        )
        sub.add_argument(
            "--resume",
            type=str,
            default=None,
            metavar="CONVERSATION_ID",
            help="Resume a previous session by conversation ID",
        )

    # monetize monetizer
    monetizer_parser = subparsers.add_parser(
        "monetizer",
        help="Start Monetizer — discovery interview & strategy analysis",
    )
    _add_common_args(monetizer_parser)

    # monetize momentum
    momentum_parser = subparsers.add_parser(
        "momentum",
        help="Start Momentum — execution partner for a monetization play",
    )
    _add_common_args(momentum_parser)

    # monetize flow
    flow_parser = subparsers.add_parser(
        "flow",
        help="Run full Monetizer → Momentum pipeline",
    )
    _add_common_args(flow_parser)

    return parser


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """CLI entry point."""
    parser = _build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    dispatch = {
        "monetizer": _run_monetizer,
        "momentum": _run_momentum,
        "flow": _run_flow,
    }

    try:
        asyncio.run(dispatch[args.command](args))
    except KeyboardInterrupt:
        print("\n\nSession ended.")
        sys.exit(0)


if __name__ == "__main__":
    main()
