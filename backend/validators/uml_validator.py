"""
UML Validator — Pre-generation validation with confidence scoring.

Validates:
- No empty classes (must have ≥1 attribute or method)
- No orphan relationships (both endpoints must exist as classes)
- No duplicate entities
- No self-referencing relationships (unless explicitly intended)
- Confidence scoring for all extracted elements
"""

import logging
from typing import List, Dict, Set

from models.uml_models import UMLContext, UMLClass, Relationship, Actor

logger = logging.getLogger(__name__)


class UMLValidator:
    """Validates and cleans extracted UML data before diagram generation."""

    def validate(self, context: UMLContext) -> UMLContext:
        """
        Run all validations on UMLContext. Mutates and returns the same object.
        Adds warnings for issues found.
        """
        logger.info("Validating extracted UML data...")

        self._deduplicate_classes(context)
        self._validate_classes(context)
        self._validate_relationships(context)
        self._validate_actors(context)
        self._compute_confidence(context)

        logger.info(
            f"Validation complete: {len(context.classes)} classes, "
            f"{len(context.relationships)} relationships, "
            f"{len(context.warnings)} warnings, "
            f"confidence={context.confidence:.2f}"
        )

        return context

    def _deduplicate_classes(self, context: UMLContext):
        """Remove duplicate classes (case-insensitive + singular/plural)."""
        seen: Dict[str, UMLClass] = {}
        unique = []

        def _normalize(name: str) -> str:
            """Normalize a class name for deduplication (singular, lowercase)."""
            lower = name.lower()
            # Remove trailing 's' for plural forms (but not for short words like 'bus')
            if lower.endswith('s') and len(lower) > 3 and not lower.endswith('ss'):
                return lower[:-1]
            return lower

        for cls in context.classes:
            key = _normalize(cls.name)
            if key in seen:
                # Merge: keep the one with more content, prefer singular name
                existing = seen[key]
                if len(cls.attributes) > len(existing.attributes):
                    existing.attributes = cls.attributes
                if len(cls.methods) > len(existing.methods):
                    existing.methods = cls.methods
                if cls.stereotype and not existing.stereotype:
                    existing.stereotype = cls.stereotype
                if cls.confidence > existing.confidence:
                    existing.confidence = cls.confidence
                # Prefer shorter (singular) name
                if len(cls.name) < len(existing.name):
                    existing.name = cls.name
            else:
                seen[key] = cls
                unique.append(cls)

        removed = len(context.classes) - len(unique)
        if removed > 0:
            context.warnings.append(f"Merged {removed} duplicate/plural class(es)")
        context.classes = unique

    def _validate_classes(self, context: UMLContext):
        """Validate individual classes."""
        valid_classes = []

        for cls in context.classes:
            # Check name validity
            if not cls.name or len(cls.name) < 2:
                context.warnings.append(f"Removed class with invalid name: '{cls.name}'")
                continue

            # Check for empty classes
            if cls.is_empty():
                context.warnings.append(
                    f"Class '{cls.name}' has no attributes or methods (low confidence)"
                )
                cls.confidence *= 0.5

            # Deduplicate attributes within a class
            seen_attrs: Set[str] = set()
            unique_attrs = []
            for attr in cls.attributes:
                key = attr.name.lower()
                if key not in seen_attrs:
                    seen_attrs.add(key)
                    unique_attrs.append(attr)
            cls.attributes = unique_attrs

            # Deduplicate methods within a class
            seen_methods: Set[str] = set()
            unique_methods = []
            for method in cls.methods:
                key = method.name.lower()
                if key not in seen_methods:
                    seen_methods.add(key)
                    unique_methods.append(method)
            cls.methods = unique_methods

            valid_classes.append(cls)

        context.classes = valid_classes

    def _validate_relationships(self, context: UMLContext):
        """Validate relationships against known classes."""
        # Build a lookup that handles singular/plural
        class_lookup: Dict[str, str] = {}
        for cls in context.classes:
            lower = cls.name.lower()
            class_lookup[lower] = cls.name
            class_lookup[lower + 's'] = cls.name  # plural → singular
            if lower.endswith('s') and len(lower) > 3:
                class_lookup[lower[:-1]] = cls.name  # singular from plural

        valid_rels = []
        seen: Set[str] = set()

        for rel in context.relationships:
            # Resolve names through lookup
            src = class_lookup.get(rel.source.lower(), '')
            tgt = class_lookup.get(rel.target.lower(), '')

            if not src:
                context.warnings.append(
                    f"Removed relationship: source '{rel.source}' not found in classes"
                )
                continue
            if not tgt:
                context.warnings.append(
                    f"Removed relationship: target '{rel.target}' not found in classes"
                )
                continue

            # Update names to resolved forms
            rel.source = src
            rel.target = tgt

            # No self-referencing
            if rel.source.lower() == rel.target.lower():
                context.warnings.append(
                    f"Removed self-referencing relationship on '{rel.source}'"
                )
                continue

            # No duplicates
            key = f"{rel.rel_type}:{rel.source.lower()}:{rel.target.lower()}"
            reverse_key = f"{rel.rel_type}:{rel.target.lower()}:{rel.source.lower()}"
            if key in seen or reverse_key in seen:
                continue
            seen.add(key)

            # Validate relationship type
            valid_types = {'association', 'aggregation', 'composition', 'inheritance', 'dependency', 'realization'}
            if rel.rel_type not in valid_types:
                rel.rel_type = 'association'
                rel.confidence *= 0.7

            valid_rels.append(rel)

        context.relationships = valid_rels

    def _validate_actors(self, context: UMLContext):
        """Validate actors (dedup including singular/plural)."""
        seen: Dict[str, Actor] = {}
        valid_actors = []

        def _normalize_actor(name: str) -> str:
            lower = name.lower()
            if lower.endswith('s') and len(lower) > 3 and not lower.endswith('ss'):
                return lower[:-1]
            return lower

        for actor in context.actors:
            if not actor.name or len(actor.name) < 2:
                continue

            key = _normalize_actor(actor.name)
            if key in seen:
                # Merge use cases into the existing actor
                existing = seen[key]
                for uc in actor.use_cases:
                    if uc not in existing.use_cases:
                        existing.use_cases.append(uc)
                # Prefer shorter (singular) name
                if len(actor.name) < len(existing.name):
                    existing.name = actor.name
                continue
            seen[key] = actor

            # Deduplicate use cases
            actor.use_cases = list(dict.fromkeys(actor.use_cases))

            valid_actors.append(actor)

        context.actors = valid_actors

    def _compute_confidence(self, context: UMLContext):
        """Compute overall confidence score for the extraction."""
        scores = []

        # Class confidence
        if context.classes:
            class_scores = [cls.confidence for cls in context.classes]
            scores.append(sum(class_scores) / len(class_scores))

            # Bonus for classes having content
            content_ratio = sum(1 for c in context.classes if not c.is_empty()) / len(context.classes)
            scores.append(content_ratio)
        else:
            scores.append(0.1)

        # Relationship confidence
        if context.relationships:
            rel_scores = [rel.confidence for rel in context.relationships]
            scores.append(sum(rel_scores) / len(rel_scores))
        else:
            scores.append(0.3)

        # Penalty for warnings
        warning_penalty = max(0, 1.0 - len(context.warnings) * 0.05)
        scores.append(warning_penalty)

        context.confidence = sum(scores) / len(scores) if scores else 0.5

        if context.confidence < 0.5:
            context.warnings.append(
                f"Low overall confidence ({context.confidence:.2f}). "
                "Consider providing more detailed input text."
            )
