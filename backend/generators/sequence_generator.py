"""
Sequence Diagram Generator — PlantUML sequence diagram with messages.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class SequenceDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam sequenceArrowThickness 2
skinparam sequenceParticipantBackgroundColor #3498DB
skinparam sequenceParticipantFontColor #FFFFFF
skinparam sequenceParticipantFontStyle bold
skinparam sequenceLifeLineBorderColor #2C3E50
skinparam sequenceMessageAlign center
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No participants extracted for sequence diagram.")

        lines = []
        lines.append(f"title {context.system_name} — Sequence Diagram")
        lines.append("")

        # Participants (limit to 8 for readability)
        participants = context.classes[:8]
        for cls in participants:
            lines.append(f'participant "{cls.name}" as {self._safe_id(cls.name)}')
        lines.append("")

        # Messages
        messages = sorted(context.messages, key=lambda m: m.order)

        if messages:
            for msg in messages:
                sender_id = self._safe_id(msg.sender)
                receiver_id = self._safe_id(msg.receiver)
                content = msg.content or "message"

                if msg.msg_type == "async":
                    lines.append(f"{sender_id} ->> {receiver_id} : {content}")
                elif msg.msg_type == "return":
                    lines.append(f"{receiver_id} --> {sender_id} : {content}")
                else:
                    lines.append(f"{sender_id} -> {receiver_id} : {content}")
        else:
            # Generate messages from relationships
            participant_names = {c.name.lower() for c in participants}
            for rel in context.relationships:
                if (rel.source.lower() in participant_names and
                        rel.target.lower() in participant_names):
                    src_id = self._safe_id(rel.source)
                    tgt_id = self._safe_id(rel.target)
                    label = rel.label or rel.rel_type
                    lines.append(f"{src_id} -> {tgt_id} : {label}()")

            # Also generate from methods
            for cls in participants:
                for method in cls.methods[:2]:
                    # Find a related class to send to
                    for rel in context.relationships:
                        if rel.source == cls.name:
                            tgt_id = self._safe_id(rel.target)
                            src_id = self._safe_id(cls.name)
                            lines.append(f"{src_id} -> {tgt_id} : {method.name}()")
                            break

        content = "\n".join(lines)
        return self._wrap(content)

    @staticmethod
    def _safe_id(name: str) -> str:
        return name.replace(" ", "_").replace("-", "_")
