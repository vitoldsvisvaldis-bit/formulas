// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Constraint Orchestration Engine
Conflict resolution and multi-objective optimization for autonomous control
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import datetime
import json
from system_state import SystemState, Constraint, Recommendation


class ObjectiveType(Enum):
    """Cultivation objectives"""
    MAXIMIZE_GROWTH = "maximize_growth"
    MAXIMIZE_YIELD = "maximize_yield"
    MAXIMIZE_QUALITY = "maximize_quality"
    MINIMIZE_DISEASE = "minimize_disease"
    MINIMIZE_ENERGY = "minimize_energy"
    MINIMIZE_WATER = "minimize_water"
    MINIMIZE_COST = "minimize_cost"
    MAXIMIZE_RESILIENCE = "maximize_resilience"


class ConstraintPriority(Enum):
    """Constraint priority levels"""
    MUST_HAVE = 10  # Hard constraint, cannot violate
    CRITICAL = 8    # Should not violate
    HIGH = 6        # Prefer to satisfy
    MEDIUM = 4      # Nice to satisfy
    LOW = 2         # Can often ignore


@dataclass
class Objective:
    """Single cultivation objective"""
    
    objective_type: ObjectiveType
    weight: float = 1.0  # Relative importance (0-1)
    target_value: Optional[float] = None
    
    def to_dict(self) -> Dict:
        return {
            "objective_type": self.objective_type.value,
            "weight": self.weight,
            "target_value": self.target_value,
        }


@dataclass
class ConflictAnalysis:
    """Analysis of objective/constraint conflicts"""
    
    objective_pairs: List[Tuple[str, str, str]] = field(default_factory=list)
    # (objective_a, objective_b, conflict_type: synergistic/antagonistic/independent)
    
    constraint_violations: List[Tuple[str, str]] = field(default_factory=list)
    # (constraint_name, violated_reason)
    
    total_conflict_score: float = 0.0  # 0-1, how much conflict exists
    
    def to_dict(self) -> Dict:
        return {
            "objective_pairs": self.objective_pairs,
            "constraint_violations": self.constraint_violations,
            "total_conflict_score": self.total_conflict_score,
        }


@dataclass
class ResolutionDecision:
    """Decision to resolve a conflict"""
    
    decision_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # What's being decided
    conflict_description: str = ""
    affected_objectives: List[str] = field(default_factory=list)
    affected_constraints: List[str] = field(default_factory=list)
    
    # The decision
    chosen_action: str = ""
    priority_rationale: str = ""
    
    # Outcome
    expected_outcome: str = ""
    confidence: float = 0.7
    
    # Trade-offs
    sacrificed_objectives: List[str] = field(default_factory=list)
    preserved_constraints: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "decision_id": self.decision_id,
            "timestamp": self.timestamp.isoformat(),
            "conflict_description": self.conflict_description,
            "affected_objectives": self.affected_objectives,
            "affected_constraints": self.affected_constraints,
            "chosen_action": self.chosen_action,
            "priority_rationale": self.priority_rationale,
            "expected_outcome": self.expected_outcome,
            "confidence": self.confidence,
            "sacrificed_objectives": self.sacrificed_objectives,
            "preserved_constraints": self.preserved_constraints,
        }


