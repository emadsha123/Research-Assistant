from src.Interview_Subgraph.state import InterviewState 
from langchain_core.messages import SystemMessage, AIMessage, get_buffer_string, HumanMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_community.tools.tavily_search import TavilySearchResults 
from langchain_community.document_loaders import WikipediaLoader
from utils import setup_llm 
from src.Prompts import * 
from src.Schemas import *

llm = setup_llm() 


def generate_question( state:InterviewState):
    analyst = state["analyst"]


    formatted_prompt = question_instructions.format(goals = analyst.persona) 
    question = llm.invoke([SystemMessage(content=formatted_prompt)] + state["messages"])
    return {"messages":question}

def search_web(self, state: InterviewState):

    parser = PydanticOutputParser(pydantic_object = SearchQuery)
    format_instructions = parser.get_format_instructions()
    formatted_prompt = search_instructions.format(format_instructions = format_instructions)
    search_query = llm.invoke([SystemMessage(content=formatted_prompt)] + state["messages"])
    query = parser.parse(search_query.content)  
    tavily_search = TavilySearchResults(max_results = 3) 
    search_docs = tavily_search.invoke(query.search_query)

    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}"/>\n{doc["content"]}\n</Document>'
            for doc in search_docs
        ]
    )

    return {"context": [formatted_search_docs]} 


def search_wikipedia( state: InterviewState):
    """ Retrieve docs from wikipedia """ 

    parser = PydanticOutputParser(pydantic_object = SearchQuery)
    format_instructions = parser.get_format_instructions()
    formatted_prompt = search_instructions.format(format_instructions = format_instructions)
    search_query = llm.invoke([SystemMessage(content=formatted_prompt)] + state["messages"]) 
    query = parser.parse(search_query.content) 
    search_docs = WikipediaLoader(query= query.search_query, load_max_docs=2).load() 

    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.metadata["source"]}" page="{doc.metadata.get("page", "")}"/>\n{doc.page_content}\n</Document>'
            for doc in search_docs
        ]
    )

    return {"context": [formatted_search_docs]}

def generate_answer(state:InterviewState):
    analyst = state["analyst"]
    messages = state["messages"] 
    context = state["context"] 

    formatted_prompt = answer_instructions.format(goals=analyst.persona, context= context)
    answer = llm.invoke([SystemMessage(content=formatted_prompt)] + state["messages"]) 
    answer.name = "expert" 
    return {"messages": [answer]} 


def save_interview(state:InterviewState):

    messages = state["messages"]
    interview = get_buffer_string(messages)
    return {"interview": interview}


def check_condition(state:InterviewState, name:str ="expert"):
    """ Route between question and answer """ 
    messages = state["messages"] 
    max_num_turns = state.get("max_num_turns",2) 

    num_responses = len(
        [m for m in messages if isinstance(m, AIMessage) and m.name==name]
    )

    if num_responses >= max_num_turns:
        return "save_interview" 

    last_question = messages[-2] 
    if "Thank you so much for your help" in last_question.content:
        return "save_interview" 

    return "ask_question" 

def write_section(state:InterviewState):
    analyst = state["analyst"]
    context = state["context"]
    interview = state["interview"] 

    
    system_message = section_writer_instructions.format(focus = analyst.description) 
    section = llm.invoke([SystemMessage(content=system_message)] + [HumanMessage(content=f"Use this source to write your section {context}")])
    return {"sections": [section.content]}
