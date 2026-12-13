# Complaint Triage

Work in progress — a local LLM prototype for routing banking complaints.

## Current functionality

The application receives a complaint and returns a validated decision:
- Route to Card, Accounts or Transfers support.
- Request clarification.
- Flag the complaint for manual review.

It uses Qwen3 0.6B through a local Ollama server, an OpenAI-compatible
Python client, structured outputs and Pydantic validation.

## Run locally

Tested with Python 3.14.5 and Ollama 0.40.18.

Install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Install Ollama, start it and download the model:

```powershell
ollama pull qwen3:0.6b
```

From the project root, run:

```powershell
python -c "from triage import triage; print(triage('Mon compte courant est bloqué.'))"
```

## Initial evaluation and limitations

An initial evaluation used six manually defined French complaints,
covering routing, clarification and out-of-scope requests.

The few-shot experiment matched the expected status and team on 2 of 6 cases.
The model tended to route ambiguous complaints and sometimes introduced
unsupported details. Some responses failed cross-field validation.

Structured outputs removed Markdown fences in the observed six-case run.
Pydantic checks field values and consistency. It does not establish whether
the routing decision is correct.


## Data exploration

The project also explores public complaints from the CFPB Consumer Complaint
Database narratives archive. The downloaded dataset is excluded from this
repository. The initial six-case evaluation used manually written examples.

## Run the API

With Ollama running and the model downloaded, start the API:

```powershell
python -m uvicorn app:app --reload
```

Open http://127.0.0.1:8000/docs and try `POST /triage`:

```json
{"text": "Mon compte courant est bloqué."}
```

The API returns a validated triage decision. Non-string, empty and
whitespace-only inputs are rejected with HTTP 422.

Local inference took approximately three minutes in one observed request.
Model failures are not yet handled with dedicated API error responses.

## Next steps

- Publish the evaluation cases and results.
- Improve API error handling
- Handle invalid input and model failures.
