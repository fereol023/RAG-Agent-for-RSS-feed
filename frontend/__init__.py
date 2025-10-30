import os
import sys
import uuid
import pathlib
sys.path.append(str(pathlib.Path(__file__).parent.parent))
from collections import OrderedDict
from src.utils.feed_manager import QA_Feed
    
qa_feed_instance = QA_Feed(debug=True)