# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Configurable Rule Engine
Hot-loadable automation rules for autonomous control
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum
from datetime import datetime, timedelta
import json
from system_state import SystemState


class ConditionOperator(Enum):
    """Condition operators"""
    EQUALS = "eq"
    NOT_EQUALS = "ne"
    GREATER_THAN = "gt"
    LESS_THAN = "lt"
    GREATER_EQUAL = "gte"
    LESS_EQUAL = "lte"
    IN_RANGE = "in_range"
    OUT_OF_RANGE = "out_of_range"
    AND = "and"
    OR = "or"


class ActionType(Enum):
    """Action types"""
    SET_SETPOINT = "set_setpoint"
    ADJUST_VALUE = "adjust_value"
    TRIGGER_SYSTEM = "trigger_system"
    SEND_ALERT = "send_alert"
    LOG_EVENT = "log_event"
    EXECUTE_COMMAND = "execute_command"


class RuleSeverity(Enum):
    """Rule severity levels"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Condition:
    """Single condition in a rule"""
    
    metric_path: str  # e.g., "climate_state.vpd" or "stress_state.overall_stress"
    operator: ConditionOperator
    value: Any  # Threshold value(s)
    
    description: str = ""
    
    def evaluate(self, state: SystemState) -> bool:
        """Evaluate condition against state"""
        try:
            metric_value = self._get_metric_from_state(state)
            
            if self.operator == ConditionOperator.EQUALS:
                return metric_value == self.value
            elif self.operator == ConditionOperator.NOT_EQUALS:
                return metric_value != self.value
            elif self.operator == ConditionOperator.GREATER_THAN:
                return metric_value > self.value
            elif self.operator == ConditionOperator.LESS_THAN:
                return metric_value < self.value
            elif self.operator == ConditionOperator.GREATER_EQUAL:
                return metric_value >= self.value
            elif self.operator == ConditionOperator.LESS_EQUAL:
                return metric_value <= self.value
            elif self.operator == ConditionOperator.IN_RANGE:
                min_val, max_val = self.value
                return min_val <= metric_value <= max_val
            elif self.operator == ConditionOperator.OUT_OF_RANGE:
                min_val, max_val = self.value
                return metric_value < min_val or metric_value > max_val
            else:
                return False
        except Exception as e:
            print(f"Error evaluating condition: {e}")
            return False
    
    def _get_metric_from_state(self, state: SystemState) -> Any:
        """Navigate state object to get metric value"""
        parts = self.metric_path.split(".")
        value = state
        
        for part in parts:
            if hasattr(value, part):
                value = getattr(value, part)
            elif isinstance(value, dict) and part in value:
                value = value[part]
            else:
                raise KeyError(f"Cannot find metric {self.metric_path}")
        
        return value
    
    def to_dict(self) -> Dict:
        return {
            "metric_path": self.metric_path,
            "operator": self.operator.value,
            "value": self.value,
            "description": self.description,
        }


@dataclass
class Action:
    """Single action to execute"""
    
    action_type: ActionType
    target: str  # What to target (e.g., "light_ppfd", "irrigation")
    value: Any  # Value to set/adjust
    
    description: str = ""
    cooldown_seconds: int = 60  # Minimum time between executions
    
    def to_dict(self) -> Dict:
        return {
            "action_type": self.action_type.value,
            "target": self.target,
            "value": self.value,
            "description": self.description,
            "cooldown_seconds": self.cooldown_seconds,
        }


@dataclass
class Rule:
    """Single automation rule"""
    
    rule_id: str
    rule_name: str
    description: str = ""
    
    # Conditions
    conditions: List[Condition] = field(default_factory=list)
    condition_logic: str = "all"  # "all" (AND) or "any" (OR)
    
    # Actions
    actions: List[Action] = field(default_factory=list)
    
    # Metadata
    severity: RuleSeverity = RuleSeverity.INFO
    priority: int = 5  # 1-10, higher = more important
    
    enabled: bool = True
    
    # Tracking
    last_triggered: Optional[datetime] = None
    trigger_count: int = 0
    cooldown_seconds: int = 300  # Minimum time between rule triggers
    
    # Limits
    max_triggers_per_hour: Optional[int] = None
    
    def evaluate(self, state: SystemState) -> bool:
        """Check if rule conditions are met"""
        if not self.enabled:
            return False
        
        if not self.conditions:
            return False
        
        # Check cooldown
        if self.last_triggered:
            elapsed = (datetime.utcnow() - self.last_triggered).total_seconds()
            if elapsed < self.cooldown_seconds:
                return False
        
        # Evaluate conditions
        if self.condition_logic == "all":
            return all(cond.evaluate(state) for cond in self.conditions)
        elif self.condition_logic == "any":
            return any(cond.evaluate(state) for cond in self.conditions)
        else:
            return False
    
    def execute(self) -> List[str]:
        """Get action descriptions for execution"""
        self.last_triggered = datetime.utcnow()
        self.trigger_count += 1
        
        return [action.description or f"{action.action_type.value}: {action.target}" 
                for action in self.actions]
    
    def to_dict(self) -> Dict:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "description": self.description,
            "conditions": [c.to_dict() for c in self.conditions],
            "condition_logic": self.condition_logic,
            "actions": [a.to_dict() for a in self.actions],
            "severity": self.severity.value,
            "priority": self.priority,
            "enabled": self.enabled,
            "last_triggered": self.last_triggered.isoformat() if self.last_triggered else None,
            "trigger_count": self.trigger_count,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Rule":
        """Create rule from dictionary"""
        conditions = [
            Condition(
                metric_path=c["metric_path"],
                operator=ConditionOperator(c["operator"]),
                value=c["value"],
                description=c.get("description", "")
            )
            for c in data.get("conditions", [])
        ]
        
        actions = [
            Action(
                action_type=ActionType(a["action_type"]),
                target=a["target"],
                value=a["value"],
                description=a.get("description", ""),
                cooldown_seconds=a.get("cooldown_seconds", 60)
            )
            for a in data.get("actions", [])
        ]
        
        return cls(
            rule_id=data["rule_id"],
            rule_name=data["rule_name"],
            description=data.get("description", ""),
            conditions=conditions,
            condition_logic=data.get("condition_logic", "all"),
            actions=actions,
            severity=RuleSeverity(data.get("severity", "info")),
            priority=data.get("priority", 5),
            enabled=data.get("enabled", True),
        )


class RuleEngine:
    """Execute rules against system state"""
    
    def __init__(self):
        self.rules: List[Rule] = []
        self.execution_history: List[Dict] = []
    
    def add_rule(self, rule: Rule) -> None:
        """Add rule to engine"""
        self.rules.append(rule)
    
    def remove_rule(self, rule_id: str) -> None:
        """Remove rule by ID"""
        self.rules = [r for r in self.rules if r.rule_id != rule_id]
    
    def enable_rule(self, rule_id: str) -> None:
        """Enable a rule"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                rule.enabled = True
    
    def disable_rule(self, rule_id: str) -> None:
        """Disable a rule"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                rule.enabled = False
    
    def evaluate_all(self, state: SystemState) -> List[Rule]:
        """Evaluate all rules against state"""
        triggered = []
        
        # Sort by priority (higher first)
        sorted_rules = sorted(self.rules, key=lambda r: r.priority, reverse=True)
        
        for rule in sorted_rules:
            if rule.evaluate(state):
                triggered.append(rule)
                
                # Log execution
                self.execution_history.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "rule_id": rule.rule_id,
                    "rule_name": rule.rule_name,
                    "actions": rule.execute(),
                })
        
        return triggered
    
    def get_triggered_actions(self, state: SystemState) -> List[Dict]:
        """Get all actions to execute"""
        triggered = self.evaluate_all(state)
        
        actions = []
        for rule in triggered:
            for action in rule.actions:
                actions.append({
                    "rule_id": rule.rule_id,
                    "rule_name": rule.rule_name,
                    "action": action.to_dict(),
                    "priority": rule.priority,
                })
        
        # Sort by priority
        actions.sort(key=lambda a: a["priority"], reverse=True)
        
        return actions
    
    def get_execution_history(self, hours: int = 1) -> List[Dict]:
        """Get recent rule executions"""
        cutoff = datetime.utcnow().timestamp() - (hours * 3600)
        
        return [
            h for h in self.execution_history
            if datetime.fromisoformat(h["timestamp"]).timestamp() > cutoff
        ]
    
    def get_rule_stats(self) -> Dict:
        """Get rule engine statistics"""
        return {
            "total_rules": len(self.rules),
            "enabled_rules": len([r for r in self.rules if r.enabled]),
            "disabled_rules": len([r for r in self.rules if not r.enabled]),
            "total_executions": len(self.execution_history),
            "rules_by_priority": self._get_priority_distribution(),
        }
    
    def _get_priority_distribution(self) -> Dict[int, int]:
        """Get distribution of rules by priority"""
        dist = {}
        for rule in self.rules:
            dist[rule.priority] = dist.get(rule.priority, 0) + 1
        return dist
    
    def export_rules(self) -> str:
        """Export all rules as JSON"""
        rules_data = [rule.to_dict() for rule in self.rules]
        return json.dumps(rules_data, indent=2, default=str)
    
    def import_rules(self, json_data: str) -> int:
        """Import rules from JSON"""
        try:
            rules_data = json.loads(json_data)
            count = 0
            for rule_data in rules_data:
                rule = Rule.from_dict(rule_data)
                self.add_rule(rule)
                count += 1
            return count
        except Exception as e:
            print(f"Error importing rules: {e}")
            return 0


# ============================================================================
# PRESET RULES
# ============================================================================

def create_vpd_critical_rule() -> Rule:
    """VPD critical - reduce light"""
    return Rule(
        rule_id="vpd_critical_reduce_light",
        rule_name="VPD Critical - Reduce Light",
        description="When VPD exceeds critical level, reduce light intensity",
        conditions=[
            Condition(
                metric_path="climate_state.vpd",
                operator=ConditionOperator.GREATER_THAN,
                value=1.8,
                description="VPD > 1.8 kPa"
            )
        ],
        actions=[
            Action(
                action_type=ActionType.ADJUST_VALUE,
                target="light.ppfd",
                value=-0.15,  # Reduce by 15%
                description="Reduce light intensity 15% to lower transpiration stress"
            )
        ],
        severity=RuleSeverity.CRITICAL,
        priority=10,
        cooldown_seconds=300,
    )


def create_high_humidity_ventilation_rule() -> Rule:
    """High humidity - increase ventilation"""
    return Rule(
        rule_id="high_humidity_ventilation",
        rule_name="High Humidity - Ventilation",
        description="Increase ventilation when humidity exceeds safe level",
        conditions=[
            Condition(
                metric_path="climate_state.humidity",
                operator=ConditionOperator.GREATER_THAN,
                value=85,
                description="Humidity > 85%"
            )
        ],
        actions=[
            Action(
                action_type=ActionType.ADJUST_VALUE,
                target="ventilation.fan_speed",
                value=0.3,  # Increase by 30%
                description="Increase ventilation 30% to reduce humidity and disease risk"
            )
        ],
        severity=RuleSeverity.WARNING,
        priority=7,
        cooldown_seconds=600,
    )


def create_dryback_irrigation_rule() -> Rule:
    """Significant dryback detected - increase irrigation"""
    return Rule(
        rule_id="dryback_increase_irrigation",
        rule_name="Dryback - Increase Irrigation",
        description="Increase irrigation when dryback exceeds trigger point",
        conditions=[
            Condition(
                metric_path="rootzone_state.dryback_percentage",
                operator=ConditionOperator.GREATER_THAN,
                value=50,
                description="Dryback > 50%"
            )
        ],
        actions=[
            Action(
                action_type=ActionType.ADJUST_VALUE,
                target="irrigation.frequency",
                value=-0.2,  # Reduce frequency interval (more often)
                description="Increase irrigation frequency by 20% to reduce dryback"
            )
        ],
        severity=RuleSeverity.WARNING,
        priority=8,
        cooldown_seconds=900,
    )


def create_temperature_high_rule() -> Rule:
    """Temperature too high - increase cooling"""
    return Rule(
        rule_id="temperature_high_cooling",
        rule_name="High Temperature - Cooling",
        description="Activate cooling when temperature exceeds setpoint",
        conditions=[
            Condition(
                metric_path="climate_state.temperature",
                operator=ConditionOperator.GREATER_THAN,
                value=28,
                description="Temperature > 28°C"
            )
        ],
        actions=[
            Action(
                action_type=ActionType.SET_SETPOINT,
                target="climate.cooling_target",
                value=24,
                description="Lower cooling target to 24°C"
            ),
            Action(
                action_type=ActionType.ADJUST_VALUE,
                target="ventilation.fan_speed",
                value=0.5,
                description="Increase ventilation 50%"
            )
        ],
        severity=RuleSeverity.CRITICAL,
        priority=9,
        cooldown_seconds=600,
    )


def create_ec_high_dilute_rule() -> Rule:
    """EC too high - dilute nutrient solution"""
    return Rule(
        rule_id="ec_high_dilute",
        rule_name="High EC - Dilute",
        description="Dilute solution when EC drifts too high",
        conditions=[
            Condition(
                metric_path="nutrient_state.n_level",
                operator=ConditionOperator.GREATER_THAN,
                value=200,
                description="N level > 200 ppm (EC proxy)"
            )
        ],
        actions=[
            Action(
                action_type=ActionType.EXECUTE_COMMAND,
                target="nutrient.dilute_solution",
                value={"amount_percent": 20},
                description="Dilute nutrient solution by 20%"
            )
        ],
        severity=RuleSeverity.WARNING,
        priority=6,
        cooldown_seconds=1800,
    )


def create_health_critical_alert_rule() -> Rule:
    """Plant health critical - send alert"""
    return Rule(
        rule_id="health_critical_alert",
        rule_name="Plant Health Critical",
        description="Send alert when plant health drops critically",
        conditions=[
            Condition(
                metric_path="health_state.overall_health",
                operator=ConditionOperator.LESS_THAN,
                value=0.4,
                description="Plant health < 40%"
            )
        ],
        actions=[
            Action(
                action_type=ActionType.SEND_ALERT,
                target="notifications",
                value={"level": "critical"},
                description="Send critical health alert to operators"
            ),
            Action(
                action_type=ActionType.LOG_EVENT,
                target="system.logs",
                value={"event_type": "HEALTH_CRITICAL"},
                description="Log critical health event"
            )
        ],
        severity=RuleSeverity.CRITICAL,
        priority=10,
        cooldown_seconds=300,
    )
