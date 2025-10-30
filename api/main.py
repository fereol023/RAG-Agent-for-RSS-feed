import sys
print("hello from main.py")
print("pip list:")
from pathlib import Path
folder = Path(__file__).parent.parent
for file in folder.rglob("*"):
    if file.is_file():
        print(file)
print("end pip list")

from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.utils.config_manager import ConfigManager

ConfigManager.setenv(Path(__file__).parent.parent / "config" / "secrets.yml")
ConfigManager.checkenv_var("OPENAI_API_KEY")
ConfigManager.checkenv_var("API_HOST")
ConfigManager.checkenv_var("API_PORT")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.router.router_rag:app", 
        host=ConfigManager.getenv_var("API_HOST", compulsory=True),
        port=int(ConfigManager.getenv_var("API_PORT", compulsory=True)),
        reload=True
    )