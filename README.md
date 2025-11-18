# Multi-Agent Clinical Companion System

A CLI-based multi-agent system that uses the Agent-to-Agent (A2A) protocol to diagnose complex diseases. The system receives detailed symptom descriptions from users and collaboratively analyzes them through specialized medical AI agents to provide estimated disease identification and clinical insights.

## Features

- **CLI-based interface** for easy interaction
- **Multiple specialized medical agents** working collaboratively via A2A protocol
- **OpenAI GPT-4 powered agents** with domain-specific expertise
- **Structured agent communication** using JSON-RPC 2.0 over HTTP
- **Comprehensive disease analysis** with differential diagnosis
- **Treatment recommendations** and clinical insights

## System Architecture

```
User (CLI) 
    ↓
Coordinator Agent (Orchestrator)
    ↓ (A2A Protocol - JSON-RPC 2.0)
    ├─→ Symptom Analyzer Agent
    ├─→ Medical Literature Agent  
    ├─→ Differential Diagnosis Agent
    └─→ Treatment Recommendation Agent
```

## Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd Multi-Agent-Clinical-Companion-for-Complex-Diseases
```

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Usage

1. **Start the system**:
```bash
python src/main.py
```

The system will:
- Start all 5 agent servers (Coordinator + 4 specialized agents)
- Wait for all agents to be ready
- Launch the CLI interface

2. **Follow the CLI prompts**:
   - Read and accept the medical disclaimer
   - Enter detailed symptom description (minimum 50 characters)
   - Wait for analysis to complete
   - Review the comprehensive clinical analysis
   - Optionally save results to a file

## Agent Descriptions

### 1. Coordinator Agent
- **Role**: Main orchestrator that coordinates workflow between all agents
- **Port**: 8000
- **Responsibilities**: Agent discovery, task routing, result aggregation

### 2. Symptom Analyzer Agent
- **Role**: Extracts and structures symptoms from natural language
- **Port**: 8001
- **Output**: Structured symptom profile with severity, duration, location

### 3. Medical Literature Agent
- **Role**: Retrieves evidence-based medical knowledge
- **Port**: 8002
- **Output**: Possible conditions with match scores and medical context

### 4. Differential Diagnosis Agent
- **Role**: Generates ranked differential diagnoses
- **Port**: 8003
- **Output**: Ranked list of possible diagnoses with probabilities

### 5. Treatment Recommendation Agent
- **Role**: Provides evidence-based treatment recommendations
- **Port**: 8004
- **Output**: Treatment plans, diagnostic workup, specialist referrals

## A2A Protocol Implementation

The system implements the Agent-to-Agent (A2A) protocol using:
- **JSON-RPC 2.0** for message format
- **HTTP/HTTPS** for transport
- **Agent Cards** for capability discovery
- **Task lifecycle management** (Created → Processing → Completed/Failed)

## Project Structure

```
clinical-companion-a2a/
├── .env                          # OpenAI API key and configuration
├── .gitignore
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── config/
│   └── agent_registry.json       # Registry of all agent cards
├── src/
│   ├── main.py                   # CLI entry point
│   ├── agents/
│   │   ├── base_agent.py         # Base A2A agent class
│   │   ├── coordinator.py        # Coordinator agent
│   │   ├── symptom_analyzer.py   # Symptom analyzer agent
│   │   ├── medical_literature.py # Medical literature agent
│   │   ├── differential_diagnosis.py # Differential diagnosis agent
│   │   └── treatment_recommendation.py # Treatment recommendation agent
│   ├── protocol/
│   │   ├── a2a_protocol.py       # A2A protocol implementation
│   │   ├── agent_card.py         # Agent card data models
│   │   ├── task.py               # Task lifecycle management
│   │   └── message.py            # Message format handling
│   ├── utils/
│   │   ├── openai_client.py      # OpenAI API wrapper
│   │   └── logger.py             # Logging utilities
│   └── cli/
│       └── interface.py          # CLI interface using Rich
└── output/                       # Saved analysis results (created automatically)
```

## Configuration

### Environment Variables

Key environment variables (see `.env.example` for full list):

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Model to use (default: `gpt-4`)
- `COORDINATOR_PORT`: Coordinator agent port (default: 8000)
- `SYMPTOM_ANALYZER_PORT`: Symptom analyzer port (default: 8001)
- `MEDICAL_LITERATURE_PORT`: Medical literature port (default: 8002)
- `DIFFERENTIAL_DIAGNOSIS_PORT`: Differential diagnosis port (default: 8003)
- `TREATMENT_RECOMMENDATION_PORT`: Treatment recommendation port (default: 8004)

### Agent Registry

The `config/agent_registry.json` file contains the registry of all agents with their endpoints and capabilities. This is used by the Coordinator Agent for agent discovery.

## Example Workflow

1. User enters symptoms: "I've been experiencing severe headaches for 2 weeks, along with blurred vision in my right eye. I'm 45 years old."

2. **Symptom Analyzer** structures the symptoms:
   - Primary: Severe headache (2 weeks, constant)
   - Secondary: Blurred vision (right eye), orthostatic dizziness

3. **Medical Literature Agent** identifies possible conditions:
   - Idiopathic Intracranial Hypertension (match: 85%)
   - Migraine with Aura (match: 78%)

4. **Differential Diagnosis Agent** ranks diagnoses:
   - Rank 1: IIH (60-70% probability)
   - Rank 2: Chronic Migraine (30-40% probability)

5. **Treatment Recommendation Agent** provides:
   - Immediate actions (urgent neurological evaluation)
   - Diagnostic workup (MRI, fundoscopic exam, LP)
   - Treatment options (acetazolamide, weight loss)
   - Specialist referrals

6. **Coordinator** aggregates all responses into final report

## Medical Disclaimer

⚠️ **IMPORTANT**: This system provides AI-assisted clinical analysis for educational and informational purposes only. It is **NOT** a substitute for professional medical advice, diagnosis, or treatment.

Always seek the advice of qualified healthcare providers with any questions regarding medical conditions. Never disregard professional medical advice or delay seeking it because of information from this system.

In case of emergency, call 911 or your local emergency number immediately.

## Troubleshooting

### Agents fail to start
- Check that ports 8000-8004 are not already in use
- Verify OpenAI API key is set correctly
- Check logs in `logs/clinical_companion.log`

### OpenAI API errors
- Verify your API key is valid and has sufficient credits
- Check rate limits if you see timeout errors
- Ensure you have access to GPT-4 model

### Connection errors
- Ensure all agents are running before using CLI
- Check firewall settings if running on remote server
- Verify agent registry endpoints match actual ports

## Development

### Running individual agents

You can run individual agents for testing:

```bash
# Symptom Analyzer
python -c "from src.agents.symptom_analyzer import SymptomAnalyzerAgent; SymptomAnalyzerAgent().run()"
```

### Testing A2A protocol

The A2A protocol can be tested directly using the `A2AClient` class:

```python
from src.protocol.a2a_protocol import A2AClient

client = A2AClient()
response = client.send_message(
    endpoint="http://localhost:8001/symptom-analyzer",
    task_id="test-123",
    content="I have a headache"
)
```

## License

This project is for educational and research purposes.

## References

- [A2A Protocol Documentation](https://developers.googleblog.com/en/a2a-a-new-era-of-agent-interoperability/)
- [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification)
- [OpenAI API Documentation](https://platform.openai.com/docs)

