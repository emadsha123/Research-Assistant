from typing_extensions import TypedDict 
import operator 
from typing import List, Annotated 
from src.Schemas import * 


class ResearchGraphState(TypedDict):
    topic: str 
    max_analysts: int 
    human_analyst_feedback: str 
    analysts: List[Analyst] 
    sections: Annotated[list, operator.add]
    introduction: str 
    content: str 
    conclusion: str 
    final_report: str