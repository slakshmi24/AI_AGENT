import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_agent():
    # 1. Define how to connect to our local server
    # This assumes both files are in the same directory
    server_params = StdioServerParameters(
        command="python", 
        args=["server.py"]
    )
    
    # 2. Connect to the server's standard input/output streams
    async with stdio_client(server_params) as (read_stream, write_stream):
        
        # 3. Open a communication session 
        async with ClientSession(read_stream, write_stream) as session:
            
            # 4. Initialize the connection (Capability negotiation)
            await session.initialize()
            
            # 5. Fetch available tools from the server
            # In a full app, you pass these tool schemas directly to Claude or GPT-4
            tools_response = await session.list_tools()
            print(f"Discovered tools: {[t.name for t in tools_response.tools]}\n")
            
            # 6. Simulate the LLM deciding to use the tool
            # (Normally, the LLM outputs a JSON payload with these arguments)
            print("LLM requested to run: fetch_pr_details...")
            
            result = await session.call_tool(
                "fetch_pr_details", 
                arguments={
                    "repo": "AdarshInturi0425/Intelligent-PR-Assistant", 
                    "pr_number": 12
                }
            )
            
            # 7. Output the result synthesized by the server
            print(f"Tool Output:\n{result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(run_agent())