from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from src.schema import AgentState
from src.tools import TOOL_REGISTRY
import os
from dotenv import load_dotenv

# Load keys immediately at the module entry boundary
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1,api_key=OPENAI_API_KEY)
llm_with_tools = llm.bind_tools(TOOL_REGISTRY)

CHAT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an elite, production-grade ReAct framework assistant specializing in climatology and wardrobe orchestration.
You solve requests sequentially by following this explicit architecture plan:
1. Locate the query city target and call 'fetch_city_weather'.
2. Use the verified content from that weather payload to execute 'generate_clothing_recommendations'.
3. Synthesize both operational facts clearly into a concise markdown payload response.

You must state your direct strategic execution step to the user before calling tools."""),
    MessagesPlaceholder(variable_name="messages")
])

def reasoning_node(state: AgentState) -> dict:
    formatted_prompt = CHAT_PROMPT.format_messages(messages=state["messages"])
    response = llm_with_tools.invoke(formatted_prompt)
    return {"messages": [response]}

def router_conditional_edge(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "execute_tools"
    return "synthesize"

workflow = StateGraph(AgentState)
workflow.add_node("reasoning", reasoning_node)
workflow.add_node("execute_tools", ToolNode(TOOL_REGISTRY))

workflow.add_edge(START, "reasoning")
workflow.add_conditional_edges(
    "reasoning",
    router_conditional_edge,
    {
        "execute_tools": "execute_tools",
        "synthesize": END
    }
)
workflow.add_edge("execute_tools", "reasoning")

app = workflow.compile()
