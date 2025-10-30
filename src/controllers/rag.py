import os
from pathlib import Path
from langchain import hub
from langchain_community.document_loaders import WebBaseLoader
from langchain_openai import OpenAIEmbeddings, OpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.graph import START, StateGraph
from langchain_chroma import Chroma

from typing import Generator

from src.models import State
from src.utils.feed_manager import FeedManager
from src.utils.config_manager import ConfigManager
from src.utils.fonctions import url_to_collection_name

class RAG:
    def __init__(self, website_urls):
        self.llm = self.load_llm()
        self.collection_name = url_to_collection_name(website_urls)
        self.vector_store = self.load_vector_store()
        self.parsers_to_use = ["html.parser", "lxml", "xml", "lxml-xml", "html5lib"]
        ConfigManager.checkenv_var("RSS_FEED_NB_ITEMS")
        self.urls_feed_manager = FeedManager(
            website_urls, 
            max_feed_items=int(ConfigManager.getenv_var("RSS_FEED_NB_ITEMS", compulsory=True))
        )
        self.loader = None 
        self.docs = None
        self.text_splitter = None
        self.all_splits = None
        self.init_remaining_vars(self.urls_feed_manager.feed.get_all_queue())

    def reinitialize(self):
        pass # TODO put back every attr to None except llm loaded

    def reset_rag(self, website_urls):
        self.reinitialize()
        self.__init__(website_urls)

    def init_remaining_vars(self, urls):
        self.all_splits = []
        if isinstance(urls, str):
            self.loader = WebBaseLoader(web_paths=(urls,))
            self.docs = self.loader.load()
            self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            self.all_splits = self.text_splitter.split_documents(self.docs)
        if isinstance(urls, list) or isinstance(urls, Generator):
            for url in urls:
                self.loader = WebBaseLoader(web_paths=(url,))
                self.docs = self.loader.load()
                # Add source metadata
                for doc in self.docs:
                        doc.metadata['source'] = url
                
                self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
                splits = self.text_splitter.split_documents(self.docs)
                self.all_splits.extend(splits)
            #-----


    def load_llm(self, model_name="gpt-4o-mini") -> OpenAI:
        try:
            return OpenAI(model=model_name) if model_name else OpenAI()
        except Exception as e:
            raise Exception(f"Error while loading llm model : {e}")

    def load_vector_store(self):
        assert self.collection_name, f"Collection name is not set yet in class RAG"
        _persist_dir = os.path.join(
                str(Path(__file__).parent.parent.parent), "data", "chroma_langchain_db", self.collection_name
            )
        print(f"-> Persist directory for Chroma vector store: {_persist_dir}")
        return Chroma(
            collection_name=self.collection_name,
            embedding_function=OpenAIEmbeddings(model="text-embedding-3-large"),
            persist_directory=_persist_dir,
            # f"./chroma_langchain_db/{collection_name}"
        )

    def retrieve(self, state: State):
        retrieved_docs = self.vector_store.similarity_search(state["question"])
        #print(retrieved_docs)
        return {"context": retrieved_docs}
    
    def generate(self, state: State, debug=True):
        prompt = hub.pull("rlm/rag-prompt")
        docs_content = "\n\n".join(doc.page_content for doc in state["context"])
        messages = prompt.invoke({"question": state["question"], "context": docs_content})
        response = self.llm.invoke(messages)
        return {"answer": response}

    def run(self, input_question: str="", debug=False, test_mode=False):
        if test_mode:
            return "This is a test answer for question : " + input_question
        else: 
            if not self.all_splits:
                print(f"No content found on the webpage : {self.all_splits}")
                return "No content found on the webpage."
            else:
                if debug: print(self.all_splits)
                _ = self.vector_store.add_documents(documents=self.all_splits)
                graph_builder = StateGraph(State).add_sequence([self.retrieve, self.generate])
                graph_builder.add_edge(START, "retrieve")
                graph = graph_builder.compile()
                question = input("Question ? : ") if not input_question else input_question
                response = graph.invoke({"question": question})
                return response["answer"]                