from src.Main_Graph.states import *
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.messages import SystemMessage, HumanMessage
from utils import * 
from src.Prompts import * 
from langgraph.graph import END
from langgraph.types import Send

llm = setup_llm() 

def create_analysts(state: ResearchGraphState):
    topic = state["topic"]
    human_analyst_feedback = state.get("human_analyst_feedback", None)
    max_analysts = state.get("max_analysts", 4)


    parser = PydanticOutputParser(pydantic_object=Perspectives)
    format_instructions = parser.get_format_instructions()

    formatted_prompt = analyst_instructions.format(
        topic=topic,
        human_analyst_feedback=human_analyst_feedback,
        max_analysts=max_analysts,
        format_instructions=format_instructions
    )

    response = llm.invoke(
        [
            SystemMessage(content=formatted_prompt),
            HumanMessage(content="Generate the set of analysts.")
        ]
    )

    analysts = parser.parse(response.content)
    return {"analysts": analysts.analysts} 

def human_feedback(state:GenerateAnalystsState):
    """ No-op node that should be interrpted on """
    pass

def should_continue(state:GenerateAnalystsState):
    human_analyst_feedback = state.get("human_analyst_feedback", None) 
    if human_analyst_feedback:
        return "create_analysts"

    return END

def initiate_all_interviews(state: ResearchGraphState):
    """ This is the map-step where we run each interview sub-graph using send-API """ 

    human_analyst_feedback = state.get("human_analyst_feedback")
    if human_analyst_feedback:
        return "create_analysts"
    else:
        topic = state["topic"]
        return [Send("conduct_interview", {"analyst": analyst,
                                            "messages": [HumanMessage(content=f"So you said you were writing an article on {topic}?")]}) for analyst in state["analysts"]]


def write_report(state:ResearchGraphState):
    topic = state["topic"]
    sections = state["sections"]

    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])

    formatted_prompt = report_writer_instructions.format(topic=topic,context=formatted_str_sections)
    report = llm.invoke([SystemMessage(content=formatted_prompt)] + [HumanMessage(content=f"Write a report upon these memos. ")])

    return {"content": report.content} 


def write_introduction(state: ResearchGraphState):
    topic = state["topic"]
    sections = state["sections"]

    formatted_str_sections = "\n\n".join(f"{section}" for section in sections)
    formatted_prompt = intro_conclusion_instructions.format(topic=topic, formatted_str_sections=formatted_str_sections)
    intro = llm.invoke([SystemMessage(content=formatted_prompt)] + [HumanMessage(content=f"Write the report introduction")])
    return {"introduction": intro.content} 

def write_conclusion(state:ResearchGraphState):
    topic = state["topic"] 
    sections = state["sections"]

    formatted_str_section = "\n\n".join(f"{section}" for section in sections)
    formatted_prompt = intro_conclusion_instructions.format(topic=topic, formatted_str_sections=formatted_str_section)
    conclusion = llm.invoke([SystemMessage(content=formatted_prompt)] + [HumanMessage(content=f"Write the report conclusion")])
    return {"conclusion": conclusion.content}

def finalize_report(state:ResearchGraphState):
    content = state["content"] 
    if content.startswith("##Insights"):
        content = content.strip("## Insights")
    if "##Sources" in content:
        try:
            content, sources = content.split("\n## Sources\n")
        except:
            sources = None
    else:
        sources = None 

    final_report = state["introduction"] + "\n\n-----\n\n" + content + "\n\n------\n\n" + state["conclusion"]
    if sources is not None:
        final_report += "n\n## Sources\n" + sources 
    return {"final_report": final_report}
