from langgraph.graph import StateGraph, START, END 
from src.Main_Graph.states import * 
from src.Main_Graph.nodes import *
from src.Interview_Subgraph.subgraph_workflow import build_workflow 


def build_final_workflow():
    subgraph_workflow = build_workflow()
    final_builder = StateGraph(ResearchGraphState) 
    final_builder.add_node("create_analysts", create_analysts) 
    final_builder.add_node("human_feedback", human_feedback)
    final_builder.add_node("conduct_interview", subgraph_workflow.compile())
    final_builder.add_node("write_conclusion", write_conclusion) 
    final_builder.add_node("write_introduction", write_introduction)
    final_builder.add_node("write_report", write_report) 
    final_builder.add_node("finalize_report", finalize_report) 

    final_builder.add_edge(START, "create_analysts")
    final_builder.add_edge("create_analysts", "human_feedback")
    final_builder.add_conditional_edges("human_feedback", initiate_all_interviews, ["create_analysts","conduct_interview"])
    final_builder.add_edge("conduct_interview", "write_conclusion")
    final_builder.add_edge("conduct_interview", "write_introduction")
    final_builder.add_edge("conduct_interview", "write_report")
    final_builder.add_edge("write_conclusion", "finalize_report")
    final_builder.add_edge("write_introduction", "finalize_report")
    final_builder.add_edge("write_report", "finalize_report")
    final_builder.add_edge("finalize_report", END) 

    return final_builder