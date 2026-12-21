/**
 * SCADA System - Core Types
 * Multi-speed cosmodynamic architecture
 * 
 * Lelya (FAST LOOP): seconds/minutes - sensor reactions
 * Moon (MEDIUM LOOP): hours/days - system state
 * Sun (SLOW LOOP): weeks/months - strategic mode
 */

// ═════════════════════════════════════════════════════════════
// ALCHEMIC SYMBOLS MAPPING
// ═════════════════════════════════════════════════════════════
export const AlchemicSymbols = {
  // Primordial elements
  PRIMA_MATERIA: "🜀", // potential
  AIR: "🜁", // mind
  FIRE: "🜂", // will
  EARTH: "🜃", // substance
  WATER: "🜄", // flow

  // Process stages (GREAT WORK)
  NIGREDO: "🜮", // destruction
  ALBEDO: "🜯", // purification
  CITRINITAS: "🜰", // illumination
  RUBEDO: "🜱", // completion

  // Three principles
  SULPHUR: "🜍", // soul - active
  MERCURY: "🜔", // spirit - movement
  SALT: "🜕", // body - fixed

  // Metals (Archetypes)
  GOLD: "🜨", // center, perfection
  SILVER: "🜩", // reflection
  COPPER: "🜪", // connection
  IRON: "🜫", // force
  TIN: "🜬", // growth
  LEAD: "🜭", // weight

  // Planetary forces
  MERCURY_PLANET: "☿", // intellect, connection
  SUN: "☉", // source, life
  MOON: "☽", // cycles
  VENUS: "♀", // harmony
  MARS: "♂", // will
  JUPITER: "♃", // growth
  SATURN: "♄", // limits

  // Sacred geometry
  TRIANGLE_UP: "▲", // active
  TRIANGLE_DOWN: "▼", // passive
  CIRCLE: "○", // cycle
  CIRCLE_FILLED: "⊙", // focus
  SQUARE: "□", // stability
  DIAMOND: "◇", // transition
  STAR: "✪", // anchor

  // Service
  PORTAL: "⛶", // window
  HEAL: "⚕", // healing
  CONJUNCTION: "⌘", // connection
  GROWTH: "✿", // growth
  NODE: "❖", // nexus

  // Runes for states
  FEHU: "ᚠ", // wealth, energy
  URUZ: "ᚢ", // strength
  THURISAZ: "ᚦ", // chaos, protection
  ANSUZ: "ᚨ", // message
  RAIDHO: "ᚱ", // journey
  KENAZ: "ᚲ", // fire, clarity
  JERA: "ᛃ", // harvest, cycle
  SOWILO: "ᛋ", // sun, success
  DAGAZ: "ᛞ", // day, breakthrough
  OTHALA: "ᛟ", // heritage, home
} as const;

// ═════════════════════════════════════════════════════════════
// LOOP DEFINITIONS
// ═════════════════════════════════════════════════════════════
export enum LoopType {
  FAST = "FAST", // Lelya - seconds/minutes
  MEDIUM = "MEDIUM", // Moon - hours/days
  SLOW = "SLOW", // Sun - weeks/months
}

export const LoopMetadata = {
  [LoopType.FAST]: {
    name: "Lelya",
    symbol: AlchemicSymbols.FIRE,
    interval: 5000, // 5 seconds
    description: "Sensor reactions, immediate control",
  },
  [LoopType.MEDIUM]: {
    name: "Moon",
    symbol: AlchemicSymbols.MOON,
    interval: 300000, // 5 minutes
    description: "System state, day/night, veg/gen",
  },
  [LoopType.SLOW]: {
    name: "Sun",
    symbol: AlchemicSymbols.SUN,
    interval: 3600000, // 1 hour (represents days/months in simulation)
    description: "Growth stage, long cycles",
  },
} as const;

// ═════════════════════════════════════════════════════════════
// STATE MACHINE
// ═════════════════════════════════════════════════════════════
export enum SystemState {
  DAY = "DAY",
  NIGHT = "NIGHT",
  VEGETATIVE = "VEGETATIVE",
  GENERATIVE = "GENERATIVE",
  STRESS = "STRESS",
  IDLE = "IDLE",
  EMERGENCY = "EMERGENCY",
}

export const StateMetadata = {
  [SystemState.DAY]: {
    symbol: AlchemicSymbols.SUN,
    loop: LoopType.MEDIUM,
    temperature_min: 18,
    temperature_max: 28,
    humidity_min: 40,
    humidity_max: 70,
  },
  [SystemState.NIGHT]: {
    symbol: AlchemicSymbols.MOON,
    loop: LoopType.MEDIUM,
    temperature_min: 14,
    temperature_max: 22,
    humidity_min: 50,
    humidity_max: 80,
  },
  [SystemState.VEGETATIVE]: {
    symbol: AlchemicSymbols.GROWTH,
    loop: LoopType.SLOW,
    light_spectrum: "blue",
    light_intensity: 0.7,
  },
  [SystemState.GENERATIVE]: {
    symbol: AlchemicSymbols.RUBEDO,
    loop: LoopType.SLOW,
    light_spectrum: "red",
    light_intensity: 1.0,
  },
  [SystemState.STRESS]: {
    symbol: AlchemicSymbols.MARS,
    loop: LoopType.FAST,
    alert_level: "high",
  },
  [SystemState.IDLE]: {
    symbol: AlchemicSymbols.SALT,
    loop: LoopType.MEDIUM,
    description: "Standby mode",
  },
  [SystemState.EMERGENCY]: {
    symbol: AlchemicSymbols.NIGREDO,
    loop: LoopType.FAST,
    alert_level: "critical",
  },
} as const;

