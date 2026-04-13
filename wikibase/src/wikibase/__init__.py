"""WikiBase — LLM-powered knowledge base that builds persistent wikis from documents."""

from wikibase.client import WikiBase
from wikibase.config import WikiBaseConfig

__version__ = "0.1.0"
__all__ = ["WikiBase", "WikiBaseConfig"]
