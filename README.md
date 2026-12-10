
<div align="center">

# AI-Powered Assignment Assistant

### Local AI Assistant | Document Intelligence | Knowledge Retrieval | Agent Architecture

![Status](https://img.shields.io/badge/Status-In_Development-orange?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![AI](https://img.shields.io/badge/AI-Local_LLM-6C63FF?style=for-the-badge)
![Architecture](https://img.shields.io/badge/Architecture-RAG-009688?style=for-the-badge)

A privacy-focused AI assistant designed to support document analysis, academic research and structured assignment workflows using locally hosted language models.

</div>

---

## Project Overview

AI-Powered Assignment Assistant is a personal software engineering project focused on developing an intelligent, locally hosted AI assistant.

The system combines large language model integration, document processing, knowledge retrieval, conversation memory and agent-based task execution to provide context-aware assistance.

The project aims to reduce dependency on paid AI APIs while maintaining control over locally stored documents and application data.

---

## Project Objectives

- Develop a locally hosted AI-powered assistant.
- Support intelligent document processing and knowledge retrieval.
- Provide evidence-based responses using relevant source material.
- Implement context-aware conversation memory.
- Develop a modular AI agent architecture.
- Reduce dependency on subscription-based AI services.
- Maintain a structured, maintainable and testable codebase.

---

## Implemented Features

### Local AI Integration

- Local large language model integration using Ollama.
- Qwen3 4B language model.
- Configurable AI generation parameters.
- Structured prompt construction.
- AI response processing and validation.

### Document Intelligence

- PDF, DOCX and PPTX document processing.
- Document text extraction.
- Document segmentation and indexing.
- Source metadata management.
- Unit-specific document organisation.
- Local knowledge base management.

### Retrieval-Augmented Generation (RAG)

- SQLite FTS5-based document retrieval.
- Relevant document section identification.
- Source-aware context construction.
- Assignment brief prioritisation.
- Evidence-based response generation.
- Source references in AI responses.

### AI Agent Architecture

- User intent detection.
- Structured task planning.
- Tool registration and execution.
- Knowledge search tools.
- Read-only tool execution controls.
- Structured error handling.
- Modular agent components.

### Conversation Memory

- Session-based conversation management.
- Persistent conversation storage using SQLite.
- Previous message retrieval.
- Context-aware follow-up questions.
- Structured conversation history.

### Evidence Validation

- Requirement wording classification.
- Mandatory and recommended requirement identification.
- Minimum and maximum requirement detection.
- Optional and ambiguous requirement classification.
- Response safeguards to reduce unsupported academic claims.

### REST API

- FastAPI-based backend.
- Request and response validation.
- AI chat endpoint.
- Agent interaction endpoint.
- Application health monitoring.
- Structured API error responses.

### User Interface

- Streamlit-based web interface.
- Local AI interaction.
- Knowledge-based question answering.

---

## Technology Stack

### Backend Development

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)

### Artificial Intelligence

![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![Qwen3](https://img.shields.io/badge/Qwen3-4B-615CED?style=for-the-badge)
![RAG](https://img.shields.io/badge/RAG-6C63FF?style=for-the-badge)
![AI Agents](https://img.shields.io/badge/AI_Agents-412991?style=for-the-badge)

### Frontend

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)

### Database and Knowledge Management

![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![FTS5](https://img.shields.io/badge/SQLite_FTS5-4479A1?style=for-the-badge)

### Document Processing

![PyMuPDF](https://img.shields.io/badge/PyMuPDF-DC382D?style=for-the-badge)
![Python DOCX](https://img.shields.io/badge/Python_DOCX-2B579A?style=for-the-badge)
![Python PPTX](https://img.shields.io/badge/Python_PPTX-B7472A?style=for-the-badge)

### Testing and Development

![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)
![VS Code](https://img.shields.io/badge/VS_Code-007ACC?style=for-the-badge)

---

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]
    B --> C[FastAPI Backend]

    C --> D[AI Agent Controller]

    D --> E[Intent Detection]
    E --> F[Task Planning]
    F --> G[Tool Execution]

    G --> H[Knowledge Retrieval]
    H --> I[(SQLite FTS5 Knowledge Base)]

    D <--> J[(Conversation Memory)]

    H --> K[Context Construction]
    K --> L[Evidence Validation]
    L --> M[Ollama Local LLM]
    M --> N[Response Processing]

    N --> C
    C --> B

    O[Source Documents] --> P[Document Processing]
    P --> I
```

The architecture separates document processing, knowledge retrieval, AI reasoning, agent orchestration and API communication into modular components.

---

## Document Processing Workflow

```mermaid
flowchart LR
    A[PDF / DOCX / PPTX] --> B[Text Extraction]
    B --> C[Document Segmentation]
    C --> D[Metadata Processing]
    D --> E[Knowledge Indexing]
    E --> F[(SQLite FTS5)]
    F --> G[Relevant Context Retrieval]
    G --> H[AI Response Generation]
```

---

## Knowledge Base

The system maintains a structured local knowledge base containing academic documents, reference materials and assignment requirements.

An initial development dataset included:

| Metric | Recorded Count |
|---|---:|
| Indexed Documents | 89 |
| Indexed Document Sections | 3,367 |
| Assignment Briefs | 4 |
| Lecture Materials | 82 |
| Reference Books | 3 |

These figures represent a development-stage indexing snapshot rather than fixed system limits.

Original academic documents and private knowledge base files are excluded from public repository content.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application status |
| GET | `/health` | System health information |
| POST | `/chat` | Knowledge-based AI conversation |
| POST | `/agent` | AI agent interaction |

FastAPI also provides interactive API documentation through Swagger UI.

```text
http://127.0.0.1:8000/docs
```

---

## Software Testing and Quality Assurance

Automated testing is an important part of the development process.

The test suite covers:

- Knowledge base retrieval.
- Evidence classification.
- Requirement interpretation.
- AI agent intent detection.
- Tool registration.
- Tool execution controls.
- Error handling.
- API endpoint behaviour.
- Request validation.
- Conversation and response handling.

Run the automated test suite:

```bash
python -m pytest -v
```

Testing is expanded throughout development as new features are introduced.

---

## Development Environment

| Component | Configuration |
|---|---|
| Operating System | macOS |
| Hardware | Apple MacBook Air M2 |
| Memory | 16 GB Unified Memory |
| Python | 3.12 |
| Local AI Runtime | Ollama |
| Language Model | Qwen3 4B |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | SQLite |

The project is designed around locally available computing resources without requiring a paid LLM API subscription.

---

## Development Roadmap

### Completed

- [x] Project foundation and folder structure
- [x] Document processing
- [x] Knowledge base indexing
- [x] Retrieval-Augmented Generation
- [x] Evidence validation
- [x] AI agent architecture
- [x] Intent detection and task planning
- [x] Conversation memory
- [x] REST API integration
- [x] Initial automated testing

### In Progress

- [ ] Advanced conversation handling
- [ ] Response quality improvements
- [ ] Long-document consistency
- [ ] Enhanced AI reasoning workflows
- [ ] Expanded automated testing

### Planned Features

- [ ] Advanced academic research assistance
- [ ] Academic citation verification
- [ ] Automated DOCX and PDF report generation
- [ ] Learning outcome and assessment criteria mapping
- [ ] Intelligent quality assurance agent
- [ ] Automated document version control
- [ ] Backup and recovery automation
- [ ] Advanced diagram generation
- [ ] Permission-controlled computer interaction
- [ ] Enhanced security and privacy controls

---

## Privacy and Security

The application follows a local-first development approach.

- Local language model execution.
- Local document storage and retrieval.
- Local conversation memory.
- Read-only controls for registered knowledge retrieval tools.
- Exclusion of private academic documents from public version control.

Future development will introduce additional permission controls, security validation and backup mechanisms.

The system is not intended to replace independent academic work or guarantee the accuracy of AI-generated information. Users remain responsible for reviewing outputs, verifying sources and complying with academic integrity requirements.

---

## Project Status

![Status](https://img.shields.io/badge/Status-Active_Development-orange?style=for-the-badge)

The project is under active development.

Core document intelligence, knowledge retrieval, AI agent functionality and API integration have been implemented. Additional capabilities are being developed incrementally.

---

## Developer

**Kavishka Rashen**

An independent software engineering project exploring local artificial intelligence, intelligent automation, backend architecture and software quality assurance.

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/kavishkaRash)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/kavishka-rashen)
[![Portfolio](https://img.shields.io/badge/Portfolio-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://kavishka-portfolio.netlify.app/)

---

<div align="center">

**Local Intelligence. Structured Knowledge. Intelligent Automation.**

*Continuously learning, building and improving.*

</div>
