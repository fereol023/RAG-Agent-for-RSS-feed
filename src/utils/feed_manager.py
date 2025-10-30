import uuid
from typing import Callable
from threading import Lock, Thread
from collections import OrderedDict


class QueueManager:
    def __init__(self, max_length: int=3):
        self._queue = []
        assert isinstance(max_length, int), "QueueManager.__init__() : max_length must be an integer" 
        self.max_length = max_length

    def get_queue_length(self):
        return len(self._queue)

    def add_to_queue(self, item):
        if item in self._queue:
            return
        if self.get_queue_length() >= self.max_length:
            self._queue.pop(0) # remove the oldest item
        self._queue.append(item)

    def get_all_queue(self):
        """generator instead of list"""
        # return self._queue
        for _ in self._queue:
            yield _
    
    def get_latests_from_queue(self, n:int) -> list:
        return self._queue[-n:] if n in range(self.get_queue_length()) else self._queue
    

class FeedManager:
    def __init__(self, init_feed_items: list[str]=[], max_feed_items: int=5):
        self.max_feed_items = max_feed_items
        self.init_feed_items = init_feed_items
        self.feed = QueueManager(max_length=self.max_feed_items)
        self.update_feed(self.init_feed_items)
        self._topics_dict = {} # item : topic/resume

    def _update_feed_with_items(self, new_items: list[str]):
        if not isinstance(new_items, list):
            raise Exception("FeedManager Class, update_feed_with_list : new items should be list type")
        for i in new_items:
            self.feed.add_to_queue(i)

    def _update_feed_with_item(self, new_item: str):
        self.feed.add_to_queue(new_item)

    def update_feed(self, item: list[str]|str|None = None, debug=False): 
        if not item:
            return
        if isinstance(item, list) & (all(isinstance(i, str) for i in item)):
            self._update_feed_with_items(item)
        if isinstance(item, str):
            self._update_feed_with_item(item)
        return
        
    def infer_topics(self, inference_function: Callable|None=None) -> None:
        threads, lock = [], Lock()
        def process_item(item):
            with lock:
                self._topics_dict[item] = inference_function(item)

        for i in self.feed.get_all_queue():
            thread = Thread(target=process_item, args=(i,))
            threads.append(thread)
            thread.start()
        for thread in threads:
            thread.join()
    
    def get_topics(self):
        return self._topics_dict
    

class QA_Feed:
    def __init__(self, debug=True):
        self.qa_pairs = OrderedDict()
        self.debug = debug
        if self.debug: print("Initializing QA_Feed")
    
    def add_qa_pair(self, question: str, answer: str):
        if self.debug: print(f"Adding QA pair - Q: {question} | A: {answer}")
        self.qa_pairs[uuid.uuid4()] = (question, answer)
        print(f"Current number of QA pairs: {len(self.qa_pairs)}")

    def get_all(self):
        self.qa_pairs = OrderedDict(sorted(self.qa_pairs.items(), reverse=False, key=lambda x: x[0]))
        return self.qa_pairs.values()
    