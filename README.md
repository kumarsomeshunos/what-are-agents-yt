# A tiny AI research agent (Gemini + Tavily)

The code from the video **"AI Agents, Simply Explained (Then We Build One in Python)"**: https://youtu.be/8v4xubC75_s

Give it a topic. It searches the web, reads the results, decides whether it needs more, searches again if so, and then writes a short brief with sources. You can watch it go round the loop in your terminal.

The whole idea of the video in one line: **an AI agent is a language model that can use tools, running in a loop until the job is done.**

| Piece in the video | Piece in the code |
|---|---|
| The reader (the LLM) | Gemini, called in `ask()` |
| The runner / fetcher box (an API) | Tavily, called in `web_search()` |
| The sticky note label (the tool) | `search_label`, a name plus a description |
| The messenger (the app) and the loop | `research()`, the `while response.function_calls:` loop |

## What you need

- Python 3.10 or newer
- A free Gemini API key: https://aistudio.google.com/apikey
- A free Tavily API key: https://app.tavily.com

## Setup

```bash
git clone https://github.com/kumarsomeshunos/what-are-agents-yt.git
cd what-are-agents-yt
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and paste your two keys after the `=` signs. Never paste keys into the code, and never commit `.env` (it is already in `.gitignore`).

## Run it

```bash
python research_agent.py
```

That runs the topic from the video. Pass your own topic like this:

```bash
python research_agent.py "What changed in the EU AI Act this year?"
```

You will see something like:

```
searching: global deal to cut shipping emissions delayed
reading results...
searching: IMO shipping emissions deal delayed October 2027
reading results...
writing the brief...
```

followed by the brief. A full example is in `examples/sample_run.txt`.

### Run it with Docker instead (optional)

```bash
docker build -t research-agent .
docker run --rm --env-file .env -v "$PWD":/agent research-agent python research_agent.py
```

## How it works, step by step

1. **Setup.** Load the keys from `.env` and create the Gemini and Tavily clients.
2. **The tool.** `web_search(query)` sends the query to Tavily and returns the top 3 results (title, url, page text).
3. **The label.** `search_label` tells the model the tool's name, what it does and what input it takes. The model reads this description to decide when to use it, so the wording matters.
4. **The loop.** Send the question plus the labels to the model. If the model replies with a function call ("please search for X"), the app runs the search, sends the results back as more text, and asks again. When the model replies with normal text instead, that is the answer.
5. **Run it** on a topic and print each step.

Automatic function calling is switched off on purpose so you can see every tool call. Gemini also has Google Search built in, but it is not used here for the same reason: the point is to see the loop.

## Common problems

- **`KeyError: 'GEMINI_API_KEY'`**: the `.env` file is missing or the key name is misspelled.
- **Model not found**: model names change over time. Change `MODEL` near the top of `research_agent.py` to a current Gemini model from https://ai.google.dev/gemini-api/docs/models
- **Server busy errors**: `ask()` already retries 5 times with a growing wait. Try again in a minute if it still fails.

## Next

Plugging lots of tools into an app by hand gets messy fast. The standard way to do it is MCP, which is the next video.

## License

MIT
