import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions, call_function
from prompts import system_prompt

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    for _ in range(20):
        # call the model, handle responses, etc.
        response = client.chat.completions.create(
            model="openai/gpt-5.4-mini",
            messages=messages,
            tools=available_functions,
            temperature=0,
        )

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            if response.usage:
                print(f"Prompt tokens: {response.usage.prompt_tokens}")
                print(f"Response tokens: {response.usage.completion_tokens}")
            else:
                print("Usage information was not returned by the API.")

        message = response.choices[0].message
        messages.append(message)
        if message.tool_calls:
            for tool_call in message.tool_calls:
                result_message = call_function(tool_call, verbose=args.verbose)
                messages.append(result_message)
                if not result_message.get("content"):
                    raise ValueError(f"Empty result from {tool_call.function.name}")
                if args.verbose:
                    print(f"-> {result_message['content']}")
        else:
            print("Final response:")
            print(message.content)
            return

    print("Agent reached 20 iterations without a final response.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