// ═════════════════════════════════════════════════════════════
// DEVICE TYPES
// ═════════════════════════════════════════════════════════════
export enum DeviceType {
  LIGHT = "light",
  CLIMATE = "climate", // temp/humidity
  IRRIGATION = "irrigation",
  NUTRIENT = "nutrient",
  PH_CONTROL = "ph_control",
  VENTILATION = "ventilation",
  DRAINAGE = "drainage",
  SENSOR = "sensor",
}

export interface DeviceConfig {
  id: string;
  type: DeviceType;
  name: string;
  symbol?: string;
  loop: LoopType;
  enabled: boolean;
  
  // Hysteresis thresholds
  hysteresis?: {
    on_threshold: number;
    off_threshold: number;
    unit: string;
  };

  // Physical parameters
  params?: Record<string, any>;
}

export interface DeviceState {
  id: string;
  type: DeviceType;
  enabled: boolean;
  active: boolean;
  telemetry: Record<string, number>;
  lastUpdate: Date;
  commandQueue: DeviceCommand[];
}

export interface DeviceCommand {
  id: string;
  device_id: string;
  command: string;
  params: Record<string, any>;
  timestamp: Date;
  executed: boolean;
}

// ═════════════════════════════════════════════════════════════
// SENSOR DATA & HYSTERESIS
// ═════════════════════════════════════════════════════════════
export interface SensorReading {
  device_id: string;
  metric: string;
  value: number;
  unit: string;
  timestamp: Date;
}

export interface HysteresisState {
  metric: string;
  current_value: number;
  is_on: boolean;
  on_threshold: number;
  off_threshold: number;
  last_transition: Date;
}

// ═════════════════════════════════════════════════════════════
// TRANSITION LAYER (FATA)
// ═════════════════════════════════════════════════════════════
export interface TransitionState {
  from_state: SystemState;
  to_state: SystemState;
  progress: number; // 0-1
  duration_ms: number;
  started_at: Date;
  locked_until?: Date;
  delay_ms?: number;
}

// ═════════════════════════════════════════════════════════════
// TIME ENGINE (CYCLES)
// ═════════════════════════════════════════════════════════════
export interface GrowthStage {
  id: string;
  name: string;
  duration_days: number;
  symbol: string;
  state: SystemState;
  target_metrics: Record<string, number>;
}

export interface DayNightCycle {
  day_start_hour: number;
  night_start_hour: number;
  current_phase: "day" | "night";
  time_until_transition: number; // seconds
}

// ═════════════════════════════════════════════════════════════
// SCENARIO ENGINE
// ═════════════════════════════════════════════════════════════
export interface Scenario {
  id: string;
  name: string;
  symbol: string;
  description: string;
  steps: ScenarioStep[];
  created_at: Date;
  updated_at: Date;
}

export interface ScenarioStep {
  id: string;
  order: number;
  condition: string; // e.g., "temp > 25 AND humidity < 50"
  actions: DeviceCommand[];
  duration_ms?: number;
}

// ═════════════════════════════════════════════════════════════
// ALERT SYSTEM
// ═════════════════════════════════════════════════════════════
export enum AlertLevel {
  INFO = "INFO",
  WARNING = "WARNING",
  ERROR = "ERROR",
  CRITICAL = "CRITICAL",
}

export interface Alert {
  id: string;
  level: AlertLevel;
  message: string;
  symbol: string;
  source: string;
  timestamp: Date;
  resolved: boolean;
  metadata?: Record<string, any>;
}

// ═════════════════════════════════════════════════════════════
// MULTI-LOOP STATE
// ═════════════════════════════════════════════════════════════
export interface MultiLoopState {
  fast_loop: LoopState;
  medium_loop: LoopState;
  slow_loop: LoopState;
  global_state: SystemState;
  transition?: TransitionState;
}

export interface LoopState {
  loop_type: LoopType;
  last_execution: Date;
  next_execution: Date;
  active: boolean;
  state_snapshot: Record<string, any>;
}

// ═════════════════════════════════════════════════════════════
// AUDIT & LOGGING
// ═════════════════════════════════════════════════════════════
export interface AuditLog {
  id: string;
  timestamp: Date;
  action: string;
  actor: string;
  target: string;
  details: Record<string, any>;
  status: "success" | "failure";
}

// ═════════════════════════════════════════════════════════════
// API RESPONSES
// ═════════════════════════════════════════════════════════════
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: Date;
}

export interface SystemStatus {
  online: boolean;
  state: SystemState;
  devices: DeviceState[];
  alerts: Alert[];
  multi_loop_state: MultiLoopState;
  uptime_seconds: number;
  last_update: Date;
}
