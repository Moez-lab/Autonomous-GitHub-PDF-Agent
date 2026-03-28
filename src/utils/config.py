import yaml
from dotenv import load_dotenv

# Load API Keys
load_dotenv(dotenv_path="config/api_keys.env")

# Load YAML Settings
with open("config/settings.yaml", "r") as file:
    config = yaml.safe_load(file)