/**
 * Mandala UI Component - Control Mandala for SCADA System
 * Implements alchemic symbols and multi-loop visualization
 */

import React, { useState, useEffect } from 'react';
import './Mandala.css';

interface AlchemicSymbols {
  FIRE: string;
  MOON: string;
  SUN: string;
  GOLD: string;
  [key: string]: string;
}

const ALCHEMIC_SYMBOLS: AlchemicSymbols = {
  FIRE: '🜂',
  MOON: '☽',
  SUN: '☉',
  GOLD: '🜨',
  GROWTH: '✿',
  WATER: '🜄',
  AIR: '🜁',
  EARTH: '🜃',
  MERCURY: '☿',
  MARS: '♂',
  SULPHUR: '🜍',
  SALT: '🜕',
  RUBEDO: '🜱',
  DAY: '☉',
  NIGHT: '☽',
  VEGETATIVE: '✿',
  GENERATIVE: '🜱',
  STRESS: '♂',
  EMERGENCY: '🜮',
};

interface SystemState {
  state: string;
  devices: any[];
  sensors: Record<string, number>;
  alerts: any[];
  loops: {
    fast: boolean;
    medium: boolean;
    slow: boolean;
  };
}

interface MandalaProps {
  systemState: SystemState;
  onDeviceClick: (deviceId: string) => void;
  onStateChange: (newState: string) => void;
}

export const Mandala: React.FC<MandalaProps> = ({
  systemState,
  onDeviceClick,
  onStateChange,
}) => {
  const [selectedDevice, setSelectedDevice] = useState<string | null>(null);
  const [animationPhase, setAnimationPhase] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setAnimationPhase((p) => (p + 1) % 360);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  const getDeviceSymbol = (type: string): string => {
    const symbolMap: Record<string, string> = {
      light: ALCHEMIC_SYMBOLS.SUN,
      climate: ALCHEMIC_SYMBOLS.MERCURY,
      irrigation: ALCHEMIC_SYMBOLS.WATER,
      ventilation: ALCHEMIC_SYMBOLS.AIR,
      nutrient: ALCHEMIC_SYMBOLS.SULPHUR,
      ph_control: ALCHEMIC_SYMBOLS.MERCURY,
      drainage: ALCHEMIC_SYMBOLS.WATER,
      sensor: ALCHEMIC_SYMBOLS.MERCURY,
    };
    return symbolMap[type] || '⊙';
  };

  const getStateSymbol = (state: string): string => {
    return ALCHEMIC_SYMBOLS[state] || '◎';
  };

  // Calculate positions in circle
  const getPosition = (index: number, total: number, radius: number) => {
    const angle = (index / total) * 2 * Math.PI;
    return {
      x: Math.cos(angle) * radius,
      y: Math.sin(angle) * radius,
    };
  };

  const devices = systemState.devices || [];
  const totalDevices = devices.length;

  return (
    <div className="mandala-container">
      <svg className="mandala-svg" viewBox="-200 -200 400 400">
        {/* Background circle */}
        <circle cx="0" cy="0" r="180" className="mandala-bg" />

        {/* Rings for loops */}
        <circle
          cx="0"
          cy="0"
          r="30"
          className={`loop-ring fast-loop ${systemState.loops.fast ? 'active' : ''}`}
          style={{ animationDelay: '0s' }}
        />
        <circle
          cx="0"
          cy="0"
          r="80"
          className={`loop-ring medium-loop ${systemState.loops.medium ? 'active' : ''}`}
          style={{ animationDelay: '0.5s' }}
        />
        <circle
          cx="0"
          cy="0"
          r="160"
          className={`loop-ring slow-loop ${systemState.loops.slow ? 'active' : ''}`}
          style={{ animationDelay: '1s' }}
        />

        {/* Center state indicator */}
        <g className="center-state">
          <circle cx="0" cy="0" r="20" className="center-circle" />
          <text
            x="0"
            y="7"
            textAnchor="middle"
            fontSize="24"
            className="center-symbol"
          >
            {getStateSymbol(systemState.state)}
          </text>
          <text x="0" y="-28" textAnchor="middle" fontSize="12" className="state-label">
            {systemState.state}
          </text>
        </g>

        {/* Devices in circles */}
        {devices.map((device, index) => {
          const pos = getPosition(index, totalDevices, 90);
          const isSelected = selectedDevice === device.id;

          return (
            <g
              key={device.id}
              className={`device-node ${device.active ? 'active' : 'inactive'} ${isSelected ? 'selected' : ''}`}
              onClick={() => {
                setSelectedDevice(device.id);
                onDeviceClick(device.id);
              }}
              style={{ cursor: 'pointer' }}
            >
              {/* Connection line to center */}
              <line x1="0" y1="0" x2={pos.x} y2={pos.y} className="device-line" />

              {/* Device circle */}
              <circle cx={pos.x} cy={pos.y} r="12" className="device-circle" />

              {/* Device symbol */}
              <text
                x={pos.x}
                y={pos.y + 6}
                textAnchor="middle"
                fontSize="14"
                className="device-symbol"
              >
                {getDeviceSymbol(device.type)}
              </text>

              {/* Device label */}
              <text
                x={pos.x}
                y={pos.y + 28}
                textAnchor="middle"
                fontSize="10"
                className="device-label"
              >
                {device.id.substring(0, 8)}
              </text>

              {/* Active indicator */}
              {device.active && (
                <circle
                  cx={pos.x + 8}
                  cy={pos.y - 8}
                  r="3"
                  className="active-indicator"
                  style={{ animation: 'pulse 1s infinite' }}
                />
              )}
            </g>
          );
        })}

        {/* Alerts indicator on outer ring */}
        {systemState.alerts.length > 0 && (
          <g className="alerts-indicator">
            <circle cx="0" cy="-170" r="8" className="alert-dot" />
            <text x="0" y="-160" textAnchor="middle" fontSize="10" className="alert-count">
              {systemState.alerts.length}
            </text>
          </g>
        )}
      </svg>

      {/* Info Panel */}
      <div className="mandala-info">
        <div className="info-section">
          <h3>System State</h3>
          <p className="state-value">{systemState.state}</p>
        </div>

        <div className="info-section">
          <h3>Loops Status</h3>
          <div className="loops-status">
            <div className={`loop-status ${systemState.loops.fast ? 'active' : ''}`}>
              {ALCHEMIC_SYMBOLS.FIRE} Fast (Lelya)
            </div>
            <div className={`loop-status ${systemState.loops.medium ? 'active' : ''}`}>
              {ALCHEMIC_SYMBOLS.MOON} Medium (Moon)
            </div>
            <div className={`loop-status ${systemState.loops.slow ? 'active' : ''}`}>
              {ALCHEMIC_SYMBOLS.SUN} Slow (Sun)
            </div>
          </div>
        </div>

        {selectedDevice && (
          <div className="info-section">
            <h3>Selected Device</h3>
            <p>{selectedDevice}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Mandala;
