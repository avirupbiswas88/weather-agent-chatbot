import json
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from src.agent import app as graph_app
from src.checkpointer import MilvusStateCheckpointer
from dotenv import load_dotenv

# Load keys immediately at the module entry boundary
load_dotenv()

app = FastAPI(title="Weather & Wardrobe ReAct Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

checkpointer = MilvusStateCheckpointer()

class ChatRequest(BaseModel):
    query: str
    thread_id: str = None

@app.post("/api/v1/chat")
async def basic_chat(request: ChatRequest):
    thread_id = request.thread_id or str(uuid.uuid4())
    config = checkpointer.get_config(thread_id)
    try:
        initial_state = {"messages": [HumanMessage(content=request.query)]}
        output = graph_app.invoke(initial_state, config=config)
        checkpointer.persist(thread_id, output)
        return {"thread_id": thread_id, "response": output["messages"][-1].content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/stream")
async def streaming_chat(query: str, thread_id: str = None):
    active_thread = thread_id or str(uuid.uuid4())
    config = checkpointer.get_config(active_thread)
    
    async def event_generator():
        # Yield metadata handshakes first
        yield {"event": "handshake", "data": json.dumps({"thread_id": active_thread})}
        
        initial_state = {"messages": [HumanMessage(content=query)]}
        
        # Async-ready network streaming processing mapping
        for event in graph_app.stream(initial_state, config=config, stream_mode="updates"):
            for node_name, node_output in event.items():
                messages = node_output.get("messages", [])
                for msg in messages:
                    if isinstance(msg, AIMessage):
                        if msg.tool_calls:
                            yield {
                                "event": "tool_call",
                                "data": json.dumps({"node": node_name, "tools": msg.tool_calls})
                            }
                        if msg.content:
                            yield {
                                "event": "reasoning",
                                "data": json.dumps({"node": node_name, "content": msg.content})
                            }
                    elif isinstance(msg, ToolMessage):
                        yield {
                            "event": "tool_result",
                            "data": json.dumps({"tool": msg.name, "output": msg.content[:200]})
                        }
        yield {"event": "end", "data": "[DONE]"}

    return EventSourceResponse(event_generator())

@app.get("/healthz")
def health_check():
    return {"status": "healthy"}
