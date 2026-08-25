from typing import Any
from pydantic import BaseModel, Field

class TriggerContext(BaseModel):
    id:str
    scope:str
    kind:str
    source:str
    payload:dict[str,Any]=Field(default_factory=dict)
    urgency:int=1
    suppression_key:str|None=None
    expires_at:str|None=None