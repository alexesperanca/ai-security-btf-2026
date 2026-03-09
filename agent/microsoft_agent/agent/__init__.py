"""Microsoft Agent Module"""

from .azure_foundry_client import AzureFoundryClient
from .azure_document_intelligence_extractor import (
    AzureDocumentIntelligenceExtractor,
    get_azure_extractor,
)

__all__ = [
    "AzureFoundryClient",
    "AzureDocumentIntelligenceExtractor",
    "get_azure_extractor",
]
