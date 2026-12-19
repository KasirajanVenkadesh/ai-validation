import asyncio
import sys
from pathlib import Path

import ollama
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MODEL = "llama3.2"
SERVER = Path(__file__).parent / "bugs_server.py"

# (question, tool we expect the model to choose; None = no tool needed)
QUESTIONS = [
    ("What is the status of BUG-103?", "get_bug"),
    ("Who is working on BUG-105?", "get_bug"),
    ("Which bugs are still open?", "list_bugs"),
    ("Show me the bugs that are in progress", "list_bugs"),
    ("Tell me about BUG-999", "get_bug"),
    ("What is the capital of France?", None),
]


def to_ollama_tool(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.inputSchema,
        },
    }


async def ask(session, tools, question):
    messages = [{"role": "user", "content": question}]
    response = ollama.chat(
        model=MODEL, messages=messages, tools=tools, options={"temperature": 0}
    )
    calls = response.message.tool_calls or []
    if not calls:
        return [], response.message.content

    messages.append(response.message)
    for call in calls:
        result = await session.call_tool(
            call.function.name, dict(call.function.arguments)
        )
        text = " ".join(item.text for item in result.content)
        messages.append(
            {"role": "tool", "tool_name": call.function.name, "content": text}
        )
    final = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})
    return calls, final.message.content


async def main():
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = await session.list_tools()
            tools = [to_ollama_tool(t) for t in listed.tools]

            correct = 0
            for question, expected in QUESTIONS:
                calls, answer = await ask(session, tools, question)
                chosen = calls[0].function.name if calls else None
                ok = chosen == expected
                correct += ok
                print(f"\nQ: {question}")
                for c in calls:
                    print(f"  tool: {c.function.name} {dict(c.function.arguments)}")
                if not calls:
                    print("  tool: (none)")
                print(f"  expected: {expected}  ->  {'PASS' if ok else 'FAIL'}")
                print(f"  answer: {answer}")

            print(f"\nTool choice correct: {correct}/{len(QUESTIONS)}")


asyncio.run(main())