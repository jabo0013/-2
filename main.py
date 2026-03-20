#!/usr/bin/env python3
import os
import sys

# Python version check
if sys.version_info < (3, 9):
    print("Error: Python 3.9 or higher is required.")
    sys.exit(1)

# API key check
if not os.environ.get("ANTHROPIC_API_KEY"):
    print("Error: ANTHROPIC_API_KEY environment variable is not set.")
    print("Get your API key at https://console.anthropic.com/")
    print("Then run: export ANTHROPIC_API_KEY=sk-ant-...")
    sys.exit(1)

try:
    import anthropic
except ImportError:
    print("Error: anthropic package not installed.")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)

try:
    import readline  # noqa: F401 - enables arrow keys and history
except ImportError:
    pass

from assistant import Assistant


def notify_tool(name: str, detail: str):
    if detail:
        print(f"  [Tool: {name}({detail})]")
    else:
        print(f"  [Tool: {name}]")


def print_help():
    print("Commands:")
    print("  /clear    - Clear conversation history")
    print("  /history  - Show conversation turn count")
    print("  /quit     - Exit")
    print("  /help     - Show this help")


def main():
    print("Free Claude Code - powered by claude-haiku-4-5")
    print("Type /help for commands, Ctrl+C or /quit to exit.\n")

    try:
        assistant = Assistant(notify_tool=notify_tool)
    except anthropic.AuthenticationError:
        print("Error: Invalid API key.")
        sys.exit(1)

    while True:
        try:
            user_input = input("You: ").strip()
        except KeyboardInterrupt:
            print()
            continue
        except EOFError:
            print("\nGoodbye.")
            break

        if not user_input:
            continue

        if user_input.startswith("/"):
            cmd = user_input.lower().split()[0]
            if cmd in ("/quit", "/exit"):
                print("Goodbye.")
                break
            elif cmd == "/clear":
                assistant.clear()
                print("Conversation cleared.")
            elif cmd == "/history":
                turns = len(assistant.messages)
                print(f"Conversation: {turns} message(s)")
            elif cmd == "/help":
                print_help()
            else:
                print(f"Unknown command: {cmd}. Type /help for available commands.")
            continue

        try:
            response = assistant.chat(user_input)
            print(f"\nClaude: {response}\n")
        except anthropic.AuthenticationError:
            print("Error: Invalid API key.")
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n(interrupted)")


if __name__ == "__main__":
    main()
