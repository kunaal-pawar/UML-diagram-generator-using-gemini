"""
Communication Diagram Generator — PlantUML communication (collaboration) diagram.
Uses object diagram syntax with numbered messages.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class CommunicationDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam objectBackgroundColor #D6EAF8
skinparam objectBorderColor #2980B9
skinparam shadowing true
"""

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No participants for communication diagram.")

        lines = []
        lines.append(f"title {context.system_name} — Communication Diagram")
        lines.append("")

        # Objects (participants)
        participants = context.classes[:8]
        for cls in participants:
            lines.append(f'object "{cls.name}" as {cls.name}')

        lines.append("")

        # Numbered messages between objects
        msg_num = 1
        rendered = set()

        # From explicit messages
        if context.messages:
            for msg in sorted(context.messages, key=lambda m: m.order):
                key = f"{msg.sender}:{msg.receiver}"
                if key not in rendered:
                    rendered.add(key)
                    lines.append(f'{msg.sender} --> {msg.receiver} : "{msg_num}: {msg.content}"')
                    msg_num += 1
        else:
            # From relationships
            participant_names = {c.name for c in participants}
            for rel in context.relationships:
                if rel.source in participant_names and rel.target in participant_names:
                    key = f"{rel.source}:{rel.target}"
                    if key not in rendered:
                        rendered.add(key)
                        label = rel.label or rel.rel_type
                        lines.append(f'{rel.source} --> {rel.target} : "{msg_num}: {label}()"')
                        msg_num += 1

        # If still no messages, generate from methods
        if msg_num == 1:
            for cls in participants:
                for method in cls.methods[:1]:
                    for other in participants:
                        if other.name != cls.name:
                            lines.append(f'{cls.name} --> {other.name} : "{msg_num}: {method.name}()"')
                            msg_num += 1
                            break

        content = "\n".join(lines)
        return self._wrap(content)
