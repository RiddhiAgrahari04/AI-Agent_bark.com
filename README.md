# AI-Agent_bark.com
# AI-Driven Lead Scoring and Proposal Generation System

## Overview

This project implements an automated pipeline for lead acquisition, evaluation, and response generation. It integrates browser automation with large language model (LLM) reasoning to identify high-value opportunities and generate context-aware proposals.

The system is designed to simulate a structured sales workflow: extracting semi-structured data from a dynamic web interface, normalizing it, applying deterministic and model-assisted scoring, and producing tailored responses for qualified leads.

---

## Core Functionality

### 1. Automated Lead Extraction

The system uses Selenium to authenticate and navigate the Bark seller dashboard. It programmatically extracts:

* Lead title
* Location
* Budget (raw text and normalized numeric value)
* Description
* Full question–answer metadata associated with each lead

The extraction logic is resilient to dynamic DOM structures and handles asynchronous content loading using explicit waits.

---

### 2. Budget Normalization

Budget values are parsed into a consistent numeric representation to support downstream decision-making. The parser handles:

* Ranges (e.g., `£2,000 - £2,999` → midpoint approximation)
* Upper bounds (e.g., `Less than £250` → treated as 250)
* Single values

This normalized value is used in both rule-based filtering and LLM-assisted scoring.

---

### 3. Lead Scoring Mechanism

Each lead is assigned a score in the range `[0.0, 1.0]` based on a hybrid approach:

#### Rule-Based Constraints

* Budget thresholds enforce minimum viability
* Deterministic adjustments correct inconsistent model outputs

#### LLM-Assisted Evaluation

The OpenAI API is used to evaluate qualitative aspects such as:

* Clarity of requirements
* Project intent
* Hiring readiness

The prompt enforces strict scoring rules to minimize variance and prevent heuristic drift.

---

### 4. Proposal Generation

For leads exceeding a configurable threshold (currently `score ≥ 0.7`), the system generates a three-paragraph proposal.

Constraints enforced at generation time:

* Inclusion of at least two specific details from the lead
* Avoidance of generic or template-like phrasing
* Coherent, professional tone consistent with human-written outreach

---

### 5. Output Structure

The final output is a structured JSON object containing:

* Extracted lead data
* Computed score
* Justification for the score
* Generated proposal (if applicable)

This format allows straightforward integration with downstream systems or storage layers.

---

## System Architecture

```
Selenium (Data Acquisition)
        ↓
Data Parsing & Normalization
        ↓
LLM-Based Evaluation (OpenAI API)
        ↓
Rule-Based Corrections
        ↓
Conditional Proposal Generation
        ↓
Structured JSON Output
```

---

## Technology Stack

* Python
* Selenium WebDriver
* OpenAI API (GPT-4o)
* python-dotenv

---

## Setup and Execution

### Prerequisites

* Python 3.8 or higher
* Chrome browser and compatible ChromeDriver
* OpenAI API key

### Installation

```bash
git clone https://github.com/your-username/your-repository.git
cd your-repository
pip install -r requirements.txt
```

### Environment Configuration

Create a `.env` file in the project root:

```
OPENAI_API_KEY=your_api_key_here
```

### Execution

```bash
python pitch.py
```

---

## Design Considerations

* The system intentionally combines deterministic rules with probabilistic model outputs to balance consistency and flexibility.
* Budget normalization is handled prior to model interaction to reduce ambiguity in scoring.
* Post-processing steps are included to correct low-confidence or inconsistent model responses.
* The scraping logic assumes a stable DOM structure and may require updates if the platform UI changes.

---

## Limitations

* Dependence on UI selectors makes the scraper sensitive to frontend updates.
* Authentication is handled via direct form interaction and may break if additional verification layers are introduced.
* LLM outputs, while constrained, are still probabilistic and may require further validation for production use.

---

## Potential Extensions

* Automated submission of generated proposals
* Persistent storage and ranking of leads
* Feedback loop for improving scoring heuristics
* Transition to API-based data sources (if available)
* Multi-agent orchestration for end-to-end sales automation

---

## Author

Riddhi Agrahari

This project focuses on practical integration of automation and LLM-based reasoning for real-world workflow optimization.
