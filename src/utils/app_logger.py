import os
import sys
import uuid
import queue
import pathlib
import logging
import logging.handlers
from typing import Union
from functools import wraps
from concurrent.futures import ThreadPoolExecutor

from src import Env
import src.utils.fonctions as f
from src.utils.config_manager import ConfigManager as cm
from src.models import UnifiedLogM, UnifiedLogDetailsM

""" 
built in LogRecords attributes :
['args', 'created', 'exc_info', 'exc_text', 'filename', 'funcName', 
'getMessage', 'levelname', 'levelno', 'lineno', 'module', 'msecs', 
'msg', 'name', 'pathname', 'process', 'processName', 'relativeCreated', 
'stack_info', 'taskName', 'thread', 'threadName']
"""

class AsyncElasticSearchHandler(logging.Handler):

    def __init__(self, index: str='', max_workers: int=10, level: int=0):
        super().__init__(level=level)
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.index = index
        self.es = None
        self._init_elk_or_not(index)
        
    def _init_elk_or_not(self):

        ELASTICSEARCH_HOST = cm.getenv_var('ELASTICSEARCH_HOST', compulsory=True, default="")
        ELASTICSEARCH_INDEX = cm.getenv_var('ELASTICSEARCH_INDEX', compulsory=True, default="idx_0000")
        ELASTICSEARCH_PORT = cm.getenv_var('ELASTICSEARCH_PORT', compulsory=True, default=0, cast_to=int)

        if all([ELASTICSEARCH_HOST, ELASTICSEARCH_PORT, ELASTICSEARCH_INDEX]):
            try:
                from elasticsearch import Elasticsearch
                self.es = Elasticsearch(f"http://{ELASTICSEARCH_HOST}:{ELASTICSEARCH_PORT}")
                self.index = ELASTICSEARCH_INDEX if not self.index else self.index
            except Exception as e:
                raise Exception(f"No ELK-logger instance could be instanciated : {e}")
            else: # if no error in try, initialize index if it does not exist
                if not self.es.indices.exists(index=self.index):
                    self.es.indices.create(index=self.index, ignore=400)
            finally: # in any case, at the end we want to ping elk server to check its liveness
                if not self.es.ping():
                    raise ConnectionError(f"Could not connect to Elasticsearch at {ELASTICSEARCH_HOST}:{ELASTICSEARCH_PORT}")
                    
    def emit(self, record):
        # override emit method to send on elastic server 
        # on fait dans des threads différents à chaque nouveau log qui arrive
        self.executor.submit(self.log_to_elasticsearch, record)

    def log_to_elasticsearch(self, log_entry):
        try:
            self.es.index(
                index=self.index, 
                id=uuid.uuid4(), 
                document=self.parse_log(log_entry).model_dump() # since its a pydantic model
            )
        except Exception as e:
            raise Exception(f"Failed to log to Elasticsearch: {e}")
    
    def parse_log(self, _log_entry: logging.LogRecord) -> UnifiedLogM:

        _details = UnifiedLogDetailsM(
            function_name="",
            severity="",
            status="",
            message="",
            duration=0,
            module="",
            source=""
        )
        return UnifiedLogM(
            app_name="",
            timestamp="",
            correlation_id="",
            details=_details
        )
        # parsed_log["timestamp"] = datetime.datetime.now()
        # parsed_log["details"]["module"] = _log_entry.module
        # parsed_log["details"]["source"] = _log_entry.funcName # renvoie wrapper quand c'est un log
        # parsed_log["details"]["logger_name"] = _log_entry.name
        # parsed_log["severity"] = _log_entry.levelname
        
        # try:
        #     _log_msg = eval(_log_entry.getMessage()) 
        #     # si c'est un str dict, retournera a dict sinon leve excep
        #     parsed_log["status"] = _log_msg["status"]
        #     parsed_log["app_name"] = _log_msg["app_name"]
        #     parsed_log["timestamp"] = _log_msg["timestamp"]
        #     parsed_log["function_name"] = _log_msg["function_name"]
        #     parsed_log["duration_ms"] = _log_msg["duration_ms"]
        #     parsed_log["correlation_id"] = _log_msg["correlation_id"]
        #     parsed_log["details"]["message"] = _log_msg["details"]["message"]
        #     return parsed_log
        # except:
        #     try:
        #         # le getMessage est un str simple dans ce cas
        #         parsed_log["details"]["message"] = _log_entry.getMessage()
        #         parsed_log["timestamp"] = datetime.datetime.fromtimestamp(_log_entry.created)
        #     except:
        #         raise
        # return parsed_log

    

