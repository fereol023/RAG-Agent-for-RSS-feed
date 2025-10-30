import pytest
import pathlib
from src.utils.fonctions import load_yaml

@pytest.fixture(scope="session")
def obj_list():
    c = load_yaml(
        file_path=str(pathlib.Path(__file__).parent.parent / "config" / "secrets.yml"),
        compulsory=True,
        default={},
    )
    if c.get("rss_feed", None):
        return [v for k,v in c.get("rss_feed").items() if k.startswith("url")]
    else:
        return ["a", "b", "c"]

