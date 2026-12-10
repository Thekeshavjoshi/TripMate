# TripMate — AI-Powered Agentic Travel Assistant

TripMate is an AI-powered travel assistant that dynamically selects tools to answer destination-related questions. It combines Retrieval-Augmented Generation (RAG) with a weather tool to provide relevant travel information.

The application uses an LLM-powered agent to decide which tools are required, execute them, and synthesize their results into a natural-language response.

## Features

- **Dynamic tool selection:** The agent decides which tools are relevant to a user's request.
- **Destination guide RAG:** Retrieves relevant information from the provided destination knowledge base.
- **Weather information:** Provides simulated weather information for supported destinations.
- **Multi-tool orchestration:** Combines destination guide and weather results when a question requires both.
- **Input validation:** Handles empty and incomplete requests.
- **Error handling:** Handles unsupported destinations and tool execution failures.
- **Structured logging:** Records agent requests, tool calls, tool results, and errors.
- **Automated testing:** Includes unit and agent-level tests using pytest.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Agent framework | LangChain |
| LLM provider | Groq |
| LLM model | openai/gpt-oss-120b |
| Embedding model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector store | FAISS |
| Weather source | Mock weather data |
| Testing | pytest |
| Configuration | python-dotenv |
| Version control | Git |

## Architecture Overview

TripMate follows a modular agent-based architecture.

```mermaid
flowchart TD
    A[User Query] --> B[TripMate Agent]
    B --> C[Groq LLM]
    C --> D{Tool Selection}

    D -->|Destination Information| E[Destination Guide Tool]
    D -->|Weather Information| F[Weather Tool]
    D -->|Both Required| E
    D -->|Both Required| F

    E --> G[Sentence Transformers]
    G --> H[FAISS Vector Store]
    H --> I[Retrieved Guide Sections]

    F --> J[Mock Weather Dataset]

    I --> K[Agent Response Synthesis]
    J --> K
    C --> K

    K --> L[Final Response]
```

### Request Flow

1. The user submits a natural-language travel question.
2. The agent analyzes the request using the Groq LLM.
3. The agent dynamically selects the appropriate tool or tools.
4. The destination guide tool retrieves relevant knowledge-base sections using embeddings and FAISS similarity search.
5. The weather tool returns simulated weather information when required.
6. The agent combines the available tool results and generates a response.
7. Structured logs capture the execution flow.

## Project Structure

```text
tripmate/
│
├── agent/
│   └── graph.py
│
├── tools/
│   ├── destination_rag.py
│   └── weather.py
│
├── data/
│   ├── tokyo.txt
│   ├── bangkok.txt
│   ├── barcelona.txt
│   ├── reykjavik.txt
│   └── README.txt
│
├── tests/
│   ├── test_agent.py
│   ├── test_destination_rag.py
│   └── test_weather.py
│
├── logs/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Available Tools

The agent has access to two tools.

### 1. Destination Guide Tool

**Tool schema:**

```python
destination_guide_tool(query: str) -> list[str]
```

**Purpose:**

Searches the provided destination knowledge base for relevant travel information.

Supported topics include:
- Visa and entry information
- Best time to visit
- Local customs
- Packing tips
- Safety and health

**Implementation:**

- Destination files are loaded from the `data/` directory.
- Information is divided into logical sections.
- Sentence Transformers generates embeddings.
- FAISS performs similarity-based retrieval.
- The tool returns the most relevant sections.

### 2. Weather Tool

**Tool schema:**

```python
weather_tool(city: str, date_or_month: str) -> dict
```

**Purpose:**

Returns simulated weather information for a supported destination and requested date or month.

**Supported destinations:**
- Tokyo
- Bangkok
- Barcelona
- Reykjavik

**Example response:**

```python
{
    "city": "Tokyo",
    "date_or_month": "December",
    "forecast": "Mock forecast: Seasonal conditions vary. Check local weather before travelling.",
    "source": "mock"
}
```

**Note:** Weather information is simulated, not a live forecast.

## Setup and Installation

### Prerequisites

- Python 3.10 or higher
- Git
- Groq API key

### 1. Clone the repository

```bash
git clone <https://github.com/Thekeshavjoshi/TripMate.git>
cd tripmate
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your `.env` file using the example:

