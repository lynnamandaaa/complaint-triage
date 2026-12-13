from fastapi import FastAPI
from typing import Annotated
from pydantic import BaseModel, StringConstraints
from triage import triage
from schemas import TriageDecision

app = FastAPI()



class ComplaintRequest(BaseModel):
    text: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1)
    ]

@app.post("/triage", response_model=TriageDecision)  
def receive_complaint(complaint: ComplaintRequest):
    return triage(complaint.text)