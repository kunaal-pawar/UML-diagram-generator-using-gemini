"""
Class Diagram Generator — PlantUML class diagram with full UML notation.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class ClassDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam classAttributeIconSize 0
skinparam classFontSize 14
skinparam classFontStyle bold
skinparam classBackgroundColor #FEFECE
skinparam classBorderColor #A80036
skinparam classArrowColor #2C3E50
skinparam stereotypeCBackgroundColor #ADD8E6
skinparam shadowing true
skinparam roundCorner 8
"""

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No classes extracted from input text.")

        lines = []

        # Title
        lines.append(f"title {context.system_name} — Class Diagram")
        lines.append("")

        # Classes
        for cls in context.classes:
            # Stereotype
            stereo = ""
            if cls.stereotype:
                stereo = f" <<{cls.stereotype}>>"

            lines.append(f"class {cls.name}{stereo} {{")

            # Attributes
            for attr in cls.attributes:
                lines.append(f"  {attr.to_plantuml()}")

            # Divider
            if cls.attributes and cls.methods:
                lines.append("  ..")

            # Methods
            for method in cls.methods:
                lines.append(f"  {method.to_plantuml()}")

            lines.append("}")
            lines.append("")

        # Relationships
        for rel in context.relationships:
            lines.append(rel.to_plantuml())

        content = "\n".join(lines)
        return self._wrap(content)
