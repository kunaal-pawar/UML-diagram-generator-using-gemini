"""
Deployment Diagram Generator — PlantUML deployment diagram.
"""

from models.uml_models import UMLContext
from generators.base_generator import BaseGenerator


class DeploymentDiagramGenerator(BaseGenerator):

    SKINPARAM = """
skinparam defaultFontName "Segoe UI"
skinparam defaultFontSize 13
skinparam nodeBackgroundColor #EBDEF0
skinparam nodeBorderColor #8E44AD
skinparam artifactBackgroundColor #FFFFFF
skinparam artifactBorderColor #95A5A6
skinparam shadowing true
"""

    # Heuristic mapping of class names to deployment nodes
    NODE_MAP = {
        'user': 'Web Server',
        'admin': 'Web Server',
        'customer': 'Web Server',
        'client': 'Web Server',
        'product': 'Database Server',
        'order': 'Database Server',
        'item': 'Database Server',
        'data': 'Database Server',
        'cart': 'Application Server',
        'checkout': 'Application Server',
        'service': 'Application Server',
        'payment': 'Payment Gateway',
        'gateway': 'External Service',
        'notification': 'Notification Service',
        'email': 'Email Server',
        'api': 'API Server',
    }

    def generate(self, context: UMLContext) -> str:
        if not context.classes:
            return self._error_output("No nodes extracted for deployment diagram.")

        lines = []
        lines.append(f"title {context.system_name} — Deployment Diagram")
        lines.append("")

        # Map classes to deployment nodes
        node_groups = self._map_to_nodes(context)

        for node_type, classes in node_groups.items():
            safe_node = node_type.replace(" ", "_")
            lines.append(f'node "{node_type}" as {safe_node} {{')

            for cls in classes:
                lines.append(f'  artifact "{cls.name}" as {cls.name}_art')

            lines.append("}")
            lines.append("")

        # Connections between nodes
        connected = set()
        for rel in context.relationships:
            src_node = self._get_node_for_class(rel.source, context)
            tgt_node = self._get_node_for_class(rel.target, context)

            if src_node and tgt_node and src_node != tgt_node:
                key = f"{src_node}:{tgt_node}"
                if key not in connected:
                    connected.add(key)
                    src_safe = src_node.replace(" ", "_")
                    tgt_safe = tgt_node.replace(" ", "_")
                    lines.append(f"{src_safe} --> {tgt_safe} : <<{rel.rel_type}>>")

        content = "\n".join(lines)
        return self._wrap(content)

    def _map_to_nodes(self, context: UMLContext) -> dict:
        """Map classes to deployment node types."""
        node_groups = {}

        for cls in context.classes:
            node_type = self._classify_node(cls.name)
            if node_type not in node_groups:
                node_groups[node_type] = []
            node_groups[node_type].append(cls)

        return node_groups

    def _classify_node(self, class_name: str) -> str:
        """Classify a class into a deployment node type."""
        lower = class_name.lower()
        for keyword, node_type in self.NODE_MAP.items():
            if keyword in lower:
                return node_type
        return "Application Server"

    def _get_node_for_class(self, class_name: str, context: UMLContext) -> str:
        """Get the deployment node type for a class."""
        return self._classify_node(class_name)
