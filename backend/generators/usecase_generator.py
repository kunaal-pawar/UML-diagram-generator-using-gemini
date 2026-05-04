"""
Use Case Diagram Generator — PlantUML use case diagram.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class UseCaseDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam actorStyle awesome
skinparam usecaseBackgroundColor #FEFECE
skinparam usecaseBorderColor #A80036
skinparam actorBackgroundColor #FEFECE
skinparam actorBorderColor #A80036
skinparam packageBackgroundColor #F0F8FF
skinparam packageBorderColor #4682B4
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        if not context.actors:
            return self._error_output("No actors extracted from input text.")

        lines = []
        lines.append(f"title {context.system_name} — Use Case Diagram")
        lines.append("")

        # Left-side actors (primary)
        lines.append("left to right direction")
        lines.append("")

        # Actors
        primary_actors = [a for a in context.actors if a.is_primary]
        secondary_actors = [a for a in context.actors if not a.is_primary]

        for actor in primary_actors:
            lines.append(f'actor "{actor.name}" as {self._safe_id(actor.name)}')
        for actor in secondary_actors:
            lines.append(f'actor "{actor.name}" as {self._safe_id(actor.name)} <<secondary>>')

        lines.append("")

        # System boundary with use cases
        lines.append(f"rectangle \"{context.system_name}\" {{")

        # Collect all use cases
        all_use_cases = set()
        for actor in context.actors:
            for uc in actor.use_cases:
                all_use_cases.add(uc)

        # Also add use cases from class methods
        for cls in context.classes:
            for method in cls.methods:
                uc_name = self._method_to_use_case(method.name)
                if uc_name:
                    all_use_cases.add(uc_name)

        for uc in sorted(all_use_cases):
            lines.append(f'  usecase "{uc}" as {self._safe_id(uc)}')

        lines.append("}")
        lines.append("")

        # Actor → Use Case associations
        for actor in context.actors:
            actor_id = self._safe_id(actor.name)
            for uc in actor.use_cases:
                uc_id = self._safe_id(uc)
                lines.append(f"{actor_id} --> {uc_id}")

        # Include/extend relationships from related use cases
        lines.append("")

        # Check for inheritance between actors
        for actor in context.actors:
            actor_lower = actor.name.lower()
            # Check if this actor inherits from another
            for rel in context.relationships:
                if rel.rel_type == 'inheritance':
                    if rel.source.lower() == actor_lower:
                        target_actor = None
                        for a in context.actors:
                            if a.name.lower() == rel.target.lower():
                                target_actor = a
                                break
                        if target_actor:
                            lines.append(
                                f"{self._safe_id(actor.name)} --|> {self._safe_id(target_actor.name)}"
                            )

        content = "\n".join(lines)
        return self._wrap(content)

    @staticmethod
    def _safe_id(name: str) -> str:
        """Convert a name to a safe PlantUML identifier."""
        return "UC_" + name.replace(" ", "_").replace("-", "_").replace(".", "_")

    @staticmethod
    def _method_to_use_case(method_name: str) -> str:
        """Convert camelCase method name to readable use case."""
        import re
        # Split camelCase
        words = re.sub(r'([a-z])([A-Z])', r'\1 \2', method_name)
        words = words.replace('()', '').strip()
        if len(words) > 2:
            return words.title()
        return ""
