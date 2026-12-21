// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Limiting Factor Engine V2
Probabilistic biological constraint analysis and causality modeling
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import json
from system_state import (
    SystemState, LimitingFactor, StressState, HealthState,
    ClimateState, RootzoneState, NutrientState
)


class LimitingFactorType(Enum):
    """Limiting factor categories"""
    LIGHT = "light"
    WATER = "water"
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    NUTRIENTS = "nutrients"
    CO2 = "co2"
    PATHOGEN = "pathogen"
    ENERGY = "energy"
    SALINITY = "salinity"
    PH = "ph"
    OXYGEN = "oxygen"


@dataclass
class CausalChain:
    """Causal relationship between factors"""
    
    cause: str
    effect: str
    delay_seconds: int  # How long before effect observed
    probability: float  # 0-1, likelihood of chain
    weight: float  # Importance of this relationship
    
    def to_dict(self) -> Dict:
        return {
            "cause": self.cause,
            "effect": self.effect,
            "delay_seconds": self.delay_seconds,
            "probability": self.probability,
            "weight": self.weight,
        }


@dataclass
class FactorDependency:
    """Dependencies between limiting factors"""
    
    factor_a: str
    factor_b: str
    interaction_type: str  # synergistic, antagonistic, independent
    interaction_strength: float  # 0-1
    
    def to_dict(self) -> Dict:
        return {
            "factor_a": self.factor_a,
            "factor_b": self.factor_b,
            "interaction_type": self.interaction_type,
            "interaction_strength": self.interaction_strength,
        }


