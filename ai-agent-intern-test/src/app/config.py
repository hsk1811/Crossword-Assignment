import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parents[2]
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
DEBUG_MODE = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
KNOWLEDGE_BASE_DIR = ROOT_DIR / 'knowledge-base'
DATA_DIR = ROOT_DIR / 'data'
ORDERS_PATH = DATA_DIR / 'orders.json'
