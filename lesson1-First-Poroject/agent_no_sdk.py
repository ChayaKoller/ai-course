import truststore
truststore.inject_into_ssl()

import os
import json
import requests
from dotenv import load_dotenv
from tools import calculator, percentage, power

load_dotenv()

API_URL = "https://api.anthropic.com/v1/messages"
HEADERS = {
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
    "anthropic-version": "2026-10-21",
    "content-type": "application/json",
}

SYSTEM_PROMPT = (
    "You are a math assistant. "
    "Always use the provided tools for calculations; never calculate in your head. "
    "Answer in the user's language."
)

# The "menu" of tools we show the model. Written by hand, in JSON Schema.
TOOLS = [
    {
        "name": "calculator",
        "description": "Basic arithmetic on two numbers: add, subtract, multiply or divide.",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "First number"},
                "b": {"type": "number", "description": "Second number"},
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"],
                },
            },
            "required": ["a", "b", "operation"],
        },
    },
    {
        "name": "percentage",
        "description": "Calculate how much is `percent` percent of `total`.",
        "input_schema": {
            "type": "object",
            "properties": {
                "percent": {"type": "number", "description": "The percent, e.g. 20 for 20%"},
                "total": {"type": "number", "description": "The whole amount"},
            },
            "required": ["percent", "total"],
        },
    },
    {
        "name": "power",
        "description": "Raise `base` to the power of `exponent`.",
        "input_schema": {
            "type": "object",
            "properties": {
                "base": {"type": "number"},
                "exponent": {"type": "number"},
            },
            "required": ["base", "exponent"],
        },
    },
]

# Part 3: from the tool name the model sends back -> to the real Python function
TOOL_FUNCTIONS = {
    "calculator": calculator,
    "percentage": percentage,
    "power": power,
}


# Part 4: one request to the model
def call_model(messages):
    body = {
        "model": "claude-opus-5-5",
        "max_tokens": 16000,
        "system": SYSTEM_PROMPT,
        "tools": TOOLS,
        "messages": messages,
    }
    response = requests.post(API_URL, headers=HEADERS, json=body)
    if response.status_code != 200:
        raise Exception(response.text)
    return response.json()


# Part 5: the agent loop
def run_agent(question):
    messages = [{"role": "user", "content": question}]

    while True:
        data = call_model(messages)

        # Save the model's turn in the conversation history
        messages.append({"role": "assistant", "content": data["content"]})

        # No tool requested -> this is the final answer
        if data["stop_reason"] != "tool_use":
            return "".join(b["text"] for b in data["content"] if b["type"] == "text")

        # Run every tool the model asked for
        results = []
        for block in data["content"]:
            if block["type"] == "tool_use":
                function = TOOL_FUNCTIONS[block["name"]]
                result = function(**block["input"])
                print(f"  [tool] {block['name']}({block['input']}) = {result}")
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block["id"],
                    "content": str(result),
                })

        # Send the results back to the model, then loop again
        messages.append({"role": "user", "content": results})


# Part 6: chat with the user
if __name__ == "__main__":
    while True:
        question = input("\nQuestion (empty Enter to quit): ")
        if not question:
            break
        print("Answer:", run_agent(question))
