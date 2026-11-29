import os
import gradio as gr
from smolagents import OpenAIModel, CodeAgent, MCPClient

SERVER_URL = os.environ["MCP_SERVER_URL"]

mcp_client = MCPClient(
    {"url": SERVER_URL, "transport": "streamable-http"},
    structured_output=False,
)

try:
    tools = mcp_client.get_tools()

    model = OpenAIModel(
        model_id=os.environ["BEDROCK_MODEL"],
        api_base=os.environ["BEDROCK_BASE_URL"],
        api_key=os.environ["BEDROCK_API_KEY"],
    )
    agent = CodeAgent(
        tools=[*tools],
        model=model,
        additional_authorized_imports=["json"],
    )

    def chat(message, history):
        return str(agent.run(message, reset=False))

    demo = gr.ChatInterface(
        fn=chat,
        examples=["Analyze the sentiment of the following text 'This is awesome'"],
        cache_examples=False,
        title="Agent with MCP Tools",
        description="A simple agent that uses my sentiment analysis MCP server on AWS.",
    )

    demo.launch()
finally:
    mcp_client.disconnect()