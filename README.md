# 🔍 TruthLens - AI-Powered Fake News Verification Extension

> Combat misinformation with AI-powered fact-checking directly in your browser.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)

## 📋 Overview

TruthLens is a browser extension that helps users verify claims and detect fake news in real-time while browsing the web. It combines evidence-based search, rule-based logic, and AI reasoning to provide instant, transparent fact-checking.

### Key Features

- 🚀 **Instant Verification** - Verify claims in < 5 seconds
- 🧠 **AI-Powered** - Uses Mistral 7B for intelligent reasoning
- 📰 **Multi-Source Evidence** - Aggregates from news, Wikipedia, government sites
- 🎯 **Transparent** - Shows all sources and reasoning steps
- 🆓 **Zero Cost MVP** - Works entirely with free tools
- 🔄 **Upgrade Ready** - Easy path to GPT-4 and production deployment

### How It Works

```
User selects text → Extension sends to API → Backend:
  1. Analyzes claim (opinion/fact/speculation)
  2. Gathers evidence from multiple sources
  3. Applies rule-based checks
  4. Uses AI to reason about evidence
  5. Returns verdict with explanation
→ Extension displays results
```

## 🎯 Use Cases

- **Students**: Verify information for research papers
- **Social Media Users**: Check claims before sharing
- **News Readers**: Fact-check articles in real-time
- **Researchers**: Quick verification of claims
- **Educators**: Teach media literacy

## 🏗️ Architecture

```
┌─────────────────┐
│ Chrome Extension│
│   (Frontend)    │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│  FastAPI Server │
│    (Backend)    │
└────────┬────────┘
         │
    ┌────┴────┬──────────┬──────────┐
    ▼         ▼          ▼          ▼
┌────────┐ ┌──────┐ ┌────────┐ ┌──────┐
│ Claim  │ │Evidence│ │ Rule  │ │  AI  │
│Processor│ │Retriever│ │Engine│ │Reasoner│
└────────┘ └──────┘ └────────┘ └──────┘
              │
         ┌────┴────┬──────────┐
         ▼         ▼          ▼
    ┌────────┐ ┌────────┐ ┌─────┐
    │ GNews  │ │Wikipedia│ │ Gov │
    │  API   │ │   API   │ │Sites│
    └────────┘ └────────┘ └─────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Google Chrome
- ~15GB free disk space (for AI model)

### 1. Backend Setup (5 minutes)

```bash
# Clone repository
git clone <your-repo>
cd truthlens/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings (optional for MVP)

# Run server
uvicorn app.main:app --reload
```

Server runs at: http://localhost:8000

### 2. Extension Setup (2 minutes)

```bash
# Go to Chrome extensions
chrome://extensions/

# Enable Developer Mode (toggle in top-right)

# Click "Load unpacked"
# Select: truthlens/extension folder

# Done! Extension icon appears in toolbar
```

### 3. Test It Out

1. Go to any news website
2. Select a claim (text)
3. Click TruthLens icon
4. Click "Verify Selection"
5. Wait 5-10 seconds for results

## 📊 Example Verdicts

### ✅ Likely Real
```
Claim: "The Earth revolves around the Sun"
Confidence: 95%
Evidence: 3 sources from WHO, NASA, Encyclopedia
Reasoning: 
  - Established scientific fact
  - Consensus across all sources
  - No contradictory evidence found
```

### ⚠️ Misleading
```
Claim: "Drinking 8 glasses of water daily prevents all diseases"
Confidence: 70%
Evidence: Mixed sources - some support hydration benefits
Reasoning:
  - Hydration is important (true)
  - "Prevents all diseases" is false
  - Claim is exaggerated/misleading
```

### ❌ Unverified / Possibly Fake
```
Claim: "Scientists discovered cats can speak English"
Confidence: 90%
Evidence: No credible sources found
Reasoning:
  - Extraordinary claim requires evidence
  - No scientific publications found
  - Likely fabricated/satirical
```

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Transformers** - Hugging Face AI models
- **Mistral 7B** - Open-source LLM
- **aiohttp** - Async HTTP client
- **langdetect** - Language detection

### Frontend
- **Vanilla JavaScript** - No frameworks needed
- **Chrome Extension API** - Manifest V3
- **HTML/CSS** - Clean, modern UI

### External APIs (Optional)
- **GNews API** - News search (100 free/day)
- **Wikipedia API** - Encyclopedia data (free)
- **OpenAI API** - GPT-4 upgrade (paid)

## 📁 Project Structure

```
truthlens/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Settings
│   │   ├── models.py            # Pydantic models
│   │   ├── api/endpoints.py     # API routes
│   │   ├── core/
│   │   │   ├── claim_processor.py
│   │   │   ├── evidence_retriever.py
│   │   │   ├── rule_engine.py
│   │   │   └── ai_reasoner.py
│   │   ├── prompts/
│   │   │   └── verification_prompts.py
│   │   └── utils/
│   │       └── logger.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   ├── popup.css
│   ├── content.js
│   ├── background.js
│   └── icons/
│
├── docs/
│   ├── SETUP.md
│   ├── API.md
│   └── ARCHITECTURE.md
│
└── README.md
```

## 🔧 Configuration

### Environment Variables

```bash
# Required
ENVIRONMENT=development
API_PORT=8000
USE_LOCAL_MODEL=True

