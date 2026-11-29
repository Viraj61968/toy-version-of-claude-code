import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function

MAX_ITERATIONS = 20


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to the LLM")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable not set")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    for _ in range(MAX_ITERATIONS):
        done = generate_content(client, messages, args.verbose)
        if done:
            return

    print(f"Error: agent did not finish within {MAX_ITERATIONS} iterations.")
    sys.exit(1)


def generate_content(client: OpenAI, messages: list, verbose: bool) -> bool:
    """Run one model call. Returns True if the model gave a final response."""
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
    )
    if not response.usage:
        raise RuntimeError("API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage.prompt_tokens)
        print("Response tokens:", response.usage.completion_tokens)

    message = response.choices[0].message
    messages.append(message)  # assistant turn, including any tool_calls

    if not message.tool_calls:
        print("Final response:")
        print(message.content)
        return True

    for tool_call in message.tool_calls:
        result_message = call_function(tool_call, verbose)

        if not result_message.get("content"):
            raise RuntimeError(
                f"Empty result from function: {tool_call.function.name}"
            )

        if verbose:
            print(f"-> {result_message['content']}")

        messages.append(result_message)  # one tool message per tool call

    return False


if __name__ == "__main__":
    main()