```powershell
Copy-Item .env.example .env
```

Add your Groq API key to `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Do not commit `.env` or expose your API key publicly.

### 5. Run the application

```bash
python main.py
```

To exit the application:

```text
exit
```

## Example Queries and Expected Agent Behaviour

### Example 1: Single-tool query

**User:**

"What should I pack for Tokyo?"

**Agent behaviour:**

- Selects the destination guide tool.
- Retrieves relevant Tokyo packing information.
- Generates a response using retrieved information.

### Example 2: Weather query

**User:**

"What is the weather forecast for Tokyo in December?"

**Agent behaviour:**

- Selects the weather tool.
- Retrieves simulated weather information.
- Clearly identifies the forecast as mock data.

### Example 3: Multi-tool query

**User:**

"I am travelling to Tokyo in December. What should I pack, and what weather conditions should I prepare for?"

**Agent behaviour:**

- Selects the destination guide tool for packing information.
- Selects the weather tool for simulated weather information.
- Combines both results into one response.

### Example 4: Out-of-scope query

**User:**

"Can you book a flight from Indore to Tokyo?"

**Agent behaviour:**

- Recognizes that flight booking is outside its capabilities.
- Does not invoke destination or weather tools.
- Politely explains the limitation.

## Design Decisions

### Agent Framework

LangChain's `create_agent` is used to build an LLM-powered agent that dynamically selects tools based on the user's request.

### RAG Implementation

FAISS with normalized Sentence Transformer embeddings is used for semantic similarity search. The knowledge base is kept separate from the agent logic to support future expansion.

### Weather Implementation

A mock weather dataset is used instead of a live weather API. This keeps the assessment implementation simple and avoids external weather API dependencies.

### Error Handling

- Empty user queries are rejected.
- Missing weather date information triggers clarification.
- Unsupported weather destinations return an unavailable response.
- Unexpected tool failures are logged and propagated.
- Out-of-scope requests are politely rejected.

### Logging

Structured JSON logs capture:
- Agent request events
- Tool names and arguments
- Tool execution results
- Tool failures and exceptions
- Agent execution completion

## Testing

The project uses pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Weather tool functionality and input validation.
- Destination RAG retrieval and empty-query validation.
- Agent single-tool execution.
- Multi-tool integration.
- Empty user input.
- Weather tool failure handling.
- Out-of-scope requests.
- Missing weather date clarification.

**Current test status:** 14 tests passing.

## Limitations

- Weather information is simulated and does not represent real-time conditions.
- Destination information is limited to the supplied four-city knowledge base.
- The application does not support flight or hotel bookings.
- Retrieval quality depends on the available destination data and embedding model.
- The application requires a working Groq API connection for agent responses.

## Future Improvements and Scalability

The current implementation is designed as a modular foundation that can be extended.

**Knowledge Base Expansion**
- Add more destination documents without changing the agent's core logic.
- Introduce metadata filtering by city and topic.
- Consider a scalable vector database for larger knowledge bases.

**Reducing LLM Costs**
- Cache repeated retrieval results.
- Avoid unnecessary tool calls.
- Use smaller models for simpler classification tasks where appropriate.

**Improving Tool Selection Latency**
- Optimize tool descriptions and schemas.
- Reduce unnecessary LLM calls.
- Introduce caching and efficient orchestration as the number of tools grows.

**Reliability**
- Add more integration and failure-recovery tests.
- Introduce retrieval evaluation and confidence thresholds.
- Integrate a live weather API when required.

## Author

Keshav Joshi

AI/ML Engineer | Generative AI | RAG | Agentic AI