class ConstraintOrchestrationEngine:
    """Manages conflicting objectives and constraints"""
    
    def __init__(self):
        self.objectives: List[Objective] = []
        self.constraints: List[Constraint] = []
        self.decisions: List[ResolutionDecision] = []
        self.conflict_history: List[ConflictAnalysis] = []
    
    def set_objectives(self, objectives: List[Objective]) -> None:
        """Configure operational objectives"""
        self.objectives = objectives
    
    def set_constraints(self, constraints: List[Constraint]) -> None:
        """Configure system constraints"""
        self.constraints = constraints
    
    def add_constraint(self, constraint: Constraint) -> None:
        """Add a constraint"""
        self.constraints.append(constraint)
    
    def analyze_conflicts(self, state: SystemState) -> ConflictAnalysis:
        """Analyze conflicts between objectives and constraints"""
        analysis = ConflictAnalysis()
        
        # Check for objective conflicts
        analysis.objective_pairs = self._identify_objective_conflicts()
        
        # Check for constraint violations
        analysis.constraint_violations = self._check_constraint_violations(state)
        
        # Calculate total conflict
        analysis.total_conflict_score = self._calculate_conflict_score(analysis)
        
        self.conflict_history.append(analysis)
        
        return analysis
    
    def _identify_objective_conflicts(self) -> List[Tuple[str, str, str]]:
        """Identify incompatible objectives"""
        conflicts = []
        
        # Known conflict matrix
        conflict_matrix = {
            (ObjectiveType.MAXIMIZE_GROWTH, ObjectiveType.MINIMIZE_ENERGY): "antagonistic",
            (ObjectiveType.MAXIMIZE_GROWTH, ObjectiveType.MINIMIZE_WATER): "antagonistic",
            (ObjectiveType.MAXIMIZE_QUALITY, ObjectiveType.MAXIMIZE_YIELD): "antagonistic",
            (ObjectiveType.MINIMIZE_DISEASE, ObjectiveType.MAXIMIZE_GROWTH): "antagonistic",
            (ObjectiveType.MINIMIZE_COST, ObjectiveType.MAXIMIZE_QUALITY): "antagonistic",
        }
        
        for i, obj_a in enumerate(self.objectives):
            for obj_b in self.objectives[i+1:]:
                key = (obj_a.objective_type, obj_b.objective_type)
                rev_key = (obj_b.objective_type, obj_a.objective_type)
                
                if key in conflict_matrix:
                    conflicts.append((
                        obj_a.objective_type.value,
                        obj_b.objective_type.value,
                        conflict_matrix[key]
                    ))
                elif rev_key in conflict_matrix:
                    conflicts.append((
                        obj_a.objective_type.value,
                        obj_b.objective_type.value,
                        conflict_matrix[rev_key]
                    ))
        
        return conflicts
    
    def _check_constraint_violations(self, state: SystemState) -> List[Tuple[str, str]]:
        """Check which constraints are violated"""
        violations = []
        
        for constraint in self.constraints:
            if not constraint.is_satisfied():
                reason = (
                    f"Current value {constraint.current_value:.2f} outside "
                    f"range {constraint.target_range[0]:.2f}-{constraint.target_range[1]:.2f}"
                )
                violations.append((constraint.constraint_name, reason))
        
        return violations
    
    def _calculate_conflict_score(self, analysis: ConflictAnalysis) -> float:
        """Calculate overall conflict intensity (0-1)"""
        score = 0.0
        
        # Objective conflicts contribute equally
        score += len(analysis.objective_pairs) * 0.1
        
        # Constraint violations are more serious
        score += len(analysis.constraint_violations) * 0.3
        
        return min(1.0, score)
    
    def orchestrate_decision(
        self,
        state: SystemState,
        conflict: ConflictAnalysis
    ) -> Optional[ResolutionDecision]:
        """Generate decision to resolve conflicts"""
        
        if not conflict.constraint_violations and not conflict.objective_pairs:
            return None  # No conflict to resolve
        
        decision = ResolutionDecision(
            decision_id=f"orch_{len(self.decisions)}",
            conflict_description=self._describe_conflict(conflict),
        )
        
        # Priority: hard constraints > critical constraints > objectives
        if conflict.constraint_violations:
            decision = self._resolve_constraint_violations(conflict, decision)
        else:
            decision = self._resolve_objective_conflicts(conflict, decision)
        
        self.decisions.append(decision)
        return decision
    
    def _describe_conflict(self, conflict: ConflictAnalysis) -> str:
        """Create description of conflict"""
        descriptions = []
        
        if conflict.objective_pairs:
            descriptions.append(
                f"{len(conflict.objective_pairs)} conflicting objectives"
            )
        
        if conflict.constraint_violations:
            descriptions.append(
                f"{len(conflict.constraint_violations)} violated constraints"
            )
        
        return " + ".join(descriptions)
    
    def _resolve_constraint_violations(
        self,
        conflict: ConflictAnalysis,
        decision: ResolutionDecision
    ) -> ResolutionDecision:
        """Resolve by prioritizing constraints"""
        
        decision.affected_constraints = [v[0] for v in conflict.constraint_violations]
        
        # Find hardest constraints to violate
        hard_violations = [
            (name, reason) for name, reason in conflict.constraint_violations
            if any(
                c.constraint_name == name and c.hard_constraint
                for c in self.constraints
            )
        ]
        
        if hard_violations:
            decision.chosen_action = "Prioritize hard constraint restoration"
            decision.priority_rationale = (
                "Hard constraints must never be violated - these are safety/critical limits"
            )
            decision.sacrificed_objectives = [
                obj.objective_type.value for obj in self.objectives
                if obj.weight < 0.5  # Sacrifice lower priority objectives
            ]
        else:
            decision.chosen_action = "Soft constraint violation mitigation"
            decision.priority_rationale = "Minimize soft constraint violations"
        
        decision.expected_outcome = "Restore system to valid constraint space"
        decision.confidence = 0.8
        
        return decision
    
    def _resolve_objective_conflicts(
        self,
        conflict: ConflictAnalysis,
        decision: ResolutionDecision
    ) -> ResolutionDecision:
        """Resolve by prioritizing objectives"""
        
        decision.affected_objectives = [
            pair[0] for pair in conflict.objective_pairs
        ]
        
        # Sort objectives by weight
        sorted_objs = sorted(self.objectives, key=lambda o: o.weight, reverse=True)
        
        if sorted_objs:
            decision.chosen_action = (
                f"Prioritize {sorted_objs[0].objective_type.value}"
            )
            decision.priority_rationale = (
                "Weighted objective prioritization: higher weight objectives take precedence"
            )
            decision.preserved_constraints = [
                sorted_objs[0].objective_type.value
            ]
            decision.sacrificed_objectives = [
                obj.objective_type.value
                for obj in sorted_objs[1:]
                if obj.weight < sorted_objs[0].weight * 0.7
            ]
        
        decision.expected_outcome = "Maximize priority objective while minimizing other impacts"
        decision.confidence = 0.7
        
        return decision
    
    def generate_recommendations(
        self,
        state: SystemState,
        conflict: ConflictAnalysis
    ) -> List[Recommendation]:
        """Generate recommendations to resolve conflicts"""
        
        recommendations = []
        
        # If high VPD AND dryback in flowering: reduce light to lower transpiration
        if self._detect_pattern_vpd_dryback_conflict(state):
            rec = Recommendation(
                recommendation_id="reduce_light_vpd_dryback",
                action="Reduce light intensity by 10-15%",
                reasoning="High VPD + dryback conflict: reduce transpiration demand",
                confidence=0.75,
                priority=8,
                expected_outcome="Lower transpiration rate will reduce dryback pressure",
                estimated_impact=0.6,
                timing="immediate"
            )
            recommendations.append(rec)
        
        # If energy constrained AND growth objective: defer non-critical cooling
        if self._detect_pattern_energy_growth_conflict(state):
            rec = Recommendation(
                recommendation_id="defer_cooling_energy_limit",
                action="Reduce cooling setpoint by 1-2°C",
                reasoning="Energy constraint limiting growth objective",
                confidence=0.65,
                priority=6,
                expected_outcome="Reduce energy demand while maintaining acceptable conditions",
                estimated_impact=0.4,
                timing="soon"
            )
            recommendations.append(rec)
        
        # If disease risk AND humidity control needed: increase ventilation
        if self._detect_pattern_disease_humidity_conflict(state):
            rec = Recommendation(
                recommendation_id="increase_ventilation_disease_prevention",
                action="Increase air circulation 20-30%",
                reasoning="Prevent fungal infection through enhanced air movement",
                confidence=0.7,
                priority=7,
                expected_outcome="Reduce leaf wetness and fungal infection risk",
                estimated_impact=0.5,
                timing="soon"
            )
            recommendations.append(rec)
        
        return recommendations
    
    def _detect_pattern_vpd_dryback_conflict(self, state: SystemState) -> bool:
        """Detect high VPD + significant dryback"""
        return (
            state.climate_state.vpd > 1.6 and
            state.rootzone_state.dryback_percentage > 35
        )
    
    def _detect_pattern_energy_growth_conflict(self, state: SystemState) -> bool:
        """Detect energy constraint conflicting with growth"""
        return (
            state.energy_state.mode == "reduced" and
            any(obj.objective_type == ObjectiveType.MAXIMIZE_GROWTH for obj in self.objectives)
        )
    
    def _detect_pattern_disease_humidity_conflict(self, state: SystemState) -> bool:
        """Detect pathogen pressure with high humidity"""
        return (
            state.climate_state.humidity > 80 and
            state.health_state.disease_resistance < 0.6
        )
    
    def get_decision_history(self, hours: int = 24) -> List[ResolutionDecision]:
        """Get recent decisions"""
        cutoff = datetime.utcnow().timestamp() - (hours * 3600)
        return [
            d for d in self.decisions
            if d.timestamp.timestamp() > cutoff
        ]
    
    def get_conflict_summary(self) -> Dict:
        """Get summary of conflict patterns"""
        if not self.conflict_history:
            return {"status": "no_conflicts"}
        
        recent = self.conflict_history[-100:]  # Last 100 analyses
        
        return {
            "total_analyses": len(recent),
            "avg_conflict_score": sum(c.total_conflict_score for c in recent) / len(recent),
            "most_common_violations": self._get_most_common_violations(recent),
            "most_common_conflicts": self._get_most_common_conflicts(recent),
        }
    
    def _get_most_common_violations(self, history: List[ConflictAnalysis]) -> List[str]:
        """Get most frequently violated constraints"""
        violation_counts = {}
        
        for analysis in history:
            for name, _ in analysis.constraint_violations:
                violation_counts[name] = violation_counts.get(name, 0) + 1
        
        return sorted(
            violation_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
    
    def _get_most_common_conflicts(self, history: List[ConflictAnalysis]) -> List[str]:
        """Get most frequent objective conflicts"""
        conflict_counts = {}
        
        for analysis in history:
            for pair in analysis.objective_pairs:
                key = tuple(sorted([pair[0], pair[1]]))
                conflict_counts[key] = conflict_counts.get(key, 0) + 1
        
        return sorted(
            conflict_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
