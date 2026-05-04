"""
Activity Diagram Generator — PlantUML activity diagram with decisions.
"""

from models.uml_models import UMLContext, FlowStep
from generators.base_generator import BaseGenerator


class ActivityDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam activityBackgroundColor #FEFECE
skinparam activityBorderColor #A80036
skinparam activityDiamondBackgroundColor #FEF9E7
skinparam activityDiamondBorderColor #F39C12
skinparam activityArrowColor #2C3E50
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        lines = []
        lines.append(f"title {context.system_name} — Activity Diagram")
        lines.append("")
        lines.append("start")
        lines.append("")

        if context.flow_steps:
            for step in context.flow_steps:
                self._render_step(step, lines)
        else:
            # Fallback: generate from class methods and relationships
            self._generate_from_context(context, lines)

        lines.append("")
        lines.append("stop")

        content = "\n".join(lines)
        return self._wrap(content)

    def _render_step(self, step: FlowStep, lines: list, indent: int = 0):
        """Recursively render a flow step."""
        prefix = "  " * indent

        if step.step_type == "decision":
            condition = step.condition or step.action
            lines.append(f"{prefix}if ({condition}?) then (yes)")

            if step.yes_branch:
                for sub in step.yes_branch:
                    self._render_step(sub, lines, indent + 1)
            else:
                lines.append(f"{prefix}  :Proceed;")

            if step.no_branch:
                lines.append(f"{prefix}else (no)")
                for sub in step.no_branch:
                    self._render_step(sub, lines, indent + 1)

            lines.append(f"{prefix}endif")
        else:
            # Regular action
            action = step.action.replace('\n', '\\n')
            lines.append(f"{prefix}:{action};")

    def _generate_from_context(self, context: UMLContext, lines: list):
        """Generate activity flow from classes and relationships when no flow steps exist."""
        # Group actions by actor/class
        for actor in context.actors:
            if actor.use_cases:
                lines.append(f"partition \"{actor.name}\" {{")
                for uc in actor.use_cases[:5]:
                    lines.append(f"  :{uc};")
                lines.append("}")

        # If no actors, use class methods
        if not context.actors:
            for cls in context.classes[:6]:
                if cls.methods:
                    lines.append(f"partition \"{cls.name}\" {{")
                    for method in cls.methods[:3]:
                        lines.append(f"  :{method.name}();")
                    lines.append("}")

        # Add decision points from relationships
        deps = [r for r in context.relationships if r.rel_type == "dependency"]
        if deps:
            dep = deps[0]
            lines.append(f"if ({dep.source} available?) then (yes)")
            lines.append(f"  :Process {dep.target};")
            lines.append("else (no)")
            lines.append(f"  :Handle {dep.target} Error;")
            lines.append("endif")
