import os
import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_function import available_functions, call_function
from prompts import system_prompt


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="A prompt from the user to AI")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    client = genai.Client(api_key=api_key)

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt, temperature=0
            ),
        )
        if not response.usage_metadata:
            raise RuntimeError("Gemini API response appears to be malformed")

        if response.candidates is not None:
            for item in response.candidates:
                if item.content is not None:
                    messages.append(item.content)

        if args.verbose:
            print("User prompt:", args.user_prompt)
            print("Prompt tokens:",response.usage_metadata.prompt_token_count)
            print("Response tokens:",response.usage_metadata.candidates_token_count)

        if response.function_calls is not None:
            function_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if function_call_result is None:
                    raise Exception('Error in running the function')

                if function_call_result.parts is None:
                    raise Exception("Error in running the function")

                if function_call_result.parts[0].function_response is None:
                    raise Exception("Error in running the function")

                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Error in running the function")

                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

            messages.append(types.Content(role="user", parts=function_results))
        else:
            print("Response:")
            print(response.text)
            break

if __name__ == "__main__":
    main()