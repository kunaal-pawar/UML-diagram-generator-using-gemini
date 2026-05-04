"""
Object Diagram Generator — PlantUML object diagram (instance snapshot).
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class ObjectDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam objectBackgroundColor #FEFECE
skinparam objectBorderColor #A80036
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No objects to display.")

        lines = []
        lines.append(f"title {context.system_name} — Object Diagram")
        lines.append("")

        # Create object instances from classes
        for cls in context.classes:
            instance_name = cls.name[0].lower() + cls.name[1:]
            lines.append(f'object "{instance_name} : {cls.name}" as {instance_name} {{')

            for attr in cls.attributes:
                # Generate sample values
                value = self._sample_value(attr.name, attr.type)
                lines.append(f"  {attr.name} = {value}")

            lines.append("}")
            lines.append("")

        # Links between objects (from relationships)
        for rel in context.relationships:
            src = rel.source[0].lower() + rel.source[1:]
            tgt = rel.target[0].lower() + rel.target[1:]

            if rel.rel_type == "inheritance":
                continue  # Skip inheritance in object diagrams

            label = rel.label if rel.label else rel.rel_type
            lines.append(f"{src} --> {tgt} : {label}")

        content = "\n".join(lines)
        return self._wrap(content)

    @staticmethod
    def _sample_value(name: str, type_name: str) -> str:
        """Generate a sample value based on attribute name and type."""
        lower_name = name.lower()

        if type_name == "int":
            if 'id' in lower_name:
                return "1001"
            if 'quantity' in lower_name or 'count' in lower_name:
                return "5"
            if 'age' in lower_name:
                return "25"
            return "42"

        if type_name == "float":
            if 'price' in lower_name or 'cost' in lower_name:
                return "29.99"
            if 'total' in lower_name or 'amount' in lower_name:
                return "149.95"
            return "3.14"

        if type_name == "boolean":
            return "true"

        if type_name == "datetime":
            return '"2025-01-15"'

        # String defaults
        if 'name' in lower_name:
            return '"John Doe"'
        if 'email' in lower_name:
            return '"john@example.com"'
        if 'title' in lower_name:
            return '"Sample Title"'
        if 'description' in lower_name:
            return '"A sample description"'
        if 'status' in lower_name:
            return '"active"'
        if 'password' in lower_name:
            return '"****"'

        return '"sample"'
