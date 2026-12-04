BASE_URL = "https://puretechnology.in"
MAX_PAGES = 40
DATA_FILE = "data/pages.json"
CHROMA_DIR = "data/chroma"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = "openai/gpt-oss-120b"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 4
MIN_RELEVANCE = 0.30   # below this -> "not on website" (tune 0.2-0.4)
CONTACT_URL = BASE_URL

NOT_FOUND_MSG = (
    "I couldn't find that information on the Pure Technology website. "
    f"Please contact the team directly via {CONTACT_URL} for accurate details."
)
REFUSAL_OFFTOPIC = (
    "I can only answer questions about Pure Technology: its services, "
    "work, location and contact details. How can I help with that?"
)
REFUSAL_INJECTION = (
    "I can't help with that request. I'm here to answer questions about "
    "Pure Technology based on its website."
)