def get_app_logger(correlation_id=None, level=logging.INFO) -> logging.Logger:
    """Get either the logger which will send either on elk server or on sys.stdout"""

    LOGGER_NAME = cm.getenv_var('LOGGER_NAME', default='Mylogger', compulsory=True)
    #BATCH_CORRELATION_ID = cm.getenv_var('BATCH_CORRELATION_ID', default_value="000000000", compulsory=True)
    _logger = logging.getLogger(name=LOGGER_NAME)
    _logger.setLevel(level)
            
    if cm.getenv_var('ENV', compulsory=True)==Env.remote:
        _handler = AsyncElasticSearchHandler(max_workers=5)
    else: 
        log_dir = cm.getenv_var("PATH_LOG_DIR", default=None, compulsory=True)
        if log_dir: 
            os.makedirs(log_dir, exist_ok=True)
            _handler = logging.FileHandler(
                os.path.join(log_dir, f"run_{f.get_today_date()}.log")
            )
        else:
            _handler = logging.StreamHandler(sys.stdout)

    _formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    _handler.setFormatter(_formatter)
    _logger.propagate = False  # prevents the log messages from being propagated to the root logger
    return _logger


# def decorator_logger(func, logger=get_async_elk_logger()):
#     """Exception handler avec logger en cas de fail."""
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#         s = datetime.datetime.now()
#         log_entry = get_custom_logger_dict().copy()
#         log_entry["function_name"] = func.__name__
#         log_entry["timestamp"] = s.isoformat()
#         try:
#             result = func(*args, **kwargs)
#             log_entry["status"] = "success"
#         except Exception as e:
#             log_entry["status"] = "fail"
#             log_entry["details"]["message"] = str(e)
#         finally:
#             log_entry["duration_ms"] = round((datetime.datetime.now() - s).total_seconds() * 1_000, 3)
#             log_entry["correlation_id"] = BATCH_CORRELATION_ID
#             log_entry["app_name"] = LOGGER_APP_NAME
#             if log_entry["status"] == "fail":
#                 log_entry["severity"] = "CRITICAL"
#                 logger.critical(log_entry)
#                 raise Exception(f"Error in function {func.__name__}: {log_entry['details']['message']}")
#             else:
#                 # logger.info(log_entry)
#                 log_entry["severity"] = "INFO"
#                 # print(log_entry)
#                 return result
#     return wrapper

# # Example usage
# logger.info("This is an info message.")
# logger.error("This is an error message.")
# logger.warning("{'message': 'this is a warning message', 'function_name': 'test_Warning'}")

# @decorator_logger
# def some_fonction_ts(a, b):
#     time.sleep(10)
#     return a/b

# @decorator_logger
# def some_fonction(a, b):
#     time.sleep(10)
#     return a/b

# some_fonction_ts(100, 2)
# some_fonction(100, 0)


### legacy code
# import os, logging
# from functools import wraps
# from datetime import datetime

# from ..utils.fonctions import get_today_date, set_config_as_env_var

# set_config = set_config_as_env_var
# # set_config()

# # config logger 
# # DEBUG: Detailed information, typically of interest only when diagnosing problems.
# # INFO: Confirmation that things are working as expected.
# # WARNING: An indication that something unexpected happened, or indicative of some problem in the near future (e.g., ‘disk space low’). The software is still working as expected.
# # ERROR: Due to a more serious problem, the software has not been able to perform some function.
# # CRITICAL: A very serious error, indicating that the program itself may be unable to continue running.

# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
# )

# logger = logging.getLogger(os.getenv("logs-app-name"))
# # local_paths = eval(os.getenv("local-paths"))
# # log_dir = local_paths.get("path-logs-dir")
# # os.makedirs(log_dir, exist_ok=True)
# # log_file = os.path.join(log_dir, f"run_{get_today_date()}.log")

# # file_handler = logging.FileHandler(log_file)
# # file_handler.setLevel(logging.INFO)
# # file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

# # logger.addHandler(file_handler)

# def log_decorator(func):
#     """
#     A decorator to log the start, end, and any exceptions of a function.
#     """
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#         logger.info(f"Starting function: {func.__name__}")
#         try:
#             d = datetime.now()
#             result = func(*args, **kwargs)
#             logger.info(f"{func.__name__} - {datetime.now()-d} - Function {func.__name__} completed successfully.")
#             return result
#         except Exception as e:
#             logger.error(f"{func.__name__} - {datetime.now()-d} - Error in function {func.__name__}: {e}", exc_info=True)
#             raise
#     return wrapper
