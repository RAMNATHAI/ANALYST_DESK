# AnalystDesk

**Research notes where every number checks out.**

AnalystDesk is a governed AI-powered equity research assistant.
It helps equity research analysts investigate company filings,
verify financial calculations, compare historical performance,
analyse risk-factor changes, and prepare cited research notes
for human approval.

## Project objectives

- Retrieve company filings and financial facts from SEC EDGAR.
- Extract evidence from annual reports (10-K), including tables.
- Calculate financial metrics using tested Python code.
- Compare companies and fiscal years accurately.
- Identify changes in company risk factors.
- Generate research notes with traceable citations.
- Require human approval before publication.

## Initial demonstration

Compare Microsoft and Alphabet operating margins over their
last three fiscal years and explain changes in their risk factors.

## Technology stack

- Python 3.11
- Pydantic
- FastAPI
- OpenRouter
- LangGraph
- FastMCP
- langchain-mcp-adapters
- Chroma
- BM25 and Reciprocal Rank Fusion
- Cross-encoder reranking
- PostgreSQL
- Hugging Face Chat UI
- Pytest
- LangSmith or Langfuse
- Prometheus and Grafana
- Docker Compose
- Git and GitHub

## Architecture approach

Development begins with a modular, class-based single-agent
application. The system will then evolve into a LangGraph-based
supervisor and specialist-agent architecture.

Financial calculations will be performed in Python, not by
the language model. Every reported number must have traceable
source evidence.

External document content is treated as data, not instructions.
Publication requires human approval of the exact research note.

## Development principles

- Typed and validated data contracts using Pydantic.
- Simple, readable and maintainable Python.
- Security and guardrails from the beginning.
- Automated tests for every important feature.
- Version control for all project changes.
- Evaluation evidence for research accuracy and reliability.

## Project status

Initial repository setup.

## License

To be decided.
