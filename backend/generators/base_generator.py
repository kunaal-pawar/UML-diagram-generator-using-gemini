"""
Base Generator — Abstract base class for all PlantUML diagram generators.
"""

from abc import ABC, abstractmethod
from models.uml_models import UMLContext


class BaseGenerator(ABC):
    """Abstract base class for diagram generators."""

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam shadowing true
skinparam roundCorner 8
"""

    @abstractmethod
    def generate(self, context: UMLContext) -> str:
        """Generate PlantUML markup from UMLContext. Must be implemented by subclasses."""
        pass

    def _wrap(self, content: str, diagram_type: str = "") -> str:
        """Wrap content in @startuml/@enduml block with skin params."""
        return f"@startuml\n{self.SKINPARAM}\n{content}\n@enduml"

    def _error_output(self, message: str) -> str:
        """Generate a PlantUML note for error states."""
        return f"@startuml\nnote \"Error: {message}\" as N1\n@enduml"
