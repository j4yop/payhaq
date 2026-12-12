"""Synthetic payslip generation for PayHaq."""

from .adversarial import render_adversarial
from .errors import ERROR_TYPES, applicable_errors, inject_random_error
from .generate import build_prompt, generate_dataset
from .independent import render_independent
from .noisy import render_noisy
from .payroll import build_payslip, recalculate
from .profiles import Profile, random_profile
from .render import render_compact, render_text

__all__ = [
    "ERROR_TYPES",
    "Profile",
    "applicable_errors",
    "build_payslip",
    "build_prompt",
    "generate_dataset",
    "inject_random_error",
    "random_profile",
    "recalculate",
    "render_adversarial",
    "render_compact",
    "render_independent",
    "render_noisy",
    "render_text",
]
