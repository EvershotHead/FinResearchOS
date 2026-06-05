# Contributing

## Development Setup

1. Clone the repository
2. Install Python dependencies: `pip install -r requirements.txt`
3. Install Node dependencies: `cd frontend && npm install`
4. Copy `.env.example` to `.env`
5. Generate sample data: `python scripts/generate_all_sample_data.py`
6. Start backend: `cd backend && uvicorn app.main:app --reload`
7. Start frontend: `cd frontend && npm run dev`

## Code Style

### Backend (Python)
- Follow PEP 8
- Use type hints
- Use Pydantic models for data validation
- Write docstrings for public functions

### Frontend (TypeScript)
- Use TypeScript strictly
- Follow Next.js conventions
- Use Tailwind CSS for styling

## Adding a New Analytics Module

1. Create schemas in `app/schemas/<lab>.py`
2. Create services in `app/services/analytics/<lab>_*.py`
3. Create API router in `app/api/<lab>.py`
4. Register router in `app/main.py`
5. Create tests in `tests/test_<lab>_*.py`
6. Generate sample data in `scripts/generate_<lab>_sample_data.py`

## Adding a New Report Template

1. Create template in `app/services/reports/templates/`
2. Register template in report generator
3. Add API endpoint if needed

## Adding a New AI Tool

1. Create tool class in `app/services/ai/tools/`
2. Register in `app/services/ai/tools/registry.py`
3. Add tests in `tests/test_ai_tools.py`

## Adding a New Automation Job

1. Create job class in `app/services/automation/jobs/`
2. Register in task registry
3. Add tests in `tests/test_automation_jobs.py`

## Documentation Requirements

- Update README.md for new features
- Add docs/ for significant features
- Include code examples
- Update API reference

## Security Requirements

- Never commit API keys
- Use secret masking for sensitive data
- Validate all user inputs
- Use read-only SQL for AI tools

## Investment Advice Policy

This system is for research and education only. Never add features that:
- Recommend buying/selling securities
- Guarantee returns
- Provide investment advice

All analysis outputs must include risk disclaimers.
