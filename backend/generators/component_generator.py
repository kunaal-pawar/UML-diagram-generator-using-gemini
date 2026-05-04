"""
Component Diagram Generator — PlantUML component diagram.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class ComponentDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam componentBackgroundColor #FEF9E7
skinparam componentBorderColor #F39C12
skinparam interfaceBackgroundColor #D5F5E3
skinparam interfaceBorderColor #27AE60
skinparam packageBackgroundColor #F0F8FF
skinparam packageBorderColor #4682B4
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No components extracted.")

        lines = []
        lines.append(f"title {context.system_name} — Component Diagram")
        lines.append("")

        # Group classes into logical packages
        packages = self._group_into_packages(context)

        for pkg_name, components in packages.items():
            lines.append(f'package "{pkg_name}" {{')
            for cls in components:
                if cls.stereotype == "interface":
                    lines.append(f"  interface {cls.name}")
                else:
                    lines.append(f"  component [{cls.name}]")
            lines.append("}")
            lines.append("")

        # Dependencies between components
        for rel in context.relationships:
            src = f"[{rel.source}]" if not self._is_interface(rel.source, context) else rel.source
            tgt = f"[{rel.target}]" if not self._is_interface(rel.target, context) else rel.target

            if rel.rel_type == "dependency":
                lines.append(f"{src} ..> {tgt} : <<use>>")
            elif rel.rel_type in ("aggregation", "composition"):
                lines.append(f"{src} --> {tgt}")
            elif rel.rel_type == "inheritance":
                lines.append(f"{src} --|> {tgt}")
            else:
                lines.append(f"{src} --> {tgt}")

        content = "\n".join(lines)
        return self._wrap(content)

    def _group_into_packages(self, context: UMLContext) -> dict:
        """Group classes into logical packages based on relationships."""
        packages = {}

        # Heuristic grouping
        grouped = set()

        # Group by inheritance (subclasses go with parent)
        for rel in context.relationships:
            if rel.rel_type == "inheritance":
                pkg = f"{rel.target} Module"
                if pkg not in packages:
                    packages[pkg] = []
                for cls in context.classes:
                    if cls.name in (rel.source, rel.target) and cls not in packages[pkg]:
                        packages[pkg].append(cls)
                        grouped.add(cls.name)

        # Group by composition/aggregation
        for rel in context.relationships:
            if rel.rel_type in ("composition", "aggregation"):
                pkg = f"{rel.source} Module"
                if pkg not in packages:
                    packages[pkg] = []
                for cls in context.classes:
                    if cls.name in (rel.source, rel.target) and cls not in packages[pkg]:
                        packages[pkg].append(cls)
                        grouped.add(cls.name)

        # Remaining classes go into "Core"
        remaining = [cls for cls in context.classes if cls.name not in grouped]
        if remaining:
            packages["Core"] = remaining

        return packages

    @staticmethod
    def _is_interface(name: str, context: UMLContext) -> bool:
        cls = context.get_class(name)
        return cls is not None and cls.stereotype == "interface"
