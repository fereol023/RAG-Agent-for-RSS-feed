import os
import sys
import pathlib
sys.path.append(str(pathlib.Path(__file__).parent.parent))

import streamlit as st
from collections import OrderedDict
from frontend import qa_feed_instance, QA_Feed
from src.controllers.rag import RAG
from src.utils.config_manager import ConfigManager

ConfigManager.setenv()
ConfigManager.checkenv_var("OPENAI_API_KEY")


def show_answer(feed: QA_Feed, rag: RAG, question: str):
    answer = rag.run(question, test_mode=False)
    feed.add_qa_pair(question, answer)
    
    st.markdown("### Questions & Answers so far :")
    for q, a in feed.get_all():
        st.markdown(f"**Q:** {q}")
        st.markdown(f"**A:** {a}")
        st.markdown("---")

def rss_layout(default_q, qa_instance: QA_Feed):
    rss_feed_url = st.text_input("Enter RSS Feed URL:", key="rss_feed_url")
    question = st.text_input("Ask a question about the feed articles:", default_q)

    if st.button("Submit") and rss_feed_url:
        with st.spinner("Processing your request..."):
            from src.controllers.rss_parser import fetch_rss_feed_urls
            urls = fetch_rss_feed_urls(rss_url=rss_feed_url, verbose=False)
            rag_instance = RAG(urls)
            show_answer(qa_instance, rag_instance, question)
        st.success("Done!")

def user_urls_layout(default_q):
    urls = []
    for i in range(3):
        url = st.text_input(f"Enter website URL #{i+1} to analyze:", key=f"url_{i}")
        if url:
            urls.append(url)

    question = st.text_input("Ask a question about the pages:", default_q)

    if st.button("Submit") and urls:
        with st.spinner("Processing your request..."):
            rag_instance = RAG(urls)
            answer = rag_instance.run(question)
            st.markdown("### Answer:")
            st.write(answer)

def main():
    _, col, __ = st.columns([1, 1.5, 1])
    mode_choosed = col.segmented_control(
        label="*Mode*",
        options=["URLs", "RSS Feed"],
        selection_mode="single",
        default="RSS Feed"
    )
    default_q = "DE QUELLE ENTREPRISE PARLE T_ON ? QUELLES INFOS EXTRA-FINANCIERES PEUT ON EN TIRER ? EST CE POSITIF ?"
    # qa_feed_instance = QA_Feed()

    if mode_choosed == "RSS Feed":
        rss_layout(default_q, qa_feed_instance)
    else:
        user_urls_layout(default_q)

if __name__ == "__main__":
    st.title("📃 RAG App - Interface Front")
    main()