# AI Honeypot: Agentic Scam Detection & Intelligence Extraction

A production-ready, agentic honeypot system designed for the **GUVI Hackathon** that detects scam attempts, engages perpetrators with human-like behavior, extracts actionable intelligence, and reports findings to a central platform.

---

## 🎯 Project Overview

This system implements an **intelligent honeypot** that:

1. **Detects** scam messages using hybrid keyword + LLM analysis
2. **Engages** scammers with a believable human persona (never revealing detection)
3. **Extracts** intelligence: bank accounts, UPI IDs, phishing links, phone numbers
4. **Reports** findings to the GUVI platform via mandatory callback

**Key Differentiator:** Uses **LangGraph** as the agent brain for deterministic state-based behavior, ensuring the agent never breaks character or leaks detection.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FastAPI REST API                        │
│                    (Secured via x-api-key)                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       LangGraph Agent                           │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐    │
│  │ DETECT   │──▶│ ENGAGE   │──▶│ EXTRACT  │──▶│ DECIDE   │    │
│  │  Scam    │   │  Human   │   │  Intel   │   │Continue? │    │
│  └──────────┘   └──────────┘   └──────────┘   └────┬─────┘    │
│                                                      │           │
│                                                      ▼           │
│                                              ┌──────────┐        │
│                                              │ CALLBACK │        │
│                                              │ to GUVI  │        │
│                                              └──────────┘        │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Memory Store                             │
│  • Conversation history                                         │
│  • Extracted intelligence (deduplicated)                        │
│  • Session state (scam detected, turn count, etc.)              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Setup Instructions

### Prerequisites
- **Python 3.11+**
- **uv** (Python package manager)
- **OpenAI API Key**

### Installation

1. **Clone the repository**:
```bash
git clone <repo-url>
cd ai-honeypot
```

2. **Install dependencies using uv**:
```bash
# Install uv if not already installed
pip install uv

# Install project dependencies
uv pip install -e .
```

3. **Configure environment variables**:
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your keys
OPENAI_API_KEY=sk-your-key-here
API_KEY=your-secure-api-key
MODEL_NAME=gpt-4o-mini
GUVI_CALLBACK_URL=https://hackathon.guvi.in/api/updateHoneyPotFinalResult
```

4. **Run the server**:
```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## 📡 API Usage

### Endpoint: `POST /honeypot/message`

**Headers**:
```
x-api-key: your-secure-api-key
Content-Type: application/json
```

**Request Body**:
```json
{
  "message": "Congratulations! You won Rs 50,000. Send your bank account to claim.",
  "sessionId": "session-123",
  "timestamp": "2026-01-30T10:30:00Z"
}
```

**Response**:
```json
{
  "status": "success",
  "reply": "Oh really? That's amazing! But... which bank account do you need? I have two accounts, not sure which one to share."
}
```

---

## 🤖 Agent Lifecycle

### State Machine Flow

```
START
  │
  ▼
┌──────────────┐
│   DETECT     │  ◄── Hybrid detection (keywords + LLM)
└──────┬───────┘
       │
       ├─── Not Scam ──▶ Return neutral reply ──▶ END
       │
       └─── Scam Detected
              │
              ▼
       ┌──────────────┐
       │   ENGAGE     │  ◄── Generate human-like reply using persona
       └──────┬───────┘
              │
              ▼
       ┌──────────────┐
       │   EXTRACT    │  ◄── Extract intelligence (regex + LLM)
       └──────┬───────┘
              │
              ▼
       ┌──────────────┐
       │   DECIDE     │  ◄── Check stopping conditions:
       └──────┬───────┘      • Sufficient intelligence?
              │              • Max turns reached?
              │              • Callback sent?
              │
              ├─── Continue ──▶ END (wait for next message)
              │
              └─── Stop
                     │
                     ▼
              ┌──────────────┐
              │   CALLBACK   │  ◄── POST to GUVI API
              └──────────────┘
                     │
                     ▼
                    END
```

### Stopping Conditions

The agent stops engagement and triggers callback when:
- **Intelligence threshold met**: 3+ actionable items (bank accounts, UPI IDs, links, phones)
- **Max turns reached**: 20 messages to prevent infinite loops
- **Callback already sent**: Prevents duplicate reports

---

## 🎭 Agent Persona

The agent behaves as a **slightly naive, tech-unsavvy person** who:
- **Never reveals** they know it's a scam
- **Never says** "I'm an AI" or "This is a system"
- **Acts confused** but cooperative
- **Asks clarifying questions** to extract more information
- **Shows mild concern** when appropriate
- **Gradually trusts** the scammer to keep them engaged

**Example Behavior**:
```
Scammer: "Send your bank account number now!"
Agent: "Wait, which bank account do you need? I have two... is it my savings or current account?"

Scammer: "Send to this UPI: scammer@paytm"
Agent: "I'm not very good with UPI... do I use my phone number or my UPI ID? I'm confused."

Scammer: "Click this link: http://scam-site.com"
Agent: "I'm a bit worried about clicking links... is this really safe? Can you explain what it does?"
```

---

## 📊 Intelligence Extraction

### Extracted Data Types

1. **Bank Account Numbers**: 9-18 digit sequences
2. **UPI IDs**: Format `user@bank` (e.g., `scammer@paytm`)
3. **Phishing Links**: Any `http://` or `https://` URLs
4. **Phone Numbers**: Indian format (10 digits, optional +91 prefix)
5. **Suspicious Keywords**: Terms from scam keyword dictionary

### Extraction Strategy

- **Primary**: Regex pattern matching (fast, deterministic)
- **Fallback**: LLM extraction (when regex finds nothing)
- **Deduplication**: Automatic across conversation turns

---

## 🔔 GUVI Callback

### When Triggered

