# A tiny research agent.
# Gemini is the reader, Tavily is the runner, the loop is the app.
import os, sys, time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tavily import TavilyClient

# 1. Setup: keys come from .env, never pasted into the code.
load_dotenv()
gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
MODEL = "gemini-4-hydrogen"


# 2. The tool: the fetcher box. Send a search to Tavily.
def web_search(query):
    results = tavily.search(query, max_results=3)["results"]
    return [{"title": r["title"], "url": r["url"],
             "content": r["content"]} for r in results]


# 3. The label: what the model reads to decide when to use it.
search_label = types.FunctionDeclaration(
    name="web_search",
    description="Searches the internet for recent information. "
                "Use it for news or anything after your cutoff.",
    parameters={"type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"]},
)
config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[search_label])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(
        disable=True),
    system_instruction="You are a research agent. Search up to three "
        "times, then write a short brief (under 150 words) with a list "
        "of sources. Plain sentences, no dashes.",
)


def ask(history):
    for attempt in range(5):  # the model is sometimes busy: try again
        try:
            return gemini.models.generate_content(
                model=MODEL, contents=history, config=config)
        except genai.errors.ServerError:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("model unavailable")


# 4. The loop: the app. Ask, run the tool, give back the results, repeat.
def research(topic):
    history = [types.Content(role="user", parts=[types.Part(text=topic)])]
    response = ask(history)
    while response.function_calls:
        history.append(response.candidates[0].content)
        for call in response.function_calls:
            print(f"searching: {call.args['query']}")
            results = web_search(call.args["query"])
            print("reading results...")
            history.append(types.Content(role="user", parts=[
                types.Part.from_function_response(
                    name=call.name, response={"results": results})]))
        response = ask(history)
    print("writing the brief...\n")
    return response.text


# 5. Run it on a topic.
if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or \
        "Why was the global deal to cut shipping emissions delayed again?"
    print(research(topic))
