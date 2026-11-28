from typing import Literal

from pydantic import BaseModel, model_validator

class TriageDecision(BaseModel):
    status: Literal["routed", "needs_clarification", "manual_review"]
    team: Literal["Carte", "Comptes", "Transferts"] | None
    reason: str
    follow_up_question: str | None

    @model_validator(mode="after")
    def check_routing(self):
        
        if self.status == "routed" and self.team is None:
            raise ValueError("Une orientation doit avoir une équipe.")

        if self.status == "needs_clarification" and self.follow_up_question is None:
            raise ValueError("Une clarification doit contenir une question.")       
        
        if self.status == "routed" and self.follow_up_question is not None:
            raise ValueError("Une orientation ne doit pas contenir de question.")

        if self.status == "needs_clarification" and self.team is not None:
            raise ValueError("Une clarification ne doit pas attribuer d'équipe.")

        if self.status == "manual_review" and (
            self.team is not None or self.follow_up_question is not None
        ):
            raise ValueError("Une revue manuelle doit laisser l'équipe et la question vides.")
        
        
        return self