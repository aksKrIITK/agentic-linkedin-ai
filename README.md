# Agentic LinkedIn AI

A production-grade agentic system for automated LinkedIn connection requests using LangGraph, FastAPI, and modern AI agents.

## 🏗️ Architecture

This system uses a multi-agent architecture where specialized agents handle different aspects of the connection request workflow:

- **Orchestrator Agent**: Controls the entire workflow using LangGraph state machine
- **Target Discovery Agent**: Finds LinkedIn profiles based on company + designation
- **Profile Enrichment Agent**: Extracts first name & metadata from profiles
- **Note Generation Agent**: Generates personalized connection notes using LLM
- **Policy & Risk Agent**: Ensures ToS compliance + rate limits
- **Connection Sender Agent**: Sends requests (API / Human approval)
- **Memory Agent**: Avoids duplicate requests
- **Audit Agent**: Logs everything for compliance

## 🚀 Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **Agent Framework**: LangGraph
- **LLM**: OpenAI / Azure OpenAI
- **Database**: PostgreSQL
- **Cache**: Redis
- **Queue**: Celery (optional)
- **Auth**: OAuth2 / JWT
- **Infra**: Docker + Kubernetes

## 📁 Project Structure

```
agentic-linkedin-ai/
├── app/
│   ├── main.py                     # FastAPI entry point
│   ├── api/                        # API Layer
│   │   └── v1/
│   │       ├── campaign_controller.py
│   │       ├── agent_controller.py
│   │       └── health_controller.py
│   ├── agents/                     # Core Agentic System
│   │   ├── orchestrator/
│   │   │   ├── orchestrator_agent.py
│   │   │   └── state_machine.py    # LangGraph flow
│   │   ├── discovery/
│   │   ├── enrichment/
│   │   ├── note_generation/
│   │   ├── policy/
│   │   ├── sender/
│   │   ├── memory/
│   │   └── audit/
│   ├── domain/                     # Business Models
│   ├── services/                   # Core Services
│   ├── prompts/                    # Prompt Engineering
│   ├── repositories/               # DB Access Layer
│   ├── workers/                    # Async Background Jobs
│   ├── config/                     # Configuration
│   ├── utils/                      # Utilities
│   └── exceptions/                 # Custom Exceptions
├── migrations/                     # DB migrations
├── tests/                          # Tests
├── docker/                         # Docker files
└── k8s/                            # Kubernetes manifests
```

## 🛠️ Setup

### Prerequisites

- Python 3.11+
- PostgreSQL
- Redis
- OpenAI API key (or Azure OpenAI)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd agentic-linkedin-ai
   ```

2. **Install dependencies**
   ```bash
   pip install poetry
   poetry install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run database migrations**
   ```bash
   # TODO: Add migration commands
   ```

5. **Start services with Docker Compose**
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```

## 🚦 Usage

### Start the API

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Health Check
```bash
GET /api/v1/health
```

#### Create Campaign
```bash
POST /api/v1/campaigns
{
  "name": "Tech Companies Outreach",
  "company_name": "Microsoft",
  "designation": "Software Engineer",
  "max_connections": 100,
  "notes_per_day": 20
}
```

#### Process Campaign
```bash
POST /api/v1/agents/process/{campaign_id}
```

#### List Campaigns
```bash
GET /api/v1/campaigns
```

## 🔧 Configuration

Key configuration options in `.env`:

- `LINKEDIN_HUMAN_IN_LOOP`: Enable human approval for connection requests
- `LINKEDIN_RATE_LIMIT_PER_HOUR`: Hourly rate limit
- `LINKEDIN_RATE_LIMIT_PER_DAY`: Daily rate limit
- `OPENAI_API_KEY`: Your OpenAI API key
- `LLM_MODEL`: LLM model to use (default: gpt-4)

## 🧪 Testing

```bash
pytest
```

## 🐳 Docker

Build and run with Docker Compose:

```bash
docker-compose -f docker/docker-compose.yml up --build
```

## ☸️ Kubernetes

Deploy to Kubernetes:

```bash
kubectl apply -f k8s/
```

## 📝 Development

### Code Style

- **Formatter**: Black
- **Linter**: Ruff
- **Type Checking**: mypy

```bash
black app/
ruff check app/
mypy app/
```

## 🔒 Security

- All secrets should be stored in environment variables or Kubernetes secrets
- Use strong `SECRET_KEY` in production
- Enable `LINKEDIN_HUMAN_IN_LOOP` for production use
- Implement proper authentication/authorization

## 📊 Monitoring

- Health checks: `/api/v1/health`
- Audit logs: All operations are logged via Audit Agent
- Rate limiting: Enforced via Rate Limit Service

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Add tests
4. Submit a pull request

## 📄 License

[Your License Here]

## ⚠️ Disclaimer

This tool is for educational purposes. Ensure compliance with LinkedIn's Terms of Service and applicable laws. Use responsibly and ethically.
