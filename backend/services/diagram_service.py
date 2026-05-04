"""
Diagram Service — Orchestrates the full pipeline:
  Input Text → LLM Parse → Validate → Generate PlantUML

This is the single entry point for the business logic layer.
"""

import logging
from typing import Dict, List, Any

from models.uml_models import (
    UMLContext, UMLClass, UMLAttribute, UMLMethod,
    Relationship, Actor, FlowStep, Message, StateTransition
)
from services.llm_parser_service import LLMParserService
from validators.uml_validator import UMLValidator
from generators import (
    ClassDiagramGenerator,
    UseCaseDiagramGenerator,
    SequenceDiagramGenerator,
    ActivityDiagramGenerator,
    StateDiagramGenerator,
    ComponentDiagramGenerator,
    DeploymentDiagramGenerator,
    ObjectDiagramGenerator,
    PackageDiagramGenerator,
    CommunicationDiagramGenerator,
)
from utils.text_utils import TextPreprocessor
from utils.plantuml_utils import PlantUMLEncoder

logger = logging.getLogger(__name__)


class DiagramService:
    """Orchestrates text → UML diagram pipeline."""

    DIAGRAM_TYPES = {
        'class_diagram':         ('Class Diagram',         'Shows class structure and relationships'),
        'usecase_diagram':       ('Use Case Diagram',      'Shows system functionality from user perspective'),
        'sequence_diagram':      ('Sequence Diagram',      'Shows object interactions over time'),
        'activity_diagram':      ('Activity Diagram',      'Shows workflow or process flow'),
        'state_diagram':         ('State Diagram',         'Shows object states and transitions'),
        'component_diagram':     ('Component Diagram',     'Shows system components and dependencies'),
        'deployment_diagram':    ('Deployment Diagram',    'Shows hardware and software deployment'),
        'object_diagram':        ('Object Diagram',        'Shows object instances at a point in time'),
        'package_diagram':       ('Package Diagram',       'Shows organization of system elements'),
        'communication_diagram': ('Communication Diagram', 'Shows object interactions with messages'),
    }

    def __init__(self):
        # Initialize LLM Parser
        self.llm_parser = LLMParserService()

        # Validator
        self.validator = UMLValidator()

        # Generators
        self.generators = {
            'class_diagram':         ClassDiagramGenerator(),
            'usecase_diagram':       UseCaseDiagramGenerator(),
            'sequence_diagram':      SequenceDiagramGenerator(),
            'activity_diagram':      ActivityDiagramGenerator(),
            'state_diagram':         StateDiagramGenerator(),
            'component_diagram':     ComponentDiagramGenerator(),
            'deployment_diagram':    DeploymentDiagramGenerator(),
            'object_diagram':        ObjectDiagramGenerator(),
            'package_diagram':       PackageDiagramGenerator(),
            'communication_diagram': CommunicationDiagramGenerator(),
        }

        # PlantUML encoder
        self.encoder = PlantUMLEncoder()

        logger.info("DiagramService initialized")

    def _dict_to_flowstep(self, step_dict: dict) -> FlowStep:
        step = FlowStep(
            action=step_dict.get('action', ''),
            step_type=step_dict.get('step_type', 'action'),
            condition=step_dict.get('condition', '')
        )
        if step_dict.get('yes_branch'):
            step.yes_branch = [self._dict_to_flowstep(s) for s in step_dict.get('yes_branch', []) if isinstance(s, dict)]
        if step_dict.get('no_branch'):
            step.no_branch = [self._dict_to_flowstep(s) for s in step_dict.get('no_branch', []) if isinstance(s, dict)]
        return step

    def process(self, text: str, api_key: str = None) -> Dict[str, Any]:
        """
        Full pipeline: text → parsed entities → validated → diagrams.
        """
        logger.info("Processing input text...")

        # 1. Preprocess
        clean_text = TextPreprocessor.preprocess(text)
        
        # 2. Parse via LLM
        try:
            parsed_data = self.llm_parser.parse(clean_text, api_key=api_key)
        except Exception as e:
            logger.error(f"Failed to parse via LLM: {e}")
            return {
                'success': False,
                'error': str(e)
            }

        system_name = parsed_data.get('system_name', 'System')
        logger.info(f"System name: {system_name}")

        # 3. Map dicts to Dataclasses safely
        classes = []
        raw_classes = parsed_data.get('classes') or []
        for c_dict in raw_classes:
            if not isinstance(c_dict, dict): continue
            
            attrs = []
            for a in (c_dict.get('attributes') or []):
                if isinstance(a, dict):
                    attrs.append(UMLAttribute(
                        name=a.get('name', 'attr'),
                        type=a.get('type', 'string'),
                        visibility=a.get('visibility', '-')
                    ))
                    
            meths = []
            for m in (c_dict.get('methods') or []):
                if isinstance(m, dict):
                    raw_params = m.get('params', [])
                    safe_params = []
                    for p in raw_params:
                        if isinstance(p, dict):
                            safe_params.append(f"{p.get('name', 'param')}: {p.get('type', 'Any')}")
                        else:
                            safe_params.append(str(p))
                    
                    meths.append(UMLMethod(
                        name=m.get('name', 'method'),
                        params=safe_params,
                        return_type=m.get('return_type', 'void'),
                        visibility=m.get('visibility', '+')
                    ))
            
            try:
                conf = float(c_dict.get('confidence', 1.0))
            except:
                conf = 1.0
                
            classes.append(UMLClass(
                name=c_dict.get('name', 'Unknown'),
                attributes=attrs,
                methods=meths,
                stereotype=c_dict.get('stereotype', ''),
                confidence=conf
            ))

        relationships = []
        for r in (parsed_data.get('relationships') or []):
            if isinstance(r, dict):
                try:
                    conf = float(r.get('confidence', 1.0))
                except:
                    conf = 1.0
                relationships.append(Relationship(
                    source=r.get('source', 'Unknown'),
                    target=r.get('target', 'Unknown'),
                    rel_type=r.get('rel_type', 'association'),
                    label=r.get('label', ''),
                    multiplicity_src=r.get('multiplicity_src', ''),
                    multiplicity_tgt=r.get('multiplicity_tgt', ''),
                    confidence=conf
                ))

        actors = []
        for a in (parsed_data.get('actors') or []):
            if isinstance(a, dict):
                try:
                    conf = float(a.get('confidence', 1.0))
                except:
                    conf = 1.0
                actors.append(Actor(
                    name=a.get('name', 'Unknown'),
                    use_cases=a.get('use_cases', []),
                    is_primary=a.get('is_primary', True),
                    confidence=conf
                ))
        
        flow_steps = []
        for f in (parsed_data.get('flow_steps') or []):
            if isinstance(f, dict):
                flow_steps.append(self._dict_to_flowstep(f))
        
        messages = []
        for m in (parsed_data.get('messages') or []):
            if isinstance(m, dict):
                try:
                    order = int(m.get('order', 0))
                except:
                    order = 0
                messages.append(Message(
                    sender=m.get('sender', 'Client'),
                    receiver=m.get('receiver', 'Server'),
                    content=m.get('content', 'message()'),
                    msg_type=m.get('msg_type', 'sync'),
                    order=order
                ))
                
        state_transitions = []
        for st in (parsed_data.get('state_transitions') or []):
            if isinstance(st, dict):
                state_transitions.append(StateTransition(
                    from_state=st.get('from_state', 'State1'),
                    to_state=st.get('to_state', 'State2'),
                    trigger=st.get('trigger', ''),
                    guard=st.get('guard', '')
                ))

        # FALLBACKS: Guarantee no diagram ever crashes due to empty data
        if not classes:
            classes.append(UMLClass(name="SystemComponent", attributes=[UMLAttribute(name="id", type="int")], methods=[]))
        if not relationships and len(classes) >= 1:
            relationships.append(Relationship(source=classes[0].name, target="Database", rel_type="association"))
            if len(classes) == 1:
                 classes.append(UMLClass(name="Database"))
        if not actors:
            actors.append(Actor(name="User", use_cases=["Interact with System"]))
        if not flow_steps:
            flow_steps.append(FlowStep(action="Start Process", step_type="start"))
            flow_steps.append(FlowStep(action="End Process", step_type="end"))
        if not messages:
            messages.append(Message(sender="Client", receiver="Server", content="request()"))
        if not state_transitions:
            state_transitions.append(StateTransition(from_state="Idle", to_state="Active", trigger="start()"))

        # 4. Build context
        context = UMLContext(
            classes=classes,
            relationships=relationships,
            actors=actors,
            flow_steps=flow_steps,
            messages=messages,
            state_transitions=state_transitions,
            raw_text=clean_text,
            system_name=system_name,
        )

        # 5. Validate
        context = self.validator.validate(context)

        # 6. Generate all diagram types
        diagrams = {}
        for diagram_id, generator in self.generators.items():
            try:
                plantuml_text = generator.generate(context)
                encoded = self.encoder.encode(plantuml_text)
                diagrams[diagram_id] = {
                    'plantuml': plantuml_text,
                    'svg_url': self.encoder.get_svg_url(encoded),
                    'png_url': self.encoder.get_png_url(encoded),
                }
            except Exception as e:
                logger.error(f"Error generating {diagram_id}: {e}", exc_info=True)
                error_puml = f"@startuml\nnote \"Error generating {diagram_id}: {str(e)}\" as N1\n@enduml"
                encoded = self.encoder.encode(error_puml)
                diagrams[diagram_id] = {
                    'plantuml': error_puml,
                    'svg_url': self.encoder.get_svg_url(encoded),
                    'png_url': self.encoder.get_png_url(encoded),
                }

        # 7. Build response
        return {
            'success': True,
            'diagrams': diagrams,
            'classes': [
                {
                    'name': c.name,
                    'attributes': [a.to_plantuml() for a in c.attributes],
                    'methods': [m.to_plantuml() for m in c.methods],
                    'stereotype': c.stereotype,
                    'confidence': c.confidence,
                }
                for c in context.classes
            ],
            'relationships': [
                {
                    'source': r.source,
                    'target': r.target,
                    'type': r.rel_type,
                    'label': r.label,
                    'multiplicity_src': r.multiplicity_src,
                    'multiplicity_tgt': r.multiplicity_tgt,
                    'confidence': r.confidence,
                }
                for r in context.relationships
            ],
            'actors': [
                {
                    'name': a.name,
                    'use_cases': a.use_cases,
                    'is_primary': a.is_primary,
                }
                for a in context.actors
            ],
            'confidence': context.confidence,
            'warnings': context.warnings,
            'system_name': context.system_name,
        }

    def get_diagram_types(self) -> List[Dict[str, str]]:
        """Get list of available diagram types."""
        return [
            {'id': did, 'name': info[0], 'description': info[1]}
            for did, info in self.DIAGRAM_TYPES.items()
        ]

    def get_example_text(self) -> str:
        """Get example requirement text."""
        return (
            "The University System manages students and courses. "
            "A student has a name, email, and student ID. "
            "Students can enroll in courses and view grades. "
            "A course has a title, code, and credit hours. "
            "Professors teach courses. Each professor has a name and department. "
            "The registrar manages enrollment. "
            "Enrollment depends on available seats."
        )
