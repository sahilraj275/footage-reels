"""Provider adapters. Pexels has no network/API implementation."""
from .pixabay import PixabayProvider
from .coverr import CoverrProvider
from .manual import ManualFootageProvider

__all__ = ['PixabayProvider', 'CoverrProvider', 'ManualFootageProvider']

# Future automated adapters register here; the per-shot engine remains unchanged.
PROVIDER_TYPES = {'pixabay': PixabayProvider, 'coverr': CoverrProvider}
