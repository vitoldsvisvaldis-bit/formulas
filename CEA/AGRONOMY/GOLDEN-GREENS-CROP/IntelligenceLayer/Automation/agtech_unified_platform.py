// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Unified Platform Integration
Orchestrates all layers: events, state, analysis, orchestration, and automation
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from uuid import uuid4

from event_system import (
    Event, EventType, EventSource, EventSeverity, EventBus, get_event_bus,
    SensorUpdatedEvent, PlantHealthUpdatedEvent, LimitingFactorDetectedEvent,
    AutomationRecommendationEvent, ControlCommandEvent, SystemStateSnapshotEvent
)

from system_state import (
    SystemState, SystemStateManager, SignalState, StressState, HealthState,
    ClimateState, RootzoneState, NutrientState, LightingState,
    IrrigationState, EnergyState, ControlState, LimitingFactor, Constraint, Recommendation
)

from limiting_factor_engine import LimitingFactorEngineV2

from constraint_orchestration import (
    ConstraintOrchestrationEngine, Objective, ObjectiveType, ResolutionDecision
)

from rule_engine import RuleEngine, Rule

from sensor_pipeline import SensorPipeline, SensorFrame, TelemetryFrame, SensorType

from control_stability import ControlStabilityEngine, ActuatorState, ActuatorType, ControlMode

from digital_twin import DigitalTwinFoundation, TrajectoryType, DigitalTwinScenario


