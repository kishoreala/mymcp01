# client.py
import asyncio
from fastmcp import Client

async def main():
    async with Client("http://localhost:8000/mcp") as client:
        tools = await client.list_tools()
        print("\n🔧 Available Tools:")
        for tool in tools:
            print(f"- {tool.name}")

        tool_name = input("\n✏️ Enter tool name to call: ").strip()

        # Dynamically ask for inputs
        inputs = {}
        while True:
            field = input("Enter input field name (or press Enter to finish): ").strip()
            if not field:
                break
            value = input(f"Value for {field}: ").strip()
            inputs[field] = value

        print("\n📡 Calling the tool...")
        response = await client.call_tool(tool_name, inputs)

        print("\n📦 Full Response:")
        print(response.data)

if __name__ == "__main__":
    asyncio.run(main())
