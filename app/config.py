from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# load the .env into the environment so Pydantic AI finds the anthropic key
load_dotenv() 

class Settings(BaseSettings): 
    google_client_id: str 
    google_client_secret: str 
    google_refresh_token: str
    database_url: str 
    classifier_model: str = "anthropic:claude-haiku-5-5" # light weight model of classigfying emails 
    agent_model: str = "anthropic:claude-sonnet-5-5" # heavier model for resolving support issues 
    poll_interval_seconds: int = 60
    dashboard_username: str = "admin"
    dashboard_password: str = ""

settings = Settings() 