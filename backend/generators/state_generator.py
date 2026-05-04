"""
State Diagram Generator — PlantUML state diagram.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class StateDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam stateBackgroundColor #E8F6F3
skinparam stateBorderColor #1ABC9C
skinparam stateArrowColor #2C3E50
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        lines = []
        lines.append(f"title {context.system_name} — State Diagram")
        lines.append("")

        if context.state_transitions:
            # Collect unique states
            states = set()
            for t in context.state_transitions:
                states.add(t.from_state)
                states.add(t.to_state)

            # State definitions
            for state in sorted(states):
                safe = self._safe_id(state)
                lines.append(f'state "{state}" as {safe}')

            lines.append("")

            # Initial state
            first = context.state_transitions[0].from_state
            lines.append(f"[*] --> {self._safe_id(first)}")

            # Transitions
            for t in context.state_transitions:
                src = self._safe_id(t.from_state)
                tgt = self._safe_id(t.to_state)
                label = ""
                if t.trigger:
                    label = f" : {t.trigger}"
                    if t.guard:
                        label += f" [{t.guard}]"
                elif t.guard:
                    label = f" : [{t.guard}]"

                lines.append(f"{src} --> {tgt}{label}")

            # Final state
            last = context.state_transitions[-1].to_state
            lines.append(f"{self._safe_id(last)} --> [*]")

        else:
            # Fallback: generate from class lifecycle
            self._generate_lifecycle(context, lines)

        content = "\n".join(lines)
        return self._wrap(content)

    def _generate_lifecycle(self, context: UMLContext, lines: list):
        """Generate state diagram from class methods as lifecycle states."""
        states = ["Idle"]

        for cls in context.classes[:4]:
            for method in cls.methods[:2]:
                state = f"{method.name.rstrip('()').capitalize()}"
                if state not in states:
                    states.append(state)

        states.append("Complete")

        # Remove duplicates preserving order
        seen = set()
        unique_states = []
        for s in states:
            if s not in seen:
                seen.add(s)
                unique_states.append(s)

        for state in unique_states:
            lines.append(f'state "{state}" as {self._safe_id(state)}')

        lines.append("")
        lines.append(f"[*] --> {self._safe_id(unique_states[0])}")

        for i in range(len(unique_states) - 1):
            src = self._safe_id(unique_states[i])
            tgt = self._safe_id(unique_states[i + 1])
            lines.append(f"{src} --> {tgt}")

        lines.append(f"{self._safe_id(unique_states[-1])} --> [*]")

    @staticmethod
    def _safe_id(name: str) -> str:
        return "S_" + name.replace(" ", "_").replace("-", "_").replace("(", "").replace(")", "")
