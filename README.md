# 🎓 AmbedkarGPT - RAG Q&A System

> **Internship Assignment Submission for Kalpit Pvt Ltd**  
> A production-grade RAG system that answers questions about Dr. B.R. Ambedkar's speeches using 100% local models—no API keys, no cloud services, zero cost.

## 📋 Overview

This project implements a complete Retrieval-Augmented Generation (RAG) pipeline per assignment specifications:

- **LangChain** for RAG orchestration
- **ChromaDB** for local vector storage (persistent)
- **HuggingFace Embeddings** (`sentence-transformers/all-MiniLM-L6-v2`)
- **Ollama + Mistral 7B** for local LLM inference
- **Strict context adherence** - refuses to answer questions outside document scope

### Key Features

✅ **100% Local** - No external APIs or cloud dependencies  
✅ **Source Attribution** - Shows text excerpts used for each answer  
✅ **Hallucination Prevention** - Temperature=0.0 + strict prompt engineering  
✅ **Persistent Storage** - Embeddings cached for instant subsequent runs  
✅ **Production Ready** - Error handling, telemetry suppression, reindex option

## 🏗️ Architecture

```
speech.txt (753 chars)
     ↓
[TextLoader] → Load document
     ↓
[RecursiveCharacterTextSplitter] → 6 chunks (180 chars, 40 overlap)
     ↓
[HuggingFaceEmbeddings] → 384-dim vectors (all-MiniLM-L6-v2)
     ↓
[ChromaDB] → Persist to ./chroma_db/
     ↓
User Question → [Retriever] → Top 1-3 relevant chunks
     ↓
[Ollama Mistral 7B] → Generate answer (temp=0.0)
     ↓
Answer + Source Excerpts → Display to user
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (tested on 3.11)
- **Ollama** (for local LLM)
- **~2GB disk space** (for models)

### Step 1: Install Ollama

#### macOS
```bash
# Using Homebrew (recommended)
brew install ollama
brew services start ollama

# Or using curl
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve  # Start the service in background

# In a new terminal, pull the model:
ollama pull mistral
ollama list  # Verify installation
```

#### Windows
1. Download the installer from [ollama.ai](https://ollama.ai/)
2. Run the installer (Ollama service starts automatically)
3. Open Command Prompt or PowerShell and run:
```cmd
ollama pull mistral
ollama list
```

#### Linux
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start the service
ollama serve &

# Pull the model
ollama pull mistral
ollama list  # Verify installation
```

### Step 2: Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/AmbedkarGPT-Intern-Task.git
cd AmbedkarGPT-Intern-Task
```

### Step 3: Set Up Python Environment

#### macOS/Linux
```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Windows (Command Prompt)
```cmd
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Windows (PowerShell)
```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt
```

**First Run Note:** Downloads ~80MB HuggingFace embedding model automatically.

### Step 4: Run the System

#### macOS/Linux
```bash
# Activate virtual environment (if not already active)
source .venv/bin/activate

# Run the system
python main.py
```

**Force Reindex (rebuild embeddings):**
```bash
python main.py --reindex
```

#### Windows (Command Prompt)
```cmd
# Activate virtual environment (if not already active)
.venv\Scripts\activate

# Run the system
python main.py
```

**Force Reindex (rebuild embeddings):**
```cmd
python main.py --reindex
```

#### Windows (PowerShell)
```powershell
# Activate virtual environment (if not already active)
.venv\Scripts\Activate.ps1

# Run the system
python main.py
```

**Force Reindex (rebuild embeddings):**
```powershell
python main.py --reindex
```

## 💬 Usage Example

```
Initializing AmbedkarGPT RAG System...
Ollama service is available (model: mistral)
Loading cached embeddings...
Loaded 6 chunks from cache.
Collection size: 6 embeddings
======================================================================
System initialized.
Embeddings loaded.
ChromaDB initialized.
Ready for questions.
======================================================================

Type 'quit', 'exit', or 'q' to end the session.

Ask a question: What is the real remedy according to the text?

The real remedy is to destroy the belief in the sanctity of the shastras.

Source excerpt(s):
  [1] "The real remedy is to destroy the belief in the sanctity of the shastras. How do you expect to succeed if you allow the shastras to continue to be held as sacred and infallible?"
  [2] "roots. The real enemy is the belief in the shastras."

Ask a question: Who was Ambedkar?

