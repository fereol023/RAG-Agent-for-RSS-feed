# RAG App

--- PASTE AN RSS FEED URL (for example google alerts) and keep asking questions - it will be updated automatically with the new incoming articles ---- 

A Retrieval-Augmented Generation (RAG) application using LangChain, OpenAI, and ChromaDB. This app allows you to load content from any website, index it, and ask questions about the content using an LLM.

## Features
- Load and chunk content from any website
- Store and search document embeddings with ChromaDB
- Ask questions about the indexed content using OpenAI's GPT models
- Streamlit frontend for interactive use
- Standalone script for CLI use

## Setup

### 1. Clone the repository
```
git clone <your-repo-url>
cd RAG App
```

### 2. Install dependencies
It is recommended to use a virtual environment.

```
pip install -r requirements.txt
```

### 3. Set your OpenAI API key
Create a `.env` file in the project root with the following content:

```
OPENAI_API_KEY = "sk-..."
```

Or set the environment variable in your shell:
```
export OPENAI_API_KEY="sk-..."
```

## Usage

### Streamlit App
Run the Streamlit app to interactively analyze any website:

```
streamlit run main.py
```

- Enter the website URL you want to analyze.
- Enter your question about the page.
- Click "Submit" to get an answer based on the website content.

### CLI Script
You can also use the script without a frontend:

Edit `main_without_frontend.py` to set your desired `website_url` and `question`, then run:

```
python main_without_frontend.py
```

## Notes
- Each website is indexed in a unique ChromaDB collection, so changing the URL will not mix content between sites.
- Make sure your OpenAI API key has access to the required models (e.g., `gpt-4o-mini`).

## Requirements
- Python 3.9+
- See `requirements.txt` for all dependencies

## License
MIT License
