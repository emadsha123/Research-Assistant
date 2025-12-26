from langgraph.graph import MessagesState 
import operator 
from typing import Annotated 
from src.Schemas import *

class InterviewState(MessagesState):
    context: Annotated[list, operator.add]
    analyst: Analyst 
    interview: str
    max_num_turns: int
    question: str
    sections: list