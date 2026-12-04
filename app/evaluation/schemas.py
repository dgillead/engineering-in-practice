from typing import Self
from pydantic import BaseModel, ConfigDict, Field, model_validator

class GroundingEvaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_grounded: bool
    unsupported_claims: list[str]
    explanation: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_consistency(self) -> Self:
        if self.is_grounded and self.unsupported_claims:
            raise ValueError(
                "Grounded responses cannot have unsupported claims"
            )

        if not self.is_grounded and not self.unsupported_claims:
            raise ValueError(
                "Ungrounded responses must identify unsupported claims"
            )

        return self


class PersonaEvaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_persona_adherent: bool
    violations: list[str]
    explanation: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_consistency(self) -> Self:
        if self.is_persona_adherent and self.violations:
            raise ValueError(
                "Persona-adherent responses cannot have violations"
            )

        if not self.is_persona_adherent and not self.violations:
            raise ValueError(
                "Non-adherent responses must identify violations"
            )

        return self


class AnswerCompletenessEvaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_complete: bool
    missing_aspects: list[str]
    explanation: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_consistency(self) -> Self:
        if self.is_complete and self.missing_aspects:
            raise ValueError(
                "Complete answers cannot have missing aspects"
            )

        if not self.is_complete and not self.missing_aspects:
            raise ValueError(
                "Incomplete answers must identify missing aspects"
            )

        return self