# Optional (better results)
GNEWS_API_KEY=your_key
HUGGINGFACE_TOKEN=your_token

# Upgrade Path
OPENAI_API_KEY=your_key  # For GPT-4
USE_LOCAL_MODEL=False    # To use OpenAI
```

### Customization

**Add Trusted Sources:**
```python
# backend/app/config.py
TRUSTED_DOMAINS = [
    "who.int",
    "cdc.gov",
    "reuters.com",
    # Add your sources
]
```

**Modify Verification Logic:**
```python
# backend/app/core/rule_engine.py
# Adjust sensationalism detection
# Add custom fake news patterns
# Modify consensus calculations
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Test specific module
pytest tests/test_claim_processor.py -v
```

### Manual Testing

Use these test claims:
- **True**: "Water boils at 100°C at sea level"
- **False**: "The sun revolves around Earth"
- **Opinion**: "Coffee is better than tea"
- **Future**: "Bitcoin will hit $100k in 2026"
- **Misleading**: "Vaccines contain microchips"

## 📈 Performance

### Benchmarks (on CPU)
- First verification: ~15 seconds (model loading)
- Subsequent verifications: 3-5 seconds
- Evidence gathering: 1-2 seconds
- AI reasoning: 2-3 seconds

### Optimization Tips
```python
# Use GPU (10x faster)
torch.cuda.is_available()

# Use quantized model (4x faster)
load_in_4bit=True

# Cache evidence
ENABLE_CACHE=True
```

## 🚀 Deployment

### Backend Options

**Free Tier:**
- Railway.app (Free tier)
- Render.com (Free tier)
- Heroku (Eco dyno)

**Production:**
- AWS EC2 + Load Balancer
- Google Cloud Run
- DigitalOcean App Platform

### Extension Publishing

1. Create developer account ($5 one-time)
2. Package extension
3. Submit to Chrome Web Store
4. Wait 3-5 days for review
5. Publish!

## 💡 Upgrade Path

### Phase 1: MVP (Current) - ₹0
- Local Mistral 7B
- Free APIs only
- Chrome extension

### Phase 2: Enhanced - ₹5,000/month
- OpenAI GPT-4
- Premium news APIs
- Database caching
- Better accuracy

### Phase 3: Production - ₹20,000/month
- Cloud deployment
- Auto-scaling
- User accounts
- Analytics dashboard
- Multi-language support

### Phase 4: Advanced - ₹50,000/month
- Image verification
- Video deepfake detection
- Real-time monitoring
- API for developers
- Mobile apps

## 🤝 Contributing

We welcome contributions! Here's how:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Guidelines
- Follow PEP 8 for Python
- Use ESLint for JavaScript
- Write tests for new features
- Update documentation

## 📝 Roadmap

- [x] Basic claim verification
- [x] Chrome extension
- [x] Evidence aggregation
- [x] AI reasoning
- [ ] Image verification
- [ ] Firefox extension
- [ ] Mobile app
- [ ] Multi-language support
- [ ] User accounts
- [ ] Verification history
- [ ] Browser AI integration
- [ ] Offline mode

## 🐛 Known Issues

1. **Slow on CPU**: Use GPU for 10x speedup
2. **GNews rate limits**: 100 requests/day on free tier
3. **Model size**: 13GB download on first run
4. **Memory usage**: ~8GB RAM needed for model

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- Mistral AI for the open-source LLM
- Hugging Face for model hosting
- FastAPI for the excellent framework
- GNews for the free API tier

## 📞 Support

- **Issues**: [GitHub Issues](your-repo/issues)
- **Discussions**: [GitHub Discussions](your-repo/discussions)
- **Email**: your-email@example.com

## ⚠️ Disclaimer

This tool provides AI-assisted verification and should not replace professional fact-checking, journalistic investigation, or legal advice. Always verify critical information from multiple trusted sources.

---

**Built with ❤️ for truth, transparency, and media literacy**

*"In a world of misinformation, verification is power."*