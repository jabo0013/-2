import os
import time
import anthropic
from tools import dispatch

MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 4096

SYSTEM_PROMPT = """\
You are a coding assistant running in a terminal. You have access to tools that
let you read files, write files, run shell commands, and list directories.

When asked to create or modify code:
- Use list_files to explore the project structure
- Use read_file to understand existing code before modifying it
- Use write_file to create or update files
- Use run_command to test code, install packages, or run build steps
- Always verify your work by running the code after writing it

Be concise. Prefer showing results over lengthy explanation. When you encounter
errors in command output, diagnose and fix them autonomously.\
"""

TOOLS = [
    {
        "name": "read_file",
        "description": "Read the contents of a file at the given path.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path to read"}
            },
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Write content to a file, creating it if it does not exist.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path to write"},
                "content": {"type": "string", "description": "Content to write to the file"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "run_command",
        "description": "Execute a shell command and return its output.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to run"}
            },
            "required": ["command"],
        },
    },
    {
        "name": "list_files",
        "description": "List files and directories at a given path.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory path to list (defaults to '.')"}
            },
            "required": [],
        },
    },
]


class Assistant:
    def __init__(self, notify_tool=None):
        self.client = anthropic.Anthropic()
        self.messages: list[dict] = []
        self.notify_tool = notify_tool or (lambda name, detail: None)

    def clear(self):
        self.messages = []

    def chat(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})

        while True:
            try:
                response = self.client.messages.create(
                    model=MODEL,
                    max_tokens=MAX_TOKENS,
                    system=SYSTEM_PROMPT,
                    tools=TOOLS,
                    messages=self.messages,
                )
            except anthropic.RateLimitError:
                print("\n[Rate limited. Waiting 60 seconds...]")
                time.sleep(60)
                continue
            except anthropic.AuthenticationError:
                raise

            self.messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                texts = [b.text for b in response.content if hasattr(b, "text")]
                return "\n".join(texts)

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type != "tool_use":
                        continue
                    detail = ", ".join(f"{k}={v!r}" for k, v in block.input.items() if k != "content")
                    self.notify_tool(block.name, detail)
                    result = dispatch(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })
                self.messages.append({"role": "user", "content": tool_results})
            else:
                texts = [b.text for b in response.content if hasattr(b, "text")]
                return "\n".join(texts)
