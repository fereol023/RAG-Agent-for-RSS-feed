import pytest
from conftest import *
from utils import *
from src.utils.feed_manager import QueueManager, FeedManager

@pytest.mark.slow
def test_slow():
    import time
    time.sleep(10)

@pytest.mark.integration
def test_abc_integration():
    assert True

def test_queue_manager():
    qm = QueueManager(max_length=3)
    assert qm.get_queue_length() == 0

    qm.add_to_queue("item1")
    qm.add_to_queue("item2")
    assert qm.get_queue_length() == 2
    assert qm.get_latests_from_queue(-1) == ["item1", "item2"]

    qm.add_to_queue("item3")
    qm.add_to_queue("item4")  # This should evict "item1"
    assert qm.get_queue_length() == 3
    assert qm.get_latests_from_queue(-1) == ["item2", "item3", "item4"]

    latest_two = qm.get_latests_from_queue(2)
    assert latest_two == ["item3", "item4"]

def test_feed_manager(obj_list):
    fm = FeedManager(init_feed_items=obj_list, max_feed_items=2)
    fm.infer_topics(inference_function=inference_test_fun)
    print(fm.get_topics())