"""Video job lifecycle: states and the transitions allowed between them.

    discovered -> researching -> scripting -> voiceover -> editing
        -> quality_check -> awaiting_approval -> approved -> completed

* ``quality_check`` may send a job back to ``editing`` for a re-render.
* ``awaiting_approval`` can only be left by a human decision
  (``approved`` or ``rejected``); the pipeline can never approve its own work.
* Any working state can move to ``failed``; a failed job can be retried from
  ``discovered``.
* ``completed`` and ``rejected`` are final.
"""

from __future__ import annotations

from enum import StrEnum


class JobStatus(StrEnum):
    DISCOVERED = "discovered"
    RESEARCHING = "researching"
    SCRIPTING = "scripting"
    VOICEOVER = "voiceover"
    EDITING = "editing"
    QUALITY_CHECK = "quality_check"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"


ALLOWED_TRANSITIONS: dict[JobStatus, frozenset[JobStatus]] = {
    JobStatus.DISCOVERED: frozenset({JobStatus.RESEARCHING, JobStatus.FAILED}),
    JobStatus.RESEARCHING: frozenset({JobStatus.SCRIPTING, JobStatus.FAILED}),
    JobStatus.SCRIPTING: frozenset({JobStatus.VOICEOVER, JobStatus.FAILED}),
    JobStatus.VOICEOVER: frozenset({JobStatus.EDITING, JobStatus.FAILED}),
    JobStatus.EDITING: frozenset({JobStatus.QUALITY_CHECK, JobStatus.FAILED}),
    JobStatus.QUALITY_CHECK: frozenset(
        {JobStatus.AWAITING_APPROVAL, JobStatus.EDITING, JobStatus.FAILED}
    ),
    JobStatus.AWAITING_APPROVAL: frozenset({JobStatus.APPROVED, JobStatus.REJECTED}),
    JobStatus.APPROVED: frozenset({JobStatus.COMPLETED, JobStatus.FAILED}),
    JobStatus.REJECTED: frozenset(),
    JobStatus.COMPLETED: frozenset(),
    JobStatus.FAILED: frozenset({JobStatus.DISCOVERED}),
}

TERMINAL_STATES: frozenset[JobStatus] = frozenset(
    s for s, targets in ALLOWED_TRANSITIONS.items() if not targets
)

# Transitions that only a human reviewer may perform.
HUMAN_ONLY_STATES: frozenset[JobStatus] = frozenset({JobStatus.APPROVED, JobStatus.REJECTED})

# Actor name used by automated pipeline stages. It can never approve or reject.
SYSTEM_ACTOR = "system"


def can_transition(current: JobStatus, target: JobStatus) -> bool:
    return target in ALLOWED_TRANSITIONS[current]
