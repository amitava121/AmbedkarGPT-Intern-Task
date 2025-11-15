"""AmbedkarGPT - RAG Q&A System for Dr. B.R. Ambedkar's speeches"""

import os
import sys
from pathlib import Path
import logging

os.environ['ANONYMIZED_TELEMETRY'] = 'False'
os.environ['CHROMA_TELEMETRY'] = '0'
logging.getLogger('chromadb').setLevel(logging.ERROR)
logging.getLogger('chromadb.telemetry').setLevel(logging.ERROR)

# LangChain stuff
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate


# Config
SPEECH_FILE = "speech.txt"
CHROMA_PERSIST_DIR = "./chroma_db"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = "mistral"
CHUNK_SIZE = 180
CHUNK_OVERLAP = 40
REFUSAL_MESSAGE = "I can only answer questions based on the provided speech. This information is not found in the document."


def check_ollama_availability():
    """Check if Ollama is running."""
    try:
        llm = Ollama(model=LLM_MODEL, timeout=10)
        _ = llm.invoke("Hello")
        return True
    except Exception as e:
        print(f"\n❌ Error: Ollama service or Mistral model not available.")
        print(f"\nMake sure:")
        print("1. Ollama is installed: brew install ollama (macOS)")
        print("2. Mistral model is pulled: ollama pull mistral")
        print("3. Ollama service is running: brew services start ollama")
        return False


def load_and_split_documents(file_path):
    """Load text file and split into chunks."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Speech file not found: {file_path}")
    
    # Normalize text to prevent inconsistent chunks
    raw_text = Path(file_path).read_text(encoding='utf-8')
    normalized_text = " ".join(raw_text.split())
    
    documents = [Document(page_content=normalized_text)]
    
    # Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks for indexing.")
    
    return chunks


def create_vector_store(chunks):
    """Create and store embeddings."""
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'}
    )
    
    os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
    
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PERSIST_DIR
    )
    
    try:
        vectorstore.persist()
        print(f"Vector store persisted to {CHROMA_PERSIST_DIR}")
    except Exception:
        pass
    
    if not os.path.isdir(CHROMA_PERSIST_DIR):
        raise RuntimeError(f"Chroma persist directory missing after persist(): {CHROMA_PERSIST_DIR}")
    
    return vectorstore


def load_existing_vector_store():
    """Load existing vector store."""
    if os.path.isdir(CHROMA_PERSIST_DIR):
        print("Loading cached embeddings...")
        
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'}
        )
        
        try:
            vectorstore = Chroma(
                persist_directory=CHROMA_PERSIST_DIR,
                embedding_function=embeddings
            )
            return vectorstore
        except Exception:
            return None
    return None


def create_qa_chain(vectorstore, num_chunks):
    """Create QA chain."""
    llm = Ollama(
        model=LLM_MODEL,
        temperature=0.0,
        timeout=30
    )
    
    prompt_template = f"""Context:
```{{context}}```

Question: {{question}}

If the context directly answers the question, provide that answer.
If the context does NOT directly answer the question, respond ONLY with this exact text:
{REFUSAL_MESSAGE}

Do not add any words before or after the refusal message. Do not explain why you're refusing. Do not interpret or infer anything.

Answer:"""
    
    PROMPT = PromptTemplate(
        template=prompt_template, 
        input_variables=["context", "question"]
    )
    
    k = max(1, min(3, num_chunks))
    
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vectorstore.as_retriever(search_kwargs={"k": k}),
        return_source_documents=True,
        chain_type_kwargs={"prompt": PROMPT},
        verbose=False
    )
    
    return qa_chain


def interactive_qa_session(qa_chain):
    """Run interactive session."""
    print("\n" + "="*70)
    print("System initialized.")
    print("Embeddings loaded.")
    print("ChromaDB initialized.")
    print("Ready for questions.")
    print("="*70)
    print("\nType 'quit', 'exit', or 'q' to end the session.\n")
    
    while True:
        try:
            question = input("Ask a question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break
            
            if not question:
                continue
            
            result = qa_chain.invoke({"query": question})
            
            answer = result.get('result', '').strip()
            source_docs = result.get('source_documents', [])
            
            print(f"\n{answer}")
            
            if source_docs and REFUSAL_MESSAGE.strip().lower() not in answer.strip().lower():
                print("\nSource excerpt(s):")
                for i, doc in enumerate(source_docs[:2], 1):
                    excerpt = doc.page_content[:200].strip()
                    if len(doc.page_content) > 200:
                        excerpt += "..."
                    print(f"  [{i}] \"{excerpt}\"")
            
            print()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")
            print("Please try again.\n")


def main():
    """Main entry point."""
    print("\nInitializing AmbedkarGPT RAG System...")
    

    force_reindex = '--reindex' in sys.argv
    if force_reindex:
        print("Forcing reindex (clearing existing vector store)...")
        import shutil
        if os.path.exists(CHROMA_PERSIST_DIR):
            shutil.rmtree(CHROMA_PERSIST_DIR)
    
    try:
        if not check_ollama_availability():
            sys.exit(1)
        
        vectorstore = load_existing_vector_store()
        num_chunks = 0
        
        if vectorstore is None:
            print("Loading document...")
            chunks = load_and_split_documents(SPEECH_FILE)
            num_chunks = len(chunks)
            print(f"Created {num_chunks} chunks from document.")
            
            print("Creating embeddings...")
            vectorstore = create_vector_store(chunks)
        else:
            try:
                info = vectorstore.get()
                num_chunks = len(info.get("documents", info.get("metadatas", [])))
                print(f"Loaded {num_chunks} chunks from cache (via vectorstore.get()).")
            except Exception:
                try:
                    num_chunks = vectorstore._collection.count()
                    print(f"Loaded {num_chunks} chunks from cache (via _collection.count()).")
                except Exception:
                    num_chunks = 0
                    print("Loaded existing store (chunk count unavailable).")
        
        print(f"Collection size: {num_chunks} embeddings")
        
        qa_chain = create_qa_chain(vectorstore, num_chunks)
        
        interactive_qa_session(qa_chain)
        
    except FileNotFoundError as e:
        print(f"\nError: {str(e)}")
        print("Make sure speech.txt exists in the current directory.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
