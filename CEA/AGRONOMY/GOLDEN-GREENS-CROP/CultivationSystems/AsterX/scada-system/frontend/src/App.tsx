/**
 * Main SCADA App Component
 * Integrates all UI elements with real-time WebSocket updates
 */

import React, { useState, useEffect } from 'react';
import { io, Socket } from 'socket.io-client';
import Mandala from './components/Mandala';
import './App.css';

interface AppState {
  connected: boolean;
  systemOnline: boolean;
  systemState: string;
  devices: any[];
  sensors: Record<string, number>;
  alerts: any[];
  loops: {
    fast: boolean;
    medium: boolean;
    slow: boolean;
  };
  uptime: number;
}

function App() {
  const [state, setState] = useState<AppState>({
    connected: false,
    systemOnline: false,
    systemState: 'IDLE',
    devices: [],
    sensors: {},
    alerts: [],
    loops: { fast: false, medium: false, slow: false },
    uptime: 0,
  });

  const [socket, setSocket] = useState<Socket | null>(null);
  const [selectedMetric, setSelectedMetric] = useState<string>('temperature');

  useEffect(() => {
    // Connect to WebSocket
    const socketUrl = process.env.REACT_APP_API_URL || 'http://localhost:3000';
    const newSocket = io(socketUrl, {
      namespace: 'scada',
      reconnectionDelay: 1000,
      reconnection: true,
      reconnectionAttempts: 10,
    });

    newSocket.on('connect', () => {
      console.log('🜔 Connected to SCADA System');
      setState((s) => ({ ...s, connected: true }));
      newSocket.emit('dashboard:request');
    });

    newSocket.on('disconnect', () => {
      console.log('🜙 Disconnected from SCADA System');
      setState((s) => ({ ...s, connected: false }));
    });

    newSocket.on('system:status', (data) => {
      setState((s) => ({
        ...s,
        systemOnline: data.online,
        systemState: data.state,
        uptime: data.uptime_seconds,
      }));
    });

    newSocket.on('loops:status', (data) => {
      setState((s) => ({
        ...s,
        loops: {
          fast: data.fast,
          medium: data.medium,
          slow: data.slow,
        },
      }));
    });

    newSocket.on('sensors:data', (data) => {
      setState((s) => ({
        ...s,
        sensors: data,
      }));
    });

    newSocket.on('devices:list', (devices) => {
      setState((s) => ({
        ...s,
        devices,
      }));
    });

    newSocket.on('alerts:new', (alert) => {
      setState((s) => ({
        ...s,
        alerts: [alert, ...s.alerts].slice(0, 10),
      }));
    });

    newSocket.on('alerts:list', (alerts) => {
      setState((s) => ({
        ...s,
        alerts,
      }));
    });

    newSocket.on('dashboard:update', (dashboard) => {
      setState((s) => ({
        ...s,
        systemOnline: dashboard.system.online,
        systemState: dashboard.system.state,
        uptime: dashboard.system.uptime_seconds,
        devices: dashboard.devices.list || s.devices,
        sensors: dashboard.sensors.current_data || s.sensors,
        alerts: dashboard.alerts.list || s.alerts,
        loops: dashboard.loops,
      }));
    });

    setSocket(newSocket);

    return () => {
      newSocket.close();
    };
  }, []);

  const handleDeviceClick = (deviceId: string) => {
    console.log('Device clicked:', deviceId);
  };

  const handleStateChange = (newState: string) => {
    if (socket) {
      socket.emit('system:transition', { state: newState });
    }
  };

  const handleScenarioStart = (scenarioId: string) => {
    if (socket) {
      socket.emit('scenario:start', { scenario_id: scenarioId });
    }
  };

  const formatUptime = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🜀 SCADA System - Cosmodynamic Architecture 🜀</h1>
        <div className="header-status">
          <div className={`status-indicator ${state.connected ? 'connected' : 'disconnected'}`}>
            {state.connected ? '🟢' : '🔴'} {state.connected ? 'Connected' : 'Disconnected'}
          </div>
          <div className="uptime">
            ⏱️ Uptime: {formatUptime(state.uptime)}
          </div>
        </div>
      </header>

      <main className="app-main">
        {/* Mandala Control */}
        <section className="mandala-section">
          <Mandala
            systemState={{
              state: state.systemState,
              devices: state.devices,
              sensors: state.sensors,
              alerts: state.alerts,
              loops: state.loops,
            }}
            onDeviceClick={handleDeviceClick}
            onStateChange={handleStateChange}
          />
        </section>

        {/* Sensor Data Panel */}
        <section className="sensors-panel">
          <h2>📊 Live Sensor Data</h2>
          <div className="sensor-grid">
            {Object.entries(state.sensors).map(([key, value]) => {
              const [device, metric] = key.split(':');
              return (
                <div
                  key={key}
                  className={`sensor-card ${metric === selectedMetric ? 'selected' : ''}`}
                  onClick={() => setSelectedMetric(metric)}
                >
                  <div className="sensor-label">{metric}</div>
                  <div className="sensor-value">{typeof value === 'number' ? value.toFixed(2) : value}</div>
                  <div className="sensor-device">{device}</div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Alerts Panel */}
        <section className="alerts-panel">
          <h2>⚠️ Active Alerts ({state.alerts.length})</h2>
          <div className="alerts-list">
            {state.alerts.length === 0 ? (
              <p className="no-alerts">✓ No active alerts</p>
            ) : (
              state.alerts.slice(0, 5).map((alert) => (
                <div key={alert.id} className={`alert-item alert-${alert.level.toLowerCase()}`}>
                  <div className="alert-symbol">{alert.symbol}</div>
                  <div className="alert-content">
                    <div className="alert-message">{alert.message}</div>
                    <div className="alert-time">
                      {new Date(alert.timestamp).toLocaleTimeString()}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>

        {/* System Control Panel */}
        <section className="control-panel">
          <h2>⚙️ System Control</h2>
          <div className="control-buttons">
            <button
              className="btn btn-primary"
              onClick={() => handleStateChange('DAY')}
              disabled={!state.systemOnline}
            >
              ☉ DAY
            </button>
            <button
              className="btn btn-primary"
              onClick={() => handleStateChange('NIGHT')}
              disabled={!state.systemOnline}
            >
              ☽ NIGHT
            </button>
            <button
              className="btn btn-success"
              onClick={() => handleStateChange('VEGETATIVE')}
              disabled={!state.systemOnline}
            >
              ✿ VEGETATIVE
            </button>
            <button
              className="btn btn-warning"
              onClick={() => handleStateChange('GENERATIVE')}
              disabled={!state.systemOnline}
            >
              🜱 GENERATIVE
            </button>
            <button
              className="btn btn-danger"
              onClick={() => handleStateChange('EMERGENCY')}
              disabled={!state.systemOnline}
            >
              🜮 EMERGENCY
            </button>
          </div>
        </section>
      </main>

      <footer className="app-footer">
        <p>Multi-speed Cosmodynamic SCADA System | Lelya (Fast) • Moon (Medium) • Sun (Slow)</p>
      </footer>
    </div>
  );
}

export default App;
