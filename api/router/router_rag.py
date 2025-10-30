from fastapi import FastAPI
from typing import Optional
from pydantic import BaseModel
from src.controllers.rag import RAG
from src.controllers.rss_parser import fetch_rss_feed_urls

class InputBody(BaseModel):
    url: str
    question: str
    url_rss_feed: Optional[str]

class OutputBody(BaseModel):
    sources: list[str]
    question: str
    answer: str


app = FastAPI()

@app.post("/rag/single-source")
def rag_endpoint(input_body: InputBody):
    rag_instance = RAG(website_urls=input_body.url)
    answer = rag_instance.run(input_question=input_body.question)
    return {"answer": answer}

@app.post("/rag/from-rss-feed")
def rag_From_rss_feed(input_body: InputBody):
    sources_website = fetch_rss_feed_urls(input_body.url_rss_feed, verbose=True)
    rag_instance = RAG(sources_website)
    ans = rag_instance.run(input_question=input_body.question)
    return OutputBody(
        sources=sources_website,
        question=input_body.question,
        answer=ans
    )