class LimitingFactorEngineV2:
    """Advanced limiting factor analysis with causality"""
    
    def __init__(self):
        self.causal_chains: List[CausalChain] = self._init_causal_chains()
        self.factor_dependencies: List[FactorDependency] = self._init_dependencies()
        self.observation_history: List[Tuple[datetime, str, float]] = []
    
    def _init_causal_chains(self) -> List[CausalChain]:
        """Initialize known causal relationships"""
        return [
            # Water Potential Chain
            CausalChain(
                cause="high_vpd",
                effect="accelerated_transpiration",
                delay_seconds=300,
                probability=0.95,
                weight=1.0
            ),
            CausalChain(
                cause="accelerated_transpiration",
                effect="substrate_drying",
                delay_seconds=600,
                probability=0.92,
                weight=0.9
            ),
            CausalChain(
                cause="substrate_drying",
                effect="water_potential_decline",
                delay_seconds=900,
                probability=0.90,
                weight=0.9
            ),
            CausalChain(
                cause="water_potential_decline",
                effect="aba_increase",
                delay_seconds=1800,
                probability=0.88,
                weight=0.8
            ),
            
            # Light Stress Chain
            CausalChain(
                cause="low_ppfd",
                effect="reduced_photosynthesis",
                delay_seconds=300,
                probability=0.95,
                weight=1.0
            ),
            CausalChain(
                cause="reduced_photosynthesis",
                effect="carbon_deficit",
                delay_seconds=1800,
                probability=0.90,
                weight=0.9
            ),
            CausalChain(
                cause="carbon_deficit",
                effect="reduced_growth",
                delay_seconds=86400,  # 24 hours
                probability=0.85,
                weight=0.8
            ),
            
            # Temperature Stress Chain
            CausalChain(
                cause="high_temperature",
                effect="increased_respiration",
                delay_seconds=600,
                probability=0.92,
                weight=0.9
            ),
            CausalChain(
                cause="high_temperature",
                effect="increased_transpiration",
                delay_seconds=300,
                probability=0.95,
                weight=1.0
            ),
            CausalChain(
                cause="high_temperature",
                effect="protein_denaturation_risk",
                delay_seconds=3600,
                probability=0.80,
                weight=0.7
            ),
            
            # Nutrient Chain
            CausalChain(
                cause="ec_drift_positive",
                effect="osmotic_stress",
                delay_seconds=3600,
                probability=0.88,
                weight=0.8
            ),
            CausalChain(
                cause="osmotic_stress",
                effect="water_uptake_reduction",
                delay_seconds=7200,
                probability=0.85,
                weight=0.8
            ),
            
            # Pathogen Chain
            CausalChain(
                cause="high_humidity",
                effect="increased_pathogen_pressure",
                delay_seconds=14400,  # 4 hours
                probability=0.80,
                weight=0.8
            ),
            CausalChain(
                cause="leaf_wetness",
                effect="fungal_infection_risk",
                delay_seconds=3600,
                probability=0.85,
                weight=0.85
            ),
        ]
    
    def _init_dependencies(self) -> List[FactorDependency]:
        """Initialize factor interactions"""
        return [
            FactorDependency(
                factor_a="high_vpd",
                factor_b="high_temperature",
                interaction_type="synergistic",
                interaction_strength=0.8
            ),
            FactorDependency(
                factor_a="low_humidity",
                factor_b="high_vpd",
                interaction_type="synergistic",
                interaction_strength=0.9
            ),
            FactorDependency(
                factor_a="drought_stress",
                factor_b="heat_stress",
                interaction_type="synergistic",
                interaction_strength=0.85
            ),
            FactorDependency(
                factor_a="nutrient_excess",
                factor_b="water_stress",
                interaction_type="synergistic",
                interaction_strength=0.7
            ),
            FactorDependency(
                factor_a="low_light",
                factor_b="pathogenic_pressure",
                interaction_type="synergistic",
                interaction_strength=0.6
            ),
        ]
    
    def analyze_light_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze light as limiting factor"""
        ppfd = state.lighting_state.ppfd
        dli = state.lighting_state.dli
        
        # Thresholds vary by growth phase
        min_ppfd = 150.0
        min_dli = 15.0
        
        if ppfd < min_ppfd or dli < min_dli:
            severity_ppfd = 1.0 - (ppfd / min_ppfd)
            severity_dli = 1.0 - (dli / min_dli)
            severity = min(1.0, (severity_ppfd + severity_dli) / 2)
            
            confidence = 0.9  # Light is measurable
            
            if severity > 0.3:
                return LimitingFactor(
                    factor_name="Light Limitation",
                    severity=self._severity_level(severity),
                    confidence=confidence,
                    cause=f"PPFD {ppfd:.0f} μmol/m²/s, DLI {dli:.1f} mol/m²/day below optimal",
                    biological_effect="Reduced photosynthesis, carbon deficit, slower growth",
                    estimated_impact=severity * 0.7,
                    recommended_action="Increase lighting duration or intensity",
                    action_priority=7,
                )
        
        return None
    
    def analyze_water_potential_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze water potential stress"""
        vpd = state.climate_state.vpd
        moisture = state.rootzone_state.moisture_level
        dryback = state.rootzone_state.dryback_percentage
        
        stress = 0.0
        
        # High VPD increasing transpiration demand
        if vpd > 1.6:
            vpd_stress = min(1.0, (vpd - 1.0) / 1.5)
            stress += vpd_stress * 0.4
        
        # Substrate drying
        if dryback > 50:
            dryback_stress = min(1.0, (dryback - 30) / 60)
            stress += dryback_stress * 0.4
        
        # Low rootzone moisture
        if moisture < 0.5:
            moisture_stress = 1.0 - (moisture / 0.5)
            stress += moisture_stress * 0.2
        
        if stress > 0.3:
            return LimitingFactor(
                factor_name="Water Potential Stress",
                severity=self._severity_level(stress),
                confidence=0.85,
                cause=f"VPD {vpd:.2f} kPa + {dryback:.0f}% dryback reducing water availability",
                biological_effect="Reduced leaf expansion, stomatal closure, ABA increase, growth arrest",
                estimated_impact=min(1.0, stress * 0.8),
                recommended_action="Increase irrigation frequency or volume to raise substrate moisture",
                action_priority=9 if stress > 0.7 else 7,
            )
        
        return None
    
    def analyze_temperature_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze temperature stress"""
        temp = state.climate_state.temperature
        
        stress = 0.0
        
        if temp < 15:
            stress = 1.0 - (temp / 15)
            return LimitingFactor(
                factor_name="Low Temperature Stress",
                severity=self._severity_level(stress),
                confidence=0.9,
                cause=f"Temperature {temp:.1f}°C below optimal range",
                biological_effect="Reduced enzyme activity, slow metabolism, growth inhibition",
                estimated_impact=stress * 0.6,
                recommended_action="Increase heating, reduce air circulation",
                action_priority=8,
            )
        
        if temp > 28:
            stress = (temp - 28) / 10
            stress = min(1.0, stress)
            return LimitingFactor(
                factor_name="High Temperature Stress",
                severity=self._severity_level(stress),
                confidence=0.9,
                cause=f"Temperature {temp:.1f}°C above optimal, increased respiration",
                biological_effect="Accelerated metabolic losses, transpiration stress, protein denaturation risk",
                estimated_impact=stress * 0.7,
                recommended_action="Increase cooling, ventilation, and evaporative cooling",
                action_priority=9 if stress > 0.6 else 7,
            )
        
        return None
    
    def analyze_humidity_vpd_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze humidity/VPD as limiting factor"""
        vpd = state.climate_state.vpd
        humidity = state.climate_state.humidity
        
        # Low humidity + high VPD creates stress
        if vpd > 1.8:
            return LimitingFactor(
                factor_name="Humidity/VPD Extreme",
                severity="critical",
                confidence=0.95,
                cause=f"VPD {vpd:.2f} kPa critically high (humidity {humidity:.0f}%)",
                biological_effect="Excessive transpiration, rapid water loss, stomatal stress, potential heat damage",
                estimated_impact=0.8,
                recommended_action="Increase humidity (humidification, reduce air movement), reduce light intensity",
                action_priority=10,
            )
        
        # High humidity creates pathogen risk
        if humidity > 85:
            return LimitingFactor(
                factor_name="High Humidity Risk",
                severity="high",
                confidence=0.8,
                cause=f"Humidity {humidity:.0f}% creates fungal infection environment",
                biological_effect="Increased pathogenic pressure, leaf spotting, reduced gas exchange",
                estimated_impact=0.5,
                recommended_action="Increase air circulation, reduce watering frequency, improve ventilation",
                action_priority=7,
            )
        
        return None
    
    def analyze_nutrient_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze nutrient limitations"""
        nutrients = state.nutrient_state
        
        # Simple balance check
        score = nutrients.nutrient_balance_score
        
        if score < 0.6:
            return LimitingFactor(
                factor_name="Nutrient Imbalance",
                severity=self._severity_level(1.0 - score),
                confidence=0.7,  # Lower confidence - harder to diagnose
                cause=f"Nutrient balance {score:.2f} suggests imbalance or drift",
                biological_effect="Chlorosis, slow growth, reduced vigor, potential deficiency symptoms",
                estimated_impact=(1.0 - score) * 0.6,
                recommended_action="Adjust EC and NPK ratio, consider nutrient solution test",
                action_priority=6,
            )
        
        # EC too high
        if nutrients.n_level > 200:
            return LimitingFactor(
                factor_name="Nutrient Excess (High EC)",
                severity="high",
                confidence=0.85,
                cause=f"EC-proxied N level {nutrients.n_level:.0f} ppm exceeds 180 ppm optimal",
                biological_effect="Osmotic stress, reduced water uptake, potential salt burn, wilting",
                estimated_impact=0.6,
                recommended_action="Dilute solution, reduce EC to 1.5 mS/cm target",
                action_priority=8,
            )
        
        return None
    
    def analyze_pathogen_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze pathogenic pressure"""
        pathogen = state.health_state.disease_resistance  # inverted: lower = more pressure
        
        if pathogen < 0.6:
            severity = 1.0 - pathogen
            return LimitingFactor(
                factor_name="Pathogenic Pressure",
                severity=self._severity_level(severity),
                confidence=0.65,  # Harder to diagnose from sensors
                cause="Disease resistance compromised, pathogenic conditions detected",
                biological_effect="Leaf lesions, reduced vigor, wilting, potential crop loss",
                estimated_impact=severity * 0.7,
                recommended_action="Isolate affected plants, improve sanitation, consider biocontrol",
                action_priority=9,
            )
        
        return None
    
    def analyze_co2_limiting(self, state: SystemState) -> Optional[LimitingFactor]:
        """Analyze CO2 limitation"""
        co2 = state.climate_state.co2
        
        if co2 < 400:
            severity = 1.0 - (co2 / 400)
            return LimitingFactor(
                factor_name="CO2 Limitation",
                severity=self._severity_level(severity),
                confidence=0.85,
                cause=f"CO2 {co2:.0f} ppm below optimal 600-1000 ppm range",
                biological_effect="Reduced photosynthetic rate, slower growth, reduced biomass",
                estimated_impact=severity * 0.5,
                recommended_action="Increase CO2 injection, improve air circulation",
                action_priority=6,
            )
        
        return None
    
    def _severity_level(self, severity: float) -> str:
        """Convert numeric severity to level"""
        if severity < 0.3:
            return "low"
        elif severity < 0.6:
            return "medium"
        elif severity < 0.8:
            return "high"
        else:
            return "critical"
    
    def analyze_system(self, state: SystemState) -> List[LimitingFactor]:
        """Comprehensive limiting factor analysis"""
        factors = []
        
        # Analyze each potential limiting factor
        light = self.analyze_light_limiting(state)
        if light:
            factors.append(light)
        
        water = self.analyze_water_potential_limiting(state)
        if water:
            factors.append(water)
        
        temp = self.analyze_temperature_limiting(state)
        if temp:
            factors.append(temp)
        
        humidity = self.analyze_humidity_vpd_limiting(state)
        if humidity:
            factors.append(humidity)
        
        nutrients = self.analyze_nutrient_limiting(state)
        if nutrients:
            factors.append(nutrients)
        
        pathogen = self.analyze_pathogen_limiting(state)
        if pathogen:
            factors.append(pathogen)
        
        co2 = self.analyze_co2_limiting(state)
        if co2:
            factors.append(co2)
        
        # Apply interaction weights
        factors = self._apply_interactions(factors)
        
        # Sort by impact
        factors.sort(key=lambda f: f.estimated_impact, reverse=True)
        
        return factors
    
    def _apply_interactions(self, factors: List[LimitingFactor]) -> List[LimitingFactor]:
        """Adjust factor impact based on dependencies"""
        factor_names = [f.factor_name for f in factors]
        
        for dep in self.factor_dependencies:
            if dep.factor_a in factor_names and dep.factor_b in factor_names:
                if dep.interaction_type == "synergistic":
                    # Increase impact if factors interact negatively
                    for f in factors:
                        if f.factor_name == dep.factor_a or f.factor_name == dep.factor_b:
                            f.estimated_impact = min(
                                1.0,
                                f.estimated_impact * (1 + dep.interaction_strength * 0.3)
                            )
        
        return factors
    
    def get_dominant_limiter(self, factors: List[LimitingFactor]) -> Optional[LimitingFactor]:
        """Get the most limiting factor"""
        if not factors:
            return None
        return max(factors, key=lambda f: f.estimated_impact)
    
    def predict_limiting_factor(
        self,
        state: SystemState,
        hours_ahead: int = 1
    ) -> List[LimitingFactor]:
        """Predict future limiting factors based on current trends"""
        predicted = []
        
        # Simple trend extrapolation
        vpd_trend = self._estimate_vpd_trend(state)
        if vpd_trend > 0.1:  # Increasing VPD
            predicted_vpd = state.climate_state.vpd + (vpd_trend * hours_ahead)
            if predicted_vpd > 1.6:
                predicted.append(LimitingFactor(
                    factor_name="Predicted Water Stress",
                    severity="high" if predicted_vpd > 1.8 else "medium",
                    confidence=0.6,
                    cause=f"VPD trending up, predicted {predicted_vpd:.2f} kPa in {hours_ahead}h",
                    biological_effect="Anticipated water stress developing",
                    estimated_impact=0.5,
                    recommended_action="Prepare irrigation increase",
                    action_priority=6,
                ))
        
        return predicted
    
    def _estimate_vpd_trend(self, state: SystemState) -> float:
        """Estimate VPD trend (kPa/hour)"""
        # Placeholder - would be fed from historical data
        return 0.05
