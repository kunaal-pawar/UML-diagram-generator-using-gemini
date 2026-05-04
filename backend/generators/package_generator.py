"""
Package Diagram Generator — PlantUML package diagram.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class PackageDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam packageBackgroundColor #F0F8FF
skinparam packageBorderColor #4682B4
skinparam packageFontStyle bold
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No packages to display.")

        lines = []
        lines.append(f"title {context.system_name} — Package Diagram")
        lines.append("")

        # Group classes into logical packages
        packages = self._auto_group(context)

        for pkg_name, class_names in packages.items():
            lines.append(f'package "{pkg_name}" as {self._safe_id(pkg_name)} {{')
            for cls_name in class_names:
                lines.append(f"  class {cls_name}")
            lines.append("}")
            lines.append("")

        # Package-level dependencies
        pkg_deps = self._compute_package_deps(context, packages)
        for src_pkg, tgt_pkg in pkg_deps:
            lines.append(f"{self._safe_id(src_pkg)} ..> {self._safe_id(tgt_pkg)}")

        content = "\n".join(lines)
        return self._wrap(content)

    def _auto_group(self, context: UMLContext) -> dict:
        """Auto-group classes into packages using relationship analysis."""
        packages = {}
        assigned = set()

        # Group 1: Inheritance hierarchies
        for rel in context.relationships:
            if rel.rel_type == "inheritance":
                pkg = f"{rel.target}"
                if pkg not in packages:
                    packages[pkg] = []
                for name in (rel.source, rel.target):
                    if name not in assigned:
                        packages[pkg].append(name)
                        assigned.add(name)

        # Group 2: Composition/Aggregation clusters
        for rel in context.relationships:
            if rel.rel_type in ("composition", "aggregation"):
                pkg = f"{rel.source}"
                if pkg not in packages:
                    packages[pkg] = []
                for name in (rel.source, rel.target):
                    if name not in assigned:
                        packages[pkg].append(name)
                        assigned.add(name)

        # Group 3: Dependencies
        for rel in context.relationships:
            if rel.rel_type == "dependency":
                pkg = "External Services"
                if pkg not in packages:
                    packages[pkg] = []
                if rel.target not in assigned:
                    packages[pkg].append(rel.target)
                    assigned.add(rel.target)

        # Group 4: Remaining classes
        remaining = [cls.name for cls in context.classes if cls.name not in assigned]
        if remaining:
            packages["Core"] = remaining

        return packages

    def _compute_package_deps(self, context: UMLContext, packages: dict) -> list:
        """Compute dependencies between packages."""
        # Map class → package
        class_pkg = {}
        for pkg_name, class_names in packages.items():
            for cls_name in class_names:
                class_pkg[cls_name] = pkg_name

        deps = set()
        for rel in context.relationships:
            src_pkg = class_pkg.get(rel.source, "")
            tgt_pkg = class_pkg.get(rel.target, "")
            if src_pkg and tgt_pkg and src_pkg != tgt_pkg:
                deps.add((src_pkg, tgt_pkg))

        return list(deps)

    @staticmethod
    def _safe_id(name: str) -> str:
        return "PKG_" + name.replace(" ", "_").replace("-", "_")
