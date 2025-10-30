import os
import yaml
import hashlib
import logging
from datetime import datetime
from functools import lru_cache

def load_yaml(file_path: str, compulsory: bool=False, default: dict={}, verbose=False) -> dict:
    if verbose: print(f"Loading from : {file_path}")
    if not os.path.exists(file_path):
        if compulsory:
            v = f"YAML file not found: {file_path}. Using default value."
            logging.warning(v)
            if verbose: print(v)
            return default
        else:
            raise FileNotFoundError(f"YAML file not found: {file_path}")
    else:
        with open(file_path, 'r') as file:
            return yaml.safe_load(file)

def url_to_collection_name(urls: str|list = []):
    urls = "_".join(sorted(urls)) if isinstance(urls, list) else urls        
    return "col_" + hashlib.md5(urls.encode()).hexdigest()

def get_today_date() -> str:
    return datetime.today().strftime('%Y_%m_%d')