I can only answer questions based on the provided speech. This information is not found in the document.

Ask a question: quit
Goodbye!

❓ Your Question: What is the real remedy according to Ambedkar?

🔍 Retrieving relevant context...```

## 🧪 Testing the System

### Manual Testing

Try these sample questions to verify functionality:

**Direct Factual Questions:**
- "What is the real remedy according to the text?"
- "What must be destroyed to solve the caste problem?"
- "What is the real enemy according to the speech?"

**Causal/Why Questions:**
- "Why does the speaker say people cannot get rid of caste?"
- "Why must belief in the shastras be destroyed?"

**Comparison Questions:**
- "What comparison is made about the work of social reform?"

**Out-of-Scope (Should Refuse):**
- "Who was Ambedkar?" ❌ (biographical info not in document)
- "When was this speech given?" ❌ (date not in document)

### Test Suite

#### macOS/Linux
```bash
chmod +x tests/run_tests.sh
./tests/run_tests.sh
```

#### Windows (Git Bash or WSL)
```bash
bash tests/run_tests.sh
```

## 🖥️ Platform Compatibility

This system is **fully cross-platform** and tested on:

| Platform | Python | Ollama | Status |
|----------|--------|--------|--------|
| **macOS** | 3.8+ | ✅ Homebrew/Installer | ✅ Fully Supported |
| **Linux** | 3.8+ | ✅ curl script | ✅ Fully Supported |
| **Windows 10/11** | 3.8+ | ✅ Installer | ✅ Fully Supported |

### Platform-Specific Notes

**macOS:**
- Use Homebrew for easiest installation
- Ollama runs as a service via `brew services`

**Linux:**
- Requires `curl` for Ollama installation
- Run `ollama serve` in background or as systemd service

**Windows:**
- Use Command Prompt or PowerShell (both supported)
- Ollama runs as Windows service automatically
- PowerShell may require execution policy adjustment

### System Requirements

- **RAM:** 4GB minimum (8GB recommended for Mistral 7B)
- **Disk:** ~2GB for models and dependencies
- **Internet:** Required for initial model downloads only

Expected output: All tests pass with exit code 0.

## 📁 Project Structure

```
AmbedkarGPT-Intern-Task/
├── main.py                 # Main RAG pipeline (265 lines)
├── speech.txt              # Source document (753 chars)
├── requirements.txt        # Pinned dependencies
├── README.md              # This file
├── .gitignore             # Excludes .venv, chroma_db, etc.
├── tests/
│   └── run_tests.sh       # Test suite with assertions
├── .venv/                 # Virtual environment (gitignored)
└── chroma_db/             # ChromaDB persistence (gitignored)
```

## 🔧 Technical Details

### Document Processing
- **Chunking:** RecursiveCharacterTextSplitter
- **Chunk Size:** 180 characters
- **Chunk Overlap:** 40 characters
- **Total Chunks:** 6 (from 753-char document)
- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2` (384-dim vectors)

### Vector Database
- **Database:** ChromaDB with local persistence
- **Storage:** `./chroma_db/` directory
- **Retrieval:** Top-k similarity search (k=1-3, dynamic based on chunk count)

### LLM Configuration
- **Model:** Ollama Mistral 7B (4-bit quantized, ~4GB RAM)
- **Temperature:** 0.0 (deterministic, factual answers)
- **Chain Type:** "stuff" (concatenates retrieved chunks into single context)
- **Prompt Strategy:** Strict refusal for out-of-scope questions

### Hallucination Prevention
1. **Temperature=0.0** - Eliminates randomness
2. **Explicit refusal instruction** - "DO NOT infer or state 'not explicitly stated'"
3. **Context delimiter** - Triple backticks isolate source text
4. **Source attribution** - Shows exact text excerpts used

## 📦 Dependencies


- `langchain==0.1.0` - RAG orchestration
- `langchain-community==0.0.10` - Community integrations  
- `langchain-core==0.1.23` - Core abstractions
- `chromadb==0.4.24` - Vector database
- `sentence-transformers==5.1.2` - Embedding models
- `huggingface-hub==0.36.0` - Model downloads
- `ollama==0.1.6` - Ollama Python client
- `torch==2.9.1` - PyTorch backend
- `transformers==4.57.1` - HuggingFace transformers
- `numpy==1.26.4` - Numerical computing
- `tokenizers==0.22.1` - Fast tokenization