class AgTechUnifiedPlatform:
    """
    Master orchestration platform integrating all subsystems
    
    Architecture:
    
    Sensor Input
        ↓
    Event Publishing
        ↓
    System State Update
        ↓
    Analysis Engines (Limiting Factors)
        ↓
    Constraint Analysis & Orchestration
        ↓
    Rule Engine Evaluation
        ↓
    Automation Recommendations
        ↓
    Control Commands Execution
        ↓
    Outcome Feedback
    """
    
    def __init__(self):
        # Core infrastructure
        self.event_bus = get_event_bus()
        self.state_manager = SystemStateManager()
        
        # Analysis engines
        self.limiting_factor_engine = LimitingFactorEngineV2()
        self.orchestration_engine = ConstraintOrchestrationEngine()
        self.rule_engine = RuleEngine()
        
        # New components
        self.sensor_pipeline = SensorPipeline()
        self.control_stability = ControlStabilityEngine()
        self.digital_twin = DigitalTwinFoundation()
        
        # Tracking
        self.operation_count = 0
        self.start_time = datetime.utcnow()
        self.observability_metrics: Dict[str, List[float]] = {
            "cycle_durations": [],
            "events_published": [],
            "recommendations_generated": [],
        }
        self.logger = logging.getLogger("AgTechUnifiedPlatform")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
            self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        self.event_bus.subscribe_all(self._log_event)
    
    # ========================================================================
    # PHASE 1: SENSOR INPUT & EVENT PUBLISHING
    # ========================================================================
    
    def ingest_sensor_reading(
        self,
        sensor_id: str,
        zone_id: str,
        metric: str,
        value: float,
        unit: str,
        confidence: float = 1.0
    ) -> Event:
        """
        Ingest sensor reading from IoT layer
        
        This is the entry point for telemetry from edge devices
        """
        
        event = SensorUpdatedEvent(
            sensor_id=sensor_id,
            zone_id=zone_id,
            payload={
                "metric": metric,
                "value": value,
                "unit": unit,
                "confidence": confidence,
                "timestamp": datetime.utcnow().isoformat(),
            },
            source=EventSource.SENSOR_LAYER,
            severity=EventSeverity.DEBUG if confidence > 0.9 else EventSeverity.WARNING,
        )
        
        self.event_bus.publish(event)
        return event
    
    # ========================================================================
    # PHASE 2: STATE AGGREGATION
    # ========================================================================
    
    def update_system_state_from_sensors(
        self,
        zone_id: str,
        sensor_data: Dict
    ) -> SystemState:
        """
        Aggregate sensor data into unified system state
        
        Accepts sensor data dictionary with keys like:
        - temperature, humidity, vpd
        - ec, ph, moisture, dryback
        - ppfd, dli
        - etc.
        """
        
        state = SystemState(
            snapshot_id=str(uuid4()),
            timestamp=datetime.utcnow(),
            zone_id=zone_id,
        )
        
        # Update climate
        state.climate_state = ClimateState(
            temperature=sensor_data.get("temperature", 22.0),
            humidity=sensor_data.get("humidity", 65.0),
            vpd=sensor_data.get("vpd", 1.0),
            co2=sensor_data.get("co2", 500.0),
        )
        
        # Update rootzone
        state.rootzone_state = RootzoneState(
            ec=sensor_data.get("ec", 1.5),
            ph=sensor_data.get("ph", 6.5),
            temperature=sensor_data.get("rootzone_temp", 20.0),
            moisture_level=sensor_data.get("moisture", 0.65),
            dryback_percentage=sensor_data.get("dryback", 0.0),
        )
        
        # Update lighting
        state.lighting_state = LightingState(
            ppfd=sensor_data.get("ppfd", 200.0),
            dli=sensor_data.get("dli", 20.0),
        )
        
        self.state_manager.update_state(state)
        
        # Publish state snapshot event
        snapshot_event = SystemStateSnapshotEvent(
            zone_id=zone_id,
            payload={"system_state": state.to_dict()},
        )
        self.event_bus.publish(snapshot_event)
        
        return state
    
    # ========================================================================
    # PHASE 3: ANALYSIS - LIMITING FACTORS
    # ========================================================================
    
    def analyze_limiting_factors(self, state: SystemState) -> List[LimitingFactor]:
        """
        Comprehensive limiting factor analysis
        
        Returns factors ranked by impact
        """
        
        factors = self.limiting_factor_engine.analyze_system(state)
        
        # Publish events for each factor
        for factor in factors:
            event = LimitingFactorDetectedEvent(
                zone_id=state.zone_id,
                plant_id=None,
                payload={
                    "limiting_factor": factor.factor_name,
                    "severity": factor.severity,
                    "confidence": factor.confidence,
                    "reasoning": factor.cause,
                    "expected_effect": factor.biological_effect,
                    "estimated_impact": factor.estimated_impact,
                    "estimated_delay_seconds": factor.estimated_delay_seconds if hasattr(factor, 'estimated_delay_seconds') else 0,
                },
                severity=self._map_severity(factor.severity),
            )
            self.event_bus.publish(event)
        
        return factors
    
    # ========================================================================
    # PHASE 4: ANALYSIS - STRESS & HEALTH
    # ========================================================================
    
    def assess_plant_health(self, state: SystemState) -> HealthState:
        """
        Assess plant health based on current state
        """
        
        # Simple health calculation
        stress_impact = state.stress_state.overall_stress
        
        health = 0.8 - (stress_impact * 0.4)
        health = max(0.1, min(1.0, health))
        
        state.health_state.overall_health = health
        
        # Publish event if significant change
        if health < 0.5:
            event = PlantHealthUpdatedEvent(
                zone_id=state.zone_id,
                payload={
                    "health_score": health,
                    "stress_level": state.stress_state.overall_stress,
                    "health_trend": "declining" if health < 0.5 else "stable",
                },
                severity=EventSeverity.ALERT if health < 0.3 else EventSeverity.WARNING,
            )
            self.event_bus.publish(event)
        
        return state.health_state
    
    # ========================================================================
    # PHASE 5: ORCHESTRATION - CONSTRAINT ANALYSIS
    # ========================================================================
    
    def configure_objectives(self, objectives: List[Objective]) -> None:
        """Configure cultivation objectives"""
        self.orchestration_engine.set_objectives(objectives)
    
    def configure_constraints(self, constraints: List[Constraint]) -> None:
        """Configure system constraints"""
        self.orchestration_engine.set_constraints(constraints)
    
    def analyze_conflicts(self, state: SystemState) -> Dict:
        """
        Analyze conflicts between objectives and constraints
        
        Returns decision if conflicts detected
        """
        
        conflict = self.orchestration_engine.analyze_conflicts(state)
        
        if conflict.total_conflict_score > 0.3:
            decision = self.orchestration_engine.orchestrate_decision(state, conflict)
            
            # Publish decision event
            if decision:
                # Would publish event here
                pass
            
            return {
                "has_conflict": True,
                "conflict_score": conflict.total_conflict_score,
                "constraint_violations": conflict.constraint_violations,
                "decision": decision.to_dict() if decision else None,
            }
        
        return {"has_conflict": False}
    
    # ========================================================================
    # PHASE 6: AUTOMATION - RULE ENGINE
    # ========================================================================
    
    def register_rule(self, rule: Rule) -> None:
        """Register automation rule"""
        self.rule_engine.add_rule(rule)
    
    def evaluate_rules(self, state: SystemState) -> List[Dict]:
        """
        Evaluate all rules and get triggered actions
        """
        
        actions = self.rule_engine.get_triggered_actions(state)
        
        return actions
    
    # ========================================================================
    # PHASE 7: RECOMMENDATIONS
    # ========================================================================
    
    def generate_recommendations(
        self,
        state: SystemState,
        limiting_factors: List[LimitingFactor]
    ) -> List[Recommendation]:
        """
        Generate AI recommendations based on analysis
        
        Combines limiting factor analysis + constraint resolution
        """
        
        recommendations = []
        
        # From limiting factors
        for factor in limiting_factors[:3]:  # Top 3 limiting factors
            rec = Recommendation(
                recommendation_id=f"lf_{factor.factor_name.replace(' ', '_')}",
                action=factor.recommended_action,
                reasoning=f"Addressing limiting factor: {factor.factor_name}",
                confidence=factor.confidence,
                priority=factor.action_priority,
                expected_outcome=factor.biological_effect,
                estimated_impact=factor.estimated_impact,
                timing="immediate" if factor.severity == "critical" else "soon",
            )
            recommendations.append(rec)
        
        # From constraint orchestration
        conflict = self.orchestration_engine.analyze_conflicts(state)
        if conflict.total_conflict_score > 0.3:
            constraint_recs = self.orchestration_engine.generate_recommendations(
                state, conflict
            )
            recommendations.extend(constraint_recs)
        
        # Publish recommendation events
        for rec in recommendations:
            event = AutomationRecommendationEvent(
                zone_id=state.zone_id,
                payload={
                    "recommendation": rec.action,
                    "action": rec.action,
                    "confidence": rec.confidence,
                    "priority": rec.priority,
                    "reasoning": rec.reasoning,
                },
                severity=EventSeverity.ALERT if rec.priority > 8 else EventSeverity.WARNING,
            )
            self.event_bus.publish(event)
        
        # Store in state
        state.recommendations = recommendations
        
        return recommendations
    
    # ========================================================================
    # PHASE 8: CONTROL EXECUTION
    # ========================================================================
    
    def execute_control_command(
        self,
        command: str,
        target_value: float,
        zone_id: str
    ) -> Event:
        """
        Execute control command (would connect to PLC/hardware)
        """
        
        event = ControlCommandEvent(
            zone_id=zone_id,
            payload={
                "command": command,
                "target_value": target_value,
            },
            source=EventSource.CONTROL_LAYER,
            severity=EventSeverity.INFO,
        )
        
        self.event_bus.publish(event)
        
        return event
    
    # ========================================================================
    # FULL CYCLE ORCHESTRATION
    # ========================================================================
    
    def run_control_cycle(
        self,
        zone_id: str,
        sensor_data: Dict
    ) -> Dict:
        """
        Run complete control cycle with all new components
        
        1. Process sensors through pipeline
        2. Create telemetry frame
        3. Update state
        4. Analyze limiting factors
        5. Assess health/stress
        6. Check constraints
        7. Evaluate rules
        8. Generate recommendations
        9. Update digital twin
        10. Queue control commands
        
        Returns summary of cycle results
        """
        
        self.operation_count += 1
        cycle_start = datetime.utcnow()
        
        # PHASE 1: Process sensors through pipeline
        sensor_frames = []
        for sensor_key, value in sensor_data.items():
            # Map sensor keys to types (simplified mapping)
            sensor_type_map = {
                "temperature": SensorType.TEMPERATURE,
                "humidity": SensorType.HUMIDITY,
                "vpd": SensorType.VPD,
                "co2": SensorType.CO2,
                "ec": SensorType.EC,
                "ph": SensorType.PH,
                "moisture": SensorType.MOISTURE,
                "dryback": SensorType.DRYBACK,
                "ppfd": SensorType.PPFD,
                "dli": SensorType.DLI,
            }
            
            sensor_type = sensor_type_map.get(sensor_key)
            if sensor_type:
                frame = self.sensor_pipeline.process_sensor_reading(
                    sensor_id=f"{zone_id}_{sensor_key}",
                    sensor_type=sensor_type,
                    zone_id=zone_id,
                    raw_value=float(value),
                    unit=self._get_unit_for_sensor(sensor_type)
                )
                sensor_frames.append(frame)
        
        # Create telemetry frame
        telemetry = self.sensor_pipeline.create_telemetry_frame(zone_id, sensor_frames)
        
        # PHASE 2: State aggregation from telemetry
        state = self.update_system_state_from_telemetry(telemetry)
        
        # PHASE 3: Analysis
        limiting_factors = self.analyze_limiting_factors(state)
        self.assess_plant_health(state)
        
        # PHASE 4: Orchestration
        conflict_analysis = self.analyze_conflicts(state)
        
        # PHASE 5: Rules
        rule_actions = self.evaluate_rules(state)
        
        # PHASE 6: Recommendations
        recommendations = self.generate_recommendations(state, limiting_factors)
        
        # PHASE 7: Digital twin updates
        self.update_digital_twin(state, telemetry)
        
        cycle_duration = (datetime.utcnow() - cycle_start).total_seconds()
        self.observability_metrics["cycle_durations"].append(cycle_duration)
        self.observability_metrics["events_published"].append(len(self.event_bus.event_store.events))
        self.observability_metrics["recommendations_generated"].append(len(recommendations))
        self.logger.info(
            f"Cycle {self.operation_count} zone={zone_id} duration={cycle_duration:.3f}s "
            f"sensors={telemetry.sensor_count} recommendations={len(recommendations)}"
        )
        
        return {
            "cycle_number": self.operation_count,
            "zone_id": zone_id,
            "timestamp": cycle_start.isoformat(),
            "duration_seconds": cycle_duration,
            
            "telemetry": {
                "sensor_count": telemetry.sensor_count,
                "reliable_sensors": telemetry.reliable_sensor_count,
                "overall_confidence": telemetry.overall_confidence,
            },
            
            "system_state": {
                "overall_health": state.overall_system_score,
                "stress_level": state.stress_state.overall_stress,
                "climate_vpd": state.climate_state.vpd,
                "rootzone_moisture": state.rootzone_state.moisture_level,
                "rootzone_dryback": state.rootzone_state.dryback_percentage,
            },
            
            "analysis_results": {
                "limiting_factors_count": len(limiting_factors),
                "top_limiting_factor": limiting_factors[0].factor_name if limiting_factors else None,
                "plant_health": state.health_state.overall_health,
            },
            
            "orchestration": {
                "has_conflict": conflict_analysis.get("has_conflict", False),
                "conflict_score": conflict_analysis.get("conflict_score", 0.0),
            },
            
            "automation": {
                "rules_triggered": len(rule_actions),
                "recommendations_generated": len(recommendations),
                "critical_recommendations": len([r for r in recommendations if r.priority > 8]),
            },
            
            "digital_twin": self.digital_twin.get_digital_twin_status(),
            
            "recommendations": [
                {
                    "action": r.action,
                    "confidence": r.confidence,
                    "priority": r.priority,
                    "timing": r.timing,
                }
                for r in recommendations[:5]  # Top 5
            ],
        }
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def get_event_history(self, hours: int = 1) -> List[Event]:
        """Get event history"""
        return self.event_bus.event_store.get_events_since(
            datetime.utcnow() - timedelta(hours=hours)
        )
    
    def get_state_history(self, hours: int = 1) -> List[SystemState]:
        """Get state history"""
        return self.state_manager.get_history(hours)
    
    def get_platform_stats(self) -> Dict:
        """Get platform statistics"""
        return {
            "uptime_seconds": (datetime.utcnow() - self.start_time).total_seconds(),
            "operations": self.operation_count,
            "events_total": len(self.event_bus.event_store.events),
            "rules_active": len([r for r in self.rule_engine.rules if r.enabled]),
            "event_store_stats": self.event_bus.event_store.stats(),
            "rule_engine_stats": self.rule_engine.get_rule_stats(),
            "observability_metrics": self.get_observability_metrics(),
        }
    
    def get_event_audit_trail(
        self,
        zone_id: Optional[str] = None,
        since_hours: int = 24
    ) -> List[Dict]:
        """Get structured event audit trail"""
        cutoff = datetime.utcnow() - timedelta(hours=since_hours)
        events = self.event_bus.event_store.get_events_since(cutoff)
        if zone_id:
            events = [e for e in events if e.zone_id == zone_id]
        return [e.to_dict() for e in events]
    
    def replay_incident_timeline(
        self,
        start_time: datetime,
        end_time: datetime,
        zone_id: Optional[str] = None
    ) -> List[Dict]:
        """Replay events between timestamps for incident analysis"""
        events = self.event_bus.event_store.replay(start_time, end_time)
        if zone_id:
            events = [e for e in events if e.zone_id == zone_id]
        return [e.to_dict() for e in events]
    
    def get_observability_metrics(self) -> Dict[str, float]:
        """Return simple observability metrics"""
        def avg(values: List[float]) -> float:
            return sum(values) / len(values) if values else 0.0
        return {
            "average_cycle_duration": avg(self.observability_metrics["cycle_durations"]),
            "average_events_published": avg(self.observability_metrics["events_published"]),
            "average_recommendations_generated": avg(self.observability_metrics["recommendations_generated"]),
            "total_cycles": len(self.observability_metrics["cycle_durations"]),
        }
    
    def log_recent_incident(self, message: str, severity: EventSeverity = EventSeverity.WARNING) -> None:
        """Log a structured incident event into the event bus"""
        event = Event(
            event_type=EventType.SYSTEM_WARNING if severity == EventSeverity.WARNING else EventType.SYSTEM_ERROR,
            severity=severity,
            source=EventSource.SYSTEM_LAYER,
            payload={"message": message, "incident_time": datetime.utcnow().isoformat()},
        )
        self.event_bus.publish(event)
    
    def _log_event(self, event: Event) -> None:
        """Structured event logger for observability"""
        self.logger.debug(
            f"event={event.event_type.value} zone={event.zone_id} severity={event.severity.value} "
            f"payload={event.payload}"
        )
    
    def _map_severity(self, severity_str: str) -> EventSeverity:
        """Map severity string to EventSeverity"""
        if severity_str == "critical":
            return EventSeverity.CRITICAL
        elif severity_str == "high":
            return EventSeverity.ALERT
        elif severity_str == "medium":
            return EventSeverity.WARNING
        else:
            return EventSeverity.INFO
    
    def _get_unit_for_sensor(self, sensor_type: SensorType) -> str:
        """Get appropriate unit for sensor type"""
        unit_map = {
            SensorType.TEMPERATURE: "°C",
            SensorType.HUMIDITY: "%",
            SensorType.VPD: "kPa",
            SensorType.CO2: "ppm",
            SensorType.EC: "mS/cm",
            SensorType.PH: "pH",
            SensorType.MOISTURE: "%",
            SensorType.DRYBACK: "%",
            SensorType.PPFD: "µmol/m²/s",
            SensorType.DLI: "mol/m²/day",
        }
        return unit_map.get(sensor_type, "unit")
    
    def update_system_state_from_telemetry(self, telemetry: TelemetryFrame) -> SystemState:
        """Update system state from processed telemetry"""
        
        # Get current state or create new
        state = self.state_manager.get_state()
        if not state or state.zone_id != telemetry.zone_id:
            state = SystemState(zone_id=telemetry.zone_id)
        
        # Update climate state
        temp_frame = telemetry.get_sensor(SensorType.TEMPERATURE)
        humidity_frame = telemetry.get_sensor(SensorType.HUMIDITY)
        vpd_frame = telemetry.get_sensor(SensorType.VPD)
        co2_frame = telemetry.get_sensor(SensorType.CO2)
        
        if temp_frame:
            state.climate_state.temperature = temp_frame.get_value()
        if humidity_frame:
            state.climate_state.humidity = humidity_frame.get_value()
        if vpd_frame:
            state.climate_state.vpd = vpd_frame.get_value()
        if co2_frame:
            state.climate_state.co2 = co2_frame.get_value()
        
        # Update rootzone state
        moisture_frame = telemetry.get_sensor(SensorType.MOISTURE)
        dryback_frame = telemetry.get_sensor(SensorType.DRYBACK)
        ec_frame = telemetry.get_sensor(SensorType.EC)
        ph_frame = telemetry.get_sensor(SensorType.PH)
        
        if moisture_frame:
            state.rootzone_state.moisture_level = moisture_frame.get_value()
        if dryback_frame:
            state.rootzone_state.dryback_percentage = dryback_frame.get_value()
        if ec_frame:
            state.nutrient_state.ec = ec_frame.get_value()
        if ph_frame:
            state.nutrient_state.ph = ph_frame.get_value()
        
        # Update lighting state
        ppfd_frame = telemetry.get_sensor(SensorType.PPFD)
        dli_frame = telemetry.get_sensor(SensorType.DLI)
        
        if ppfd_frame:
            state.lighting_state.ppfd = ppfd_frame.get_value()
        if dli_frame:
            state.lighting_state.dli = dli_frame.get_value()
        
        # Update overall scores
        # state.update_overall_scores()  # Method doesn't exist, scores are computed elsewhere
        
        # Store state
        self.state_manager.update_state(state)
        
        return state


