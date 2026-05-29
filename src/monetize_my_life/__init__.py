"""Monetize My Life — AI monetization strategist and execution partner.

Built on the Google Antigravity SDK. Two coordinated agents:
  - Monetizer: Discovery interview → ranked monetization analysis
  - Momentum: Execution partner → continuous forward motion
"""

# Lazy imports to avoid requiring google-antigravity at import time
# (allows models and tools to be used independently for testing/scripting)


def create_monetizer_agent(*args, **kwargs):
    """Create a configured Monetizer agent. See agents.py for full docs."""
    from .agents import create_monetizer_agent as _create_monetizer
    return _create_monetizer(*args, **kwargs)


def create_momentum_agent(*args, **kwargs):
    """Create a configured Momentum agent. See agents.py for full docs."""
    from .agents import create_momentum_agent as _create_momentum
    return _create_momentum(*args, **kwargs)


async def handoff_to_momentum(*args, **kwargs):
    """Start Momentum pre-loaded with Monetizer output. See agents.py for full docs."""
    from .agents import handoff_to_momentum as _handoff
    return await _handoff(*args, **kwargs)


from .models import MonetizationAnalysis, MonetizationPlay  # noqa: E402

__all__ = [
    "create_monetizer_agent",
    "create_momentum_agent",
    "handoff_to_momentum",
    "MonetizationAnalysis",
    "MonetizationPlay",
]