## ⚠️ Troubleshooting

### "Ollama service not available"
```bash
### "Ollama service not available"

**macOS:**
```bash
# Start Ollama service
ollama serve

# Or if installed via Homebrew:
brew services start ollama

# Verify model is available
ollama list
```

**Linux:**
```bash
# Start Ollama service in background
ollama serve &

# Verify model is available
ollama list
```

**Windows:**
```cmd
# Ollama should start automatically. If not:
# 1. Search for "Ollama" in Start Menu
# 2. Or restart the Ollama service from Services
# 3. Verify:
ollama list
```

### "Model not found: mistral"

**All Platforms:**
```bash
ollama pull mistral
# Wait for download (~4GB)
```

### ChromaDB persistence issues

**macOS/Linux:**
```bash
# Clear and rebuild vector store
rm -rf ./chroma_db
python main.py
```

**Windows (Command Prompt):**
```cmd
# Clear and rebuild vector store
rmdir /s /q chroma_db
python main.py
```

**Windows (PowerShell):**
```powershell
# Clear and rebuild vector store
Remove-Item -Recurse -Force chroma_db
python main.py
```

### Import errors after installation

**macOS/Linux:**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Reinstall with exact versions
pip install --force-reinstall -r requirements.txt
```

**Windows:**
```cmd
# Ensure virtual environment is activated
.venv\Scripts\activate

# Reinstall with exact versions
pip install --force-reinstall -r requirements.txt
```

### Embedding model download issues

**All Platforms:**
```bash
# Manually download model (requires internet once)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

### Windows PowerShell Execution Policy Error

If you get "cannot be loaded because running scripts is disabled":
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
```

### "Model not found: mistral"
```bash
ollama pull mistral
# Wait for download (~4GB)
```

### ChromaDB persistence issues
```bash
# Clear and rebuild vector store
rm -rf ./chroma_db
python main.py
```

### Telemetry warnings appearing
Already suppressed in code, but if issues persist:
```bash
export ANONYMIZED_TELEMETRY=False
export CHROMA_TELEMETRY=0
python main.py
```

### Import errors after installation
```bash
# Ensure virtual environment is activated
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Reinstall with exact versions
pip install --force-reinstall -r requirements.txt
```

### Embedding model download issues
```bash
# Manually download model (requires internet once)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

## 🎯 Key Features

✅ **100% Local** - No API keys, no cloud, no costs  
✅ **Source Attribution** - Shows exact text excerpts used for each answer  
✅ **Hallucination Prevention** - Strict context adherence with temperature=0.0  
✅ **Persistent Storage** - Embeddings cached for instant subsequent runs  
✅ **Refusal Mechanism** - Explicitly refuses out-of-scope questions  
✅ **Production Ready** - Comprehensive error handling and logging  
✅ **Reindex Option** - `--reindex` flag to rebuild embeddings  

## 📋 Assignment Compliance Checklist

✅ **Required Stack:**
- Python 3.8+ (tested on 3.11)
- LangChain framework for RAG orchestration
- ChromaDB for local vector storage
- HuggingFace embeddings (`all-MiniLM-L6-v2`)
- Ollama with Mistral 7B local LLM

✅ **Deliverables:**
- Well-commented `main.py` (265 lines with docstrings)
- `requirements.txt` with pinned versions (20 dependencies)
- Comprehensive `README.md` with setup instructions
- `speech.txt` source document
- `.gitignore` for clean repository
- ✅ Public GitHub repo: `AmbedkarGPT-Intern-Task`

✅ **Functionality:**
- Loads text from `speech.txt`
- Chunks document (6 chunks, 180 chars each)
- Creates embeddings and stores in ChromaDB
- Retrieves relevant chunks for questions
- Generates answers using local LLM
- Refuses to answer out-of-scope questions
- Shows source excerpts for transparency

---

## 📄 License

This project is created for educational purposes as part of the Kalpit Pvt Ltd internship assignment.

## 🙏 Acknowledgments

- **Dr. B.R. Ambedkar** - Source text from "Annihilation of Caste"
- **Kalpit Pvt Ltd** - Internship assignment provider
- **LangChain** - RAG framework
- **Ollama** - Local LLM inference
- **HuggingFace** - Open-source embedding models

---

**Submitted by:** Amitava Giri  
**Position:** AI Intern Candidate