The system sends a callback to GUVI when:
- Scam is detected (`scamDetected = true`)
- Engagement is complete (stopping conditions met)
- Intelligence has been extracted

### Callback Payload

```json
{
  "sessionId": "session-123",
  "scamDetected": true,
  "intelligence": {
    "bankAccounts": ["1234567890123"],
    "upiIds": ["scammer@paytm"],
    "phishingLinks": ["http://scam-site.com"],
    "phoneNumbers": ["+919876543210"],
    "suspiciousKeywords": ["urgent", "bank account", "payment"]
  },
  "conversationHistory": [
    {
      "role": "user",
      "content": "Send money now!",
      "timestamp": "2026-01-30T10:30:00Z"
    },
    {
      "role": "assistant",
      "content": "How much should I send?",
      "timestamp": "2026-01-30T10:30:05Z"
    }
  ]
}
```

### Error Handling

- **Timeout**: 10-second limit, logs failure
- **Non-200 response**: Logs status code and response body
- **Network errors**: Catches and logs exceptions
- **Idempotency**: Callback sent only once per session

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for LLM operations | Required |
| `API_KEY` | API key for securing the honeypot endpoint | Required |
| `MODEL_NAME` | OpenAI model to use | `gpt-4o-mini` |
| `GUVI_CALLBACK_URL` | GUVI platform callback endpoint | GUVI URL |

### Tunable Parameters (in `config.py`)

- `max_turns`: Maximum conversation turns (default: 20)
- `scam_score_threshold`: Minimum score for scam detection (default: 0.6)
- `intelligence_sufficiency_threshold`: Minimum intelligence items to stop (default: 3)

---

## 🧪 Testing

### Health Check
```bash
curl http://localhost:8000/
```

### Sample Scam Message
```bash
curl -X POST http://localhost:8000/honeypot/message \
  -H "x-api-key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "You won 1 lakh rupees! Send your bank account number to claim prize.",
    "sessionId": "test-session-1",
    "timestamp": "2026-01-30T10:30:00Z"
  }'
```

### Expected Response
```json
{
  "status": "success",
  "reply": "Wow, really? That's great! But I'm not sure which account to share... do you need my savings account or current account?"
}
```

---

## 🏆 Hackathon Alignment

### GUVI Requirements Checklist

- ✅ **Scam Detection**: Hybrid keyword + LLM detection
- ✅ **Agent Engagement**: Human-like persona via LangGraph
- ✅ **Intelligence Extraction**: Regex + LLM fallback
- ✅ **Multi-turn Conversations**: Session-based memory
- ✅ **Final Callback**: Mandatory POST to GUVI API
- ✅ **API Security**: API key authentication
- ✅ **Production-ready**: FastAPI, proper error handling, logging

### Innovation Highlights

1. **LangGraph State Machine**: Deterministic, testable agent behavior
2. **Hybrid Detection**: Combines speed of regex with accuracy of LLM
3. **Adaptive Persona**: Context-aware responses that evolve with conversation
4. **Incremental Extraction**: Builds intelligence across multiple turns
5. **Graceful Degradation**: LLM fallbacks for all critical operations

---

## 🛡️ Ethical Considerations

### Purpose
This honeypot is designed for **defensive cybersecurity research** and **scam prevention education** as part of a hackathon competition.

### Ethical Guidelines

1. **No Harm**: The agent never initiates contact, only responds
2. **No Entrapment**: Responds naturally without encouraging illegal activity
3. **Data Privacy**: All intelligence extracted is for reporting scams, not exploitation
4. **Transparency**: Designed for hackathon evaluation and educational purposes
5. **Responsible Disclosure**: Intelligence shared with GUVI platform for community protection

### Legal Compliance

- Operates only within hackathon sandbox environment
- Does not store personally identifiable information beyond session scope
- Complies with GUVI hackathon terms and conditions
- Intended for research and education, not production deployment without legal review

---

## 📦 Project Structure

```
.
├── README.md                    # This file
├── pyproject.toml               # uv dependency management
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
├── app/
│   ├── main.py                  # FastAPI application
│   ├── config.py                # Configuration management
│   ├── auth.py                  # API key authentication
│   ├── models.py                # Pydantic data models
│   ├── memory.py                # Session storage
│   ├── detection/
│   │   └── scam_detector.py     # Hybrid scam detection
│   ├── agent/
│   │   ├── graph.py             # LangGraph state machine
│   │   ├── persona.py           # Agent personality rules
│   │   └── prompts.py           # LLM prompt templates
│   ├── extraction/
│   │   └── intelligence.py      # Intelligence extraction
│   ├── callback/
│   │   └── guvi_callback.py     # GUVI API callback
│   └── utils/
│       └── keywords.py          # Scam keyword dictionary
```

---

## 🤝 Contributing

This is a hackathon submission project. For questions or improvements:
1. Open an issue describing your suggestion
2. Fork the repository
3. Create a feature branch
4. Submit a pull request

---

## 📄 License

This project is created for the GUVI Hackathon 2026. All rights reserved.

---

## 👨‍💻 Author

Built with ❤️ for the GUVI Hackathon: "Agentic Honey-Pot for Scam Detection & Intelligence Extraction"

**Tech Stack**:
- **FastAPI** - High-performance REST API
- **LangGraph** - Agent state machine orchestration
- **LangChain** - LLM chains for detection and extraction
- **OpenAI GPT-4o-mini** - Language model
- **uv** - Modern Python package management
- **Pydantic** - Data validation
- **httpx** - HTTP client for callbacks

---

## 🔗 Quick Links

- **API Docs (Swagger)**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/
- **GUVI Callback Endpoint**: https://hackathon.guvi.in/api/updateHoneyPotFinalResult

---

**Status**: ✅ Production-ready for hackathon evaluation
