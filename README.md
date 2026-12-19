
# Autonomous Lead Enrichment Agent

An AI-powered autonomous lead enrichment system that researches company websites, discovers relevant pages, extracts business intelligence, and generates structured company profiles using LangGraph and Google Gemini.

## Features

- **Autonomous Website Crawling:** Uses Playwright to browse company websites and discover relevant pages.
- **JavaScript Rendering:** Supports JavaScript-rendered website content through Chromium.
- **Intelligent Content Extraction:** Uses Trafilatura to extract clean, readable website content.
- **LLM-Powered Intelligence:** Uses Google Gemini to generate structured company insights.
- **Structured Output:** Pydantic validates company overviews, target audiences, public contact emails, and leadership details.
- **Confidence Scoring:** Assigns a confidence score between 0.0 and 1.0.
- **Source Tracking:** Stores the URLs used to generate each company profile.
- **Cost Tracking:** Estimates token usage and API costs per company.
- **Error Handling:** Handles failed websites and extraction errors without stopping the entire batch.
- **Resumable Execution:** Saves results and skips companies that have already completed successfully.

## Tech Stack

- Python 3.11
- LangGraph
- LangChain
- Google Gemini API
- Playwright
- BeautifulSoup
- Trafilatura
- Pydantic
- Pytest

## Project Architecture

```text
ai-lead-enrichment-agent/
│
├── app/
│   ├── agents/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   └── state.py
│   │
│   ├── intelligence/
│   │   ├── llm.py
│   │   ├── prompts.py
│   │   └── schemas.py
│   │
│   ├── scraper/
│   │   ├── browser.py
│   │   ├── crawler.py
│   │   └── extractor.py
│   │
│   ├── utils/
│   │   ├── config.py
│   │   ├── cost_tracker.py
│   │   └── logger.py
│   │
│   ├── main.py
│   └── pipeline.py
│
├── output/
│   └── output.json
│
├── tests/
├── logs/
├── .env.example
├── requirements.txt
└── README.md
```

## Workflow

The application uses a LangGraph workflow consisting of three main nodes:

1. **Crawl Node:** Opens the company's homepage and discovers relevant internal pages.
2. **Extraction Node:** Extracts clean website content and combines information from discovered pages.
3. **Intelligence Node:** Sends the collected content to Gemini and generates structured company intelligence.

The graph uses conditional transitions to stop processing when crawling or content extraction fails.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-lead-enrichment-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Chromium

```bash
playwright install chromium
```

### 5. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.6-flash
BROWSER_HEADLESS=true
BROWSER_TIMEOUT=30000
MAX_PAGES_PER_DOMAIN=6
MAX_CONTENT_LENGTH=20000
```

Never commit your actual API key.

## Running the Agent

Run:

```bash
python -m app.main
```

The application processes the configured company domains and saves the results in:

```text
output/output.json
```

The current assignment test domains are:

- postman.com
- supabase.com
- vapi.ai

## Output Structure

Each company profile contains:

| Field | Description |
|---|---|
| domain | Company domain |
| company_overview | Two-sentence company description |
| target_audience | Identified target customers |
| contact_points | Public generic email addresses |
| leadership | Discovered leadership information |
| confidence_score | Confidence between 0.0 and 1.0 |
| sources | URLs used for research |
| status | Processing status |
| error | Error information, if applicable |

The output JSON also includes token usage and estimated API costs.

## Cost Tracking

The application tracks:

- Input tokens
- Output tokens
- Total tokens
- Estimated API cost per company
- Overall estimated API cost

Cost estimates use configurable pricing assumptions in `app/utils/cost_tracker.py`. They are estimates, not verified billing records.

## Testing

Run the complete test suite:

```bash
pytest -v
```

Tests cover:

- Pydantic schema validation
- Email and LinkedIn URL validation
- Cost tracking calculations
- Website crawler behavior
- Pipeline error handling

## Error Handling

The application is designed to handle:

- Website timeouts
- Unavailable pages
- Empty website content
- LLM extraction failures
- Invalid structured responses

A failed company does not prevent the remaining companies from being processed.

## Limitations

- Results depend on publicly accessible website content.
- Some websites may block automated crawling.
- Leadership and contact details may not be available on crawled pages.
- LinkedIn profile discovery is limited to information available in the collected website content.
- Confidence scores are model-generated estimates, not independently verified probabilities.

## Author

Deepanshu Kumar

AI/ML Engineer | Data Science
