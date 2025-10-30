import sys
from pathlib import Path
sys.path.append(Path(__file__).parent)

from src.controllers.rss_parser import fetch_rss_feed_urls
from src.utils.config_manager import ConfigManager
from src.controllers.rag import RAG as RAG_Helper

ConfigManager.setenv()
ConfigManager.checkenv_var("OPENAI_API_KEY")
obj = RAG_Helper(fetch_rss_feed_urls(verbose=True))
res0 = obj.run("De quelle entrepises parle t-on ?")
res = obj.run(f"sachant que {res0}, que dit-on de cette entreprise et quelles informations extra-financières en tirer ?")
print("*"*50)
print(res0)
print(res)
from transformers import pipeline

classifier = pipeline(
    "sentiment-analysis", 
    model="Carlito-25/sentiment-model-finetuned", 
    device=-1, 
    truncation=True, 
    max_length=514
)

result = classifier(res)
print(result)