# ============================================================================
# QUICK START EXAMPLE
# ============================================================================

def quickstart_example():
    """
    Minimal working example of unified platform
    """
    
    # Initialize platform
    platform = AgTechUnifiedPlatform()
    
    # Configure objectives
    objectives = [
        Objective(ObjectiveType.MAXIMIZE_GROWTH, weight=0.8),
        Objective(ObjectiveType.MINIMIZE_DISEASE, weight=0.9),
    ]
    platform.configure_objectives(objectives)
    
    # Configure constraints
    constraints = [
        Constraint(
            constraint_name="max_vpd",
            constraint_type="biological",
            target_range=(0, 1.6),
            priority=0.9,
        ),
    ]
    platform.configure_constraints(constraints)
    
    # Register automation rules
    from rule_engine import (
        create_vpd_critical_rule,
        create_high_humidity_ventilation_rule,
        create_dryback_irrigation_rule,
    )
    
    platform.register_rule(create_vpd_critical_rule())
    platform.register_rule(create_high_humidity_ventilation_rule())
    platform.register_rule(create_dryback_irrigation_rule())
    
    # Simulate sensor data
    sensor_data = {
        "temperature": 25.0,
        "humidity": 70.0,
        "vpd": 1.2,
        "co2": 600.0,
        "ec": 1.5,
        "ph": 6.5,
        "rootzone_temp": 20.0,
        "moisture": 0.65,
        "dryback": 20.0,
        "ppfd": 250.0,
        "dli": 22.0,
    }
    
    # Run control cycle
    results = platform.run_control_cycle("zone_001", sensor_data)
    
    return results


if __name__ == "__main__":
    results = quickstart_example()
    
    import json
    print("\n" + "="*60)
    print("AGTECH UNIFIED PLATFORM - CONTROL CYCLE RESULTS")
    print("="*60)
    print(json.dumps(results, indent=2, default=str))
