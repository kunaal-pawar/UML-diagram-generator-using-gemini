"""
UML Data Models — Dataclasses for all UML entities.
These serve as the structured intermediate representation (IR)
between parsing and diagram generation.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


@dataclass
class UMLAttribute:
    """A single class attribute."""
    name: str
    type: str = "string"
    visibility: str = "-"          # - private, + public, # protected

    def to_plantuml(self) -> str:
        return f"{self.visibility} {self.name}: {self.type}"


@dataclass
class UMLMethod:
    """A single class method."""
    name: str
    params: List[str] = field(default_factory=list)
    return_type: str = "void"
    visibility: str = "+"

    def to_plantuml(self) -> str:
        param_str = ", ".join(self.params)
        return f"{self.visibility} {self.name}({param_str})"


@dataclass
class UMLClass:
    """A UML class with its attributes, methods, and stereotype."""
    name: str
    attributes: List[UMLAttribute] = field(default_factory=list)
    methods: List[UMLMethod] = field(default_factory=list)
    stereotype: str = ""            # "interface", "abstract", "enum", ""
    confidence: float = 1.0

    def is_empty(self) -> bool:
        return len(self.attributes) == 0 and len(self.methods) == 0


@dataclass
class Relationship:
    """A relationship between two UML entities."""
    source: str
    target: str
    rel_type: str                   # association, aggregation, composition, inheritance, dependency
    label: str = ""
    multiplicity_src: str = ""
    multiplicity_tgt: str = ""
    confidence: float = 1.0

    # PlantUML arrow mapping
    ARROWS = {
        "association": "--",
        "aggregation": "o--",
        "composition": "*--",
        "inheritance": "--|>",
        "dependency": "..>",
        "realization": "..|>",
    }

    def to_plantuml(self) -> str:
        arrow = self.ARROWS.get(self.rel_type, "--")
        parts = []

        src = self.source
        tgt = self.target

        if self.multiplicity_src:
            src = f'{self.source} "{self.multiplicity_src}"'
        if self.multiplicity_tgt:
            tgt = f'"{self.multiplicity_tgt}" {self.target}'

        line = f"{src} {arrow} {tgt}"
        if self.label:
            line += f" : {self.label}"

        return line


@dataclass
class Actor:
    """An actor in a use case diagram."""
    name: str
    use_cases: List[str] = field(default_factory=list)
    is_primary: bool = True
    confidence: float = 1.0


@dataclass
class FlowStep:
    """A step in an activity/workflow diagram."""
    action: str
    step_type: str = "action"       # action, decision, fork, join, start, end
    condition: str = ""             # for decision nodes
    yes_branch: List['FlowStep'] = field(default_factory=list)
    no_branch: List['FlowStep'] = field(default_factory=list)


@dataclass
class Message:
    """A message in a sequence diagram."""
    sender: str
    receiver: str
    content: str
    msg_type: str = "sync"          # sync, async, return
    order: int = 0


@dataclass
class StateTransition:
    """A state transition in a state diagram."""
    from_state: str
    to_state: str
    trigger: str = ""
    guard: str = ""


@dataclass
class UMLContext:
    """
    Complete extracted context — single object passed through
    the pipeline from parsers → validators → generators.
    """
    classes: List[UMLClass] = field(default_factory=list)
    relationships: List[Relationship] = field(default_factory=list)
    actors: List[Actor] = field(default_factory=list)
    flow_steps: List[FlowStep] = field(default_factory=list)
    messages: List[Message] = field(default_factory=list)
    state_transitions: List[StateTransition] = field(default_factory=list)
    raw_text: str = ""
    system_name: str = "System"
    confidence: float = 1.0
    warnings: List[str] = field(default_factory=list)

    def get_class(self, name: str) -> Optional[UMLClass]:
        """Find a class by name (case-insensitive)."""
        for cls in self.classes:
            if cls.name.lower() == name.lower():
                return cls
        return None

    def class_names(self) -> List[str]:
        return [c.name for c in self.classes]
