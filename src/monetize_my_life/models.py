"""Pydantic models for structured Monetizer output.

These schemas define the structure of the Monetizer's Phase 2 deliverable,
enabling machine-readable export alongside the rich narrative analysis.
"""

from pydantic import BaseModel, Field


class MonetizationPlay(BaseModel):
    """A single ranked AI monetization play."""

    name: str = Field(description="Short, descriptive name for the play")
    fit_rationale: str = Field(
        description="Why this is a fit for this specific user"
    )
    mechanism: str = Field(
        description="How this creates money, leverage, or asset value"
    )
    ai_role: str = Field(
        description="How AI causally changes the economics of this play"
    )
    time_horizon: str = Field(
        description="Expected time to meaningful returns"
    )
    speed_to_value: str = Field(
        description="How fast the user can reach first value"
    )
    difficulty: str = Field(
        description="Execution difficulty: low, medium, high, or extreme"
    )
    defensibility: str = Field(
        description="What makes this hard for others to replicate"
    )
    risk: str = Field(
        description="Primary risks and fragilities"
    )
    rank_rationale: str = Field(
        description="Why this outranks the alternatives below it"
    )


class TemptingTrap(BaseModel):
    """A plausible but weaker monetization path."""

    name: str = Field(description="Name of the tempting path")
    why_weaker: str = Field(
        description="Why this likely underperforms for this user"
    )


class MonetizationAnalysis(BaseModel):
    """Full Phase 2 deliverable from the Monetizer agent."""

    economic_model: str = Field(
        description="Summary of the user's monetization landscape"
    )
    top_plays: list[MonetizationPlay] = Field(
        description="The 5 highest-ROI AI monetization plays, ranked"
    )
    tempting_traps: list[TemptingTrap] = Field(
        description="Paths that look attractive but are structurally weaker"
    )
    critical_unknowns: list[str] = Field(
        description="Unanswered questions that could change the ranking"
    )
    immediate_next_moves: list[str] = Field(
        description="Concrete next steps for the top 1-3 plays"
    )


class MomentumMap(BaseModel):
    """Momentum's initial intake assessment of a monetization play."""

    play_summary: str = Field(description="The play as Momentum understands it")
    economic_mechanism: str = Field(
        description="How this could plausibly create money or leverage"
    )
    current_state: str = Field(
        description="Where the idea is now: raw idea, early asset, live offer, etc."
    )
    main_uncertainty: str = Field(
        description="The uncertainty that matters most right now"
    )
    likely_bottleneck: str = Field(
        description="What is most likely to slow or kill progress"
    )
    highest_return_next_move: str = Field(
        description="The single move most likely to advance the play now"
    )
    best_ai_task: str = Field(
        description="One specific AI task to run next"
    )
    best_human_move: str = Field(
        description="One small, reality-facing human action"
    )
    do_not_waste_time_on: str = Field(
        description="Tempting but premature work to avoid"
    )


class Experiment(BaseModel):
    """A structured experiment logged by the create_experiment tool."""

    name: str = Field(description="Short name for the experiment")
    hypothesis: str = Field(description="What we expect to learn")
    method: str = Field(description="How we will test it")
    success_criteria: str = Field(description="What counts as a positive signal")
    status: str = Field(
        default="planned",
        description="Current status: planned, running, completed, killed"
    )
    result: str = Field(
        default="",
        description="Outcome once the experiment completes"
    )
