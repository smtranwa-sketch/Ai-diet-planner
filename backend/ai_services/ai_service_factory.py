"""
AI Service Factory - Manages versioning and service instantiation
"""

from typing import Dict, Optional
from .base_ai_service import BaseAIService
from .diet_ai_service_v1 import DietAIServiceV1
from .diet_ai_service_v2 import DietAIServiceV2


class AIServiceFactory:
    """
    Factory pattern for AI service versioning.
    Allows easy switching between AI versions and future model updates.
    """
    
    _services: Dict[str, BaseAIService] = {}
    _default_version = "v2"
    
    @classmethod
    def get_service(cls, version: Optional[str] = None) -> BaseAIService:
        """
        Get an AI service instance by version.
        
        Args:
            version: Version string ("v1", "v2", etc.). If None, returns default.
            
        Returns:
            BaseAIService instance
            
        Raises:
            ValueError: If version doesn't exist
        """
        version = version or cls._default_version
        
        # Lazy initialization
        if version not in cls._services:
            cls._services[version] = cls._create_service(version)
        
        return cls._services[version]
    
    @classmethod
    def _create_service(cls, version: str) -> BaseAIService:
        """Create service instance for given version."""
        
        service_map = {
            "v1": DietAIServiceV1,
            "v2": DietAIServiceV2,
        }
        
        if version not in service_map:
            raise ValueError(
                f"Unknown AI service version: {version}. "
                f"Available versions: {list(service_map.keys())}"
            )
        
        return service_map[version]()
    
    @classmethod
    def set_default_version(cls, version: str):
        """Set the default AI service version."""
        if version not in ["v1", "v2"]:
            raise ValueError(f"Invalid version: {version}")
        cls._default_version = version
    
    @classmethod
    def get_available_versions(cls) -> list:
        """Get list of available AI service versions."""
        return ["v1", "v2"]
    
    @classmethod
    def clear_cache(cls):
        """Clear cached service instances (useful for testing)."""
        cls._services.clear()
