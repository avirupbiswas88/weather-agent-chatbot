import os
import json
import asyncio
import httpx
import gradio as gr
from dotenv import load_dotenv

load_dotenv()

# Point to your production FastAPI wrapper gateway address
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8080")

async def stream_agent_runtime(user_message, history):
    """
    Consumes the FastAPI SSE stream and updates both the main chat window
    and a side panel dedicated to displaying live agent reasoning logs.
    """
    # 1. Append messages using the strict Gradio v5 ChatMessage format
    history.append(gr.ChatMessage(role="user", content=user_message))
    history.append(gr.ChatMessage(role="assistant", content=""))
    yield history, "⏳ Initializing ReAct Agent pipeline reasoning steps...\n"

    # 2. Open an asynchronous connection pool with the backend streaming endpoint
    async with httpx.AsyncClient(timeout=60.0) as client:
        url = f"{API_BASE_URL}/api/v1/stream"
        params = {"query": user_message}
        
        try:
            async with client.stream("GET", url, params=params) as response:
                if response.status_code != 200:
                    yield history, f"❌ Server returned error code: {response.status_code}"
                    return

                agent_thoughts = ""
                final_synthesized_response = ""

                # 3. Parse Server-Sent Events (SSE) line-by-line in real time
                async for line in response.aiter_lines():
                    if not line.strip() or line.startswith(":"):
                        continue
                    
                    if line.startswith("event:"):
                        event_type = line.replace("event:", "").strip()
                        continue
                    
                    if line.startswith("data:"):
                        raw_data = line.replace("data:", "").strip()
                        
                        if raw_data == "[DONE]":
                            break
                        
                        try:
                            payload = json.loads(raw_data)
                            
                            if event_type == "handshake":
                                agent_thoughts += f"⚙️ Session established with Thread ID: {payload.get('thread_id')}\n\n"
                            
                            elif event_type == "reasoning":
                                content = payload.get("content", "")
                                if payload.get("node") == "reasoning" and not final_synthesized_response:
                                    if "思考" in content or "Thinking" in content or "calling" in content.lower():
                                        agent_thoughts += f"💭 Thought Trace:\n{content}\n\n"
                                    else:
                                        final_synthesized_response += content
                                else:
                                    final_synthesized_response += content
                                    
                            elif event_type == "tool_call":
                                for tool in payload.get("tools", []):
                                    agent_thoughts += f"🛠️ Invoking Tool: [{tool['name']}]\n📦 Arguments: {tool['args']}\n\n"
                                    
                            elif event_type == "tool_result":
                                agent_thoughts += f"📥 Tool Output Data Received from [{payload.get('tool')}]:\n{payload.get('output')}...\n\n"

                            # 4. Update the last message in history using the ChatMessage model
                            history[-1] = gr.ChatMessage(
                                role="assistant", 
                                content=final_synthesized_response if final_synthesized_response else "Thinking..."
                            )
                            yield history, agent_thoughts

                        except json.JSONDecodeError:
                            continue
                            
        except Exception as e:
            yield history, f"❌ Connection interface exception encountered: {str(e)}"

# Define custom styling theme components using a clean blocks layout structure
with gr.Blocks(title="Weather & Style ReAct Agent Platform") as demo:
    gr.Markdown("# 🌤️ ReAct Agent Framework Dashboard")
    gr.Markdown("An AI system using LangGraph and the Tavily Search API to analyze real-time urban weather forecasts and suggest appropriate wardrobe styles.")
    
    with gr.Row():
        with gr.Column(scale=3):
            gr.Markdown("### 💬 Assistant Conversation Window")
            # Explicitly omit old configuration flags to prevent layout errors
            chatbot = gr.Chatbot(label="Chat Thread History", height=550)
            msg_input = gr.Textbox(
                placeholder="Ask about a city's current conditions (e.g., 'What should I wear in London right now?')",
                label="User Input Prompt",
                scale=9
            )
            clear_btn = gr.ClearButton([chatbot, msg_input])
            
        with gr.Column(scale=2):
            gr.Markdown("### 🧠 Live Agent Reasoning Logs")
            log_viewer = gr.TextArea(
                label="Internal Thinking Loop & Tool Calls Trace", 
                interactive=False, 
                placeholder="Agent step-by-step telemetry paths will render here during generation...",
                lines=26,
                max_lines=35
            )

    # Wire up inputs and outputs to the async stream function
    msg_input.submit(
        fn=stream_agent_runtime, 
        inputs=[msg_input, chatbot], 
        outputs=[chatbot, log_viewer]
    ).then(
        fn=lambda: "", 
        inputs=None, 
        outputs=msg_input
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)