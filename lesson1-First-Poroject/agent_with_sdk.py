import truststore
truststore.inject_into_ssl()

from dotenv import load_dotenv
import anthropic
from anthropic import beta_tool
from tools import calculator, percentage, power

load_dotenv()

# Part 1: the client (reads the API key from the environment by itself)
client = anthropic.Anthropic()

SYSTEM_PROMPT = (
    "You are a math assistant. "
    "Always use the provided tools for calculations; never calculate in your head. "
    "Answer in the user's language."
)

# Part 2: turn our plain functions into tools (the JSON description is generated)
TOOLS = [beta_tool(calculator), beta_tool(percentage), beta_tool(power)]


# Part 3: the agent - the SDK runs the loop for us
def run_agent(question):
    runner = client.beta.messages.tool_runner(
        model="claude-opus-5-5",
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        messages=[{"role": "user", "content": question}],
    )

    for message in runner:  # one iteration per model response
        for block in message.content:
            if block.type == "tool_use":
                print(f"  [tool] {block.name}({block.input})")

    return "".join(b.text for b in message.content if b.type == "text")


# Part 4: chat with the user (same as version A)
if __name__ == "__main__":
    while True:
        question = input("\nQuestion (empty Enter to quit): ")
        if not question:
            break
        print("Answer:", run_agent(question))
