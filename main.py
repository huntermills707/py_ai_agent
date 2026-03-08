import argparse
import os
from dotenv import load_dotenv

from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise(FileNotFoundError)

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

def main():
    args = parser.parse_args()
    model = "gemini-2.5-flash"
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    for _ in range(20):
        try:
            final_response = gen_con(client, model, messages, args.verbose)
            if final_response:
                print(f"Final response:\n {final_response}")
                return
        except Exception as e:
            print(f"Error in generate_content: {e}")

    print(f"Maximum iterations (20) reached")

    sys.exit(1)

def gen_con(client, model, messages, verbose):
    contents = messages
    config = types.GenerateContentConfig(tools=[available_functions],
                                         system_instruction=system_prompt)

    resp = client.models.generate_content(model=model,
                                          contents=contents,
                                          config=config)

    usage = resp.usage_metadata

    if usage is None:
        raise(RuntimeError)

    if verbose:
        print(f"User prompt: {contents}")
        print(f"Prompt tokens: {usage.prompt_token_count}")
        print(f"Response tokens: {usage.candidates_token_count}")

    if resp.candidates:
        for candidate in resp.candidates:
            if candidate.content:
                messages.append(candidate.content)

    if not resp.function_calls:
        return resp.text

    results = []
    for function_call in resp.function_calls:
        result = call_function(function_call, verbose)
        if (not result.parts or 
            not result.parts[0].function_response or
            not result.parts[0].function_response.response):
            raise RuntimeError(f"Empty function response for {function_call.name}")

        print(f"Calling function: {function_call.name}({function_call.args})")

        results.append(result.parts[0])
        if verbose:
            print(f"-> {result.parts[0].function_response.response}")

    messages.append(types.Content(role="user", parts=results))

if __name__ == "__main__":
    main()
