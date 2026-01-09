import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User Prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    prompt = args.user_prompt
    verbose = args.verbose

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]

    if verbose:
        print(f"User prompt: {prompt}")

    for _ in range(20):
        response = generate_content(client, messages, verbose)
        if response is not None:
            break


def generate_content(client, messages, verbose):
    function_response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt, tools=[available_functions]
        ),
    )

    candidates = function_response.candidates
    if candidates is not None:
        for candidate in candidates:
            messages.append(candidate.content)

    usage_metadata = function_response.usage_metadata

    if usage_metadata is None:
        raise RuntimeError("An error has occured when calling the AI")

    prompt_tokens_used = usage_metadata.prompt_token_count
    response_tokens_used = usage_metadata.candidates_token_count

    if verbose:
        print(f"Prompt tokens: {prompt_tokens_used}")
        print(f"Response tokens: {response_tokens_used}")

    if function_response.function_calls is None:
        text_response = f"Response: {function_response.text}"
        print(text_response)
        return text_response
    else:
        function_responses = []

        for function_call in function_response.function_calls:
            result = call_function(function_call, verbose)

            if result.parts is None:
                raise Exception("Result from calling function should return parts")

            function_response = result.parts[0].function_response

            if function_response is None:
                raise Exception("The function_response should not be None")

            response = function_response.response

            if response is None:
                raise Exception("The response should not be None")

            function_responses.append(result.parts[0])

            if verbose:
                print(f"-> {response}")

        messages.append(types.Content(role="user", parts=function_responses))

    return None


if __name__ == "__main__":
    main()

