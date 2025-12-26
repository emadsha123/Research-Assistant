from src.Interview_Subgraph.state import InterviewState 
from src.Interview_Subgraph.nodes import * 
from langgraph.graph import StateGraph, START,END

def build_workflow():
    workflow = StateGraph(InterviewState) 
    workflow.add_node("ask_question", generate_question) 
    workflow.add_node("search_wikipedia", search_wikipedia) 
    workflow.add_node("search_web", search_web) 
    workflow.add_node("answer_question", generate_answer) 
    workflow.add_node("save_interview", save_interview) 
    workflow.add_node("write_section", write_section) 

    workflow.add_edge(START, "ask_question") 
    workflow.add_edge("ask_question", "search_web")
    workflow.add_edge("ask_question", "search_wikipedia")
    workflow.add_edge("search_web", "answer_question")
    workflow.add_edge("search_wikipedia", "answer_question") 
    workflow.add_conditional_edges("answer_question", check_condition, ['ask_question','save_interview'])
    workflow.add_edge("save_interview", "write_section") 
    workflow.add_edge("write_section", END) 
    return workflow 