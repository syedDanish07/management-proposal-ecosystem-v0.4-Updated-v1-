"""Abstract AI provider interface.

The application talks to this interface only. A real provider can be added
later by implementing the same methods — no application redesign needed.
Every provider must declare whether its output is simulated.
"""
from abc import ABC, abstractmethod


class AIProvider(ABC):
    provider_id: str = "unknown"
    is_simulated: bool = True

    @abstractmethod
    def generate_draft(self, inputs: dict, skill_text: str, template_text: str = "", category_context: str = "", kb_context: str = "", verification: str = "") -> str:
        """Skill 01 — draft proposal from requirement inputs.

        template_text: optional active report template content (from template_files table).
        category_context: optional category reference material (from category_references).
        Empty string for either means none supplied — provider should fall back gracefully.
        """

    @abstractmethod
    def critique(self, draft: str, mandate: str, skill_text: str, kb_context: str = "") -> list[dict]:
        """Skill 02 — critique findings (MAJ / MIN)."""

    @abstractmethod
    def verify_and_format(self, draft: str, findings: list[dict], skill_text: str, kb_context: str = "") -> dict:
        """Skill 03 — verification gate decision + formatted draft."""

    @abstractmethod
    def heavy_critique(self, draft: str, mandate: str, prior_findings: list[dict],
                       prior_gate: str | None, skill_text: str, kb_context: str = "") -> dict:
        """Second-pass heavy critique (Skill 04). Director/ITDSM only."""
        ...
