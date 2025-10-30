import os
import getpass
import logging
from pathlib import Path

class ConfigManager:

    @staticmethod
    def setenv(secrets_fpath: Path=Path("config") / "secrets.yml"):
        # imported here cauz of circular import raising with logger
        from src.utils.fonctions import load_yaml
        secrets = load_yaml(file_path=secrets_fpath, compulsory=True, default={})
        for key, value in secrets.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    env_var_key = f"{key.upper()}_{sub_key.upper()}"
                    os.environ[env_var_key] = str(sub_value)
            else:
                os.environ[key.upper()] = str(value)

    @staticmethod
    def getenv_var(name: str="", compulsory: bool=False, default: str="", cast_to=None) -> None:
        if not os.getenv(name.upper(), None):
            if compulsory:
                logging.warning(f"Env var not found: {name.upper()}. Using default value : {default}.")
                return default if not cast_to else cast_to(default)
            else:
                raise ValueError(f"Env var not found: {name.upper()}")
        else:
            return os.getenv(name) if not cast_to else cast_to(os.getenv(name))
        
    @staticmethod
    def checkenv_var(name: str="", compulsory=True):
        if name:
            if not os.environ.get(name):
                if compulsory:
                    os.environ[name] = getpass.getpass(f"Enter {name.upper()}: ")
                    return
                else:
                    return False
            return True

    @staticmethod
    def checkenv_vars(names: list[str]=[]):
        for name in names:
            if isinstance(name, str):
                ConfigManager.checkenv_var(name)
            else:
                raise ValueError(f"Env var name must be a string. Got: {type(name)}")