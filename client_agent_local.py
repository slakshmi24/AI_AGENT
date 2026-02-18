import asyncio
import json
import sys
from openai import AsyncOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_persistent_agent():
    client = AsyncOpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    server_params = StdioServerParameters(command="python", args=["server.py"])
    
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            
            mcp_tools = await session.list_tools()
            local_tools = [{
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema
                }
            } for t in mcp_tools.tools]
            
            # This list stores the entire conversation history
            messages = [{"role": "system", "content": "You are a precise Software Engineer. If a tool returns an error or says a PR is not found, DO NOT pretend it worked. Stop and ask the user for the correct information."}]
            
            print("\n" + "="*50)
            print("🚀 Universal PR Assistant Ready (Type 'exit' to quit)")
            print("="*50)

            while True:
                user_input = input("\n👤 You: ")
                if user_input.lower() in ["exit", "quit", "bye"]:
                    print("Goodbye!")
                    break

                messages.append({"role": "user", "content": user_input})
                
                # The Reasoning/Acting Loop
                while True:
                    response = await client.chat.completions.create(
                        model="llama3.2",
                        messages=messages,
                        tools=local_tools
                    )
                    
                    message = response.choices[0].message
                    messages.append(message)
                    
                    if message.tool_calls:
                        for tool_call in message.tool_calls:
                            print(f"🛠️  Agent Action: Executing '{tool_call.function.name}'...")
                            args = json.loads(tool_call.function.arguments)
                            
                            result = await session.call_tool(tool_call.function.name, arguments=args)
                            
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": tool_call.function.name,
                                "content": result.content[0].text
                            })
                        # Continue the inner loop so the AI can reason about the tool result
                        continue 
                    else:
                        # No more tool calls? Print the final answer and wait for next user input
                        print(f"\n🤖 AI: {message.content}")
                        break

if __name__ == "__main__":
    asyncio.run(run_persistent_agent())
    