/**
 * SCENARIO ENGINE
 * Manages automated control sequences and recipes
 */

import {
  Scenario,
  ScenarioStep,
  DeviceCommand,
  AlchemicSymbols,
  SystemState,
} from './types';
import { DeviceManager } from './device-manager';

export class ScenarioEngine {
  private scenarios: Map<string, Scenario> = new Map();
  private active_scenario?: Scenario;
  private current_step_index: number = 0;
  private step_started_at?: Date;

  private execution_history: { scenario_id: string; timestamp: Date; status: string }[] = [];

  constructor(private device_manager: DeviceManager) {
    this.initializeDefaultScenarios();
  }

  /**
   * Initialize default scenarios
   */
  private initializeDefaultScenarios() {
    const veg_scenario: Scenario = {
      id: 'veg_start',
      name: 'Vegetative Start',
      symbol: AlchemicSymbols.GROWTH,
      description: 'Initial vegetative stage with blue spectrum light',
      steps: [
        {
          id: 'step_1',
          order: 1,
          condition: 'always',
          actions: [
            {
              id: 'cmd_1',
              device_id: 'light_01',
              command: 'SET',
              params: { intensity: 0.5, spectrum: 'blue' },
              timestamp: new Date(),
              executed: false,
            },
            {
              id: 'cmd_2',
              device_id: 'climate_01',
              command: 'SET',
              params: { temp_target: 24, humidity_target: 65 },
              timestamp: new Date(),
              executed: false,
            },
          ],
          duration_ms: 3600000, // 1 hour
        },
      ],
      created_at: new Date(),
      updated_at: new Date(),
    };

    const gen_scenario: Scenario = {
      id: 'gen_switch',
      name: 'Generative Switch',
      symbol: AlchemicSymbols.RUBEDO,
      description: 'Switch to generative with red spectrum and higher intensity',
      steps: [
        {
          id: 'step_1',
          order: 1,
          condition: 'always',
          actions: [
            {
              id: 'cmd_1',
              device_id: 'light_01',
              command: 'SET',
              params: { intensity: 0.9, spectrum: 'red' },
              timestamp: new Date(),
              executed: false,
            },
            {
              id: 'cmd_2',
              device_id: 'climate_01',
              command: 'SET',
              params: { temp_target: 26, humidity_target: 55 },
              timestamp: new Date(),
              executed: false,
            },
          ],
          duration_ms: 1800000, // 30 minutes
        },
      ],
      created_at: new Date(),
      updated_at: new Date(),
    };

    const stress_response: Scenario = {
      id: 'stress_response',
      name: 'Stress Response',
      symbol: AlchemicSymbols.MARS,
      description: 'Emergency response to environmental stress',
      steps: [
        {
          id: 'step_1',
          order: 1,
          condition: 'temp > 30 OR humidity < 40',
          actions: [
            {
              id: 'cmd_1',
              device_id: 'ventilation_01',
              command: 'ON',
              params: {},
              timestamp: new Date(),
              executed: false,
            },
            {
              id: 'cmd_2',
              device_id: 'irrigation_01',
              command: 'IRRIGATE',
              params: { volume: 100 },
              timestamp: new Date(),
              executed: false,
            },
            {
              id: 'cmd_3',
              device_id: 'light_01',
              command: 'SET',
              params: { intensity: 0.5 },
              timestamp: new Date(),
              executed: false,
            },
          ],
          duration_ms: 600000, // 10 minutes
        },
      ],
      created_at: new Date(),
      updated_at: new Date(),
    };

    this.scenarios.set(veg_scenario.id, veg_scenario);
    this.scenarios.set(gen_scenario.id, gen_scenario);
    this.scenarios.set(stress_response.id, stress_response);

    console.log(`${AlchemicSymbols.PORTAL} Scenario Engine initialized with 3 default scenarios`);
  }

  /**
   * Start scenario
   */
  public async startScenario(scenario_id: string): Promise<{ success: boolean; message: string }> {
    const scenario = this.scenarios.get(scenario_id);
    if (!scenario) {
      return { success: false, message: `Scenario not found: ${scenario_id}` };
    }

    this.active_scenario = scenario;
    this.current_step_index = 0;
    this.step_started_at = new Date();

    console.log(`${AlchemicSymbols.FIRE} Scenario started: ${scenario.name} ${scenario.symbol}`);

    // Execute first step immediately
    await this.executeCurrentStep();

    return { success: true, message: `Scenario started: ${scenario.name}` };
  }

  /**
   * Execute current step
   */
  private async executeCurrentStep(): Promise<void> {
    if (!this.active_scenario) return;

    const step = this.active_scenario.steps[this.current_step_index];
    if (!step) {
      // Scenario finished
      await this.stopScenario();
      return;
    }

    console.log(
      `${AlchemicSymbols.CONJUNCTION} Step ${step.order}: ${step.condition || 'Execute'}`
    );

    // Execute all actions in step
    for (const action of step.actions) {
      try {
        this.device_manager.queueCommand(
          action.device_id,
          action.command,
          action.params
        );
      } catch (e) {
        console.error(`Action failed: ${action.id}`, e);
      }
    }

    // Execute queued commands
    await this.device_manager.executePendingCommands();

    // Wait for step duration
    if (step.duration_ms) {
      setTimeout(() => {
        this.advanceStep();
      }, step.duration_ms);
    }
  }

  /**
   * Advance to next step
   */
  private advanceStep(): void {
    if (!this.active_scenario) return;

    this.current_step_index++;
    this.executeCurrentStep();
  }

  /**
   * Stop scenario
   */
  public async stopScenario(): Promise<void> {
    if (!this.active_scenario) return;

    const scenario_id = this.active_scenario.id;
    console.log(
      `${AlchemicSymbols.NIGREDO} Scenario stopped: ${this.active_scenario.name}`
    );

    this.execution_history.push({
      scenario_id,
      timestamp: new Date(),
      status: 'completed',
    });

    this.active_scenario = undefined;
    this.current_step_index = 0;
  }

  /**
   * Register custom scenario
   */
  public registerScenario(scenario: Scenario): void {
    this.scenarios.set(scenario.id, scenario);
    console.log(`${AlchemicSymbols.CONJUNCTION} Scenario registered: ${scenario.name}`);
  }

  /**
   * Get scenario
   */
  public getScenario(scenario_id: string): Scenario | undefined {
    return this.scenarios.get(scenario_id);
  }

  /**
   * Get all scenarios
   */
  public getScenarios(): Scenario[] {
    return Array.from(this.scenarios.values());
  }

  /**
   * Get active scenario
   */
  public getActiveScenario() {
    if (!this.active_scenario) return null;

    return {
      id: this.active_scenario.id,
      name: this.active_scenario.name,
      symbol: this.active_scenario.symbol,
      current_step: this.current_step_index + 1,
      total_steps: this.active_scenario.steps.length,
      started_at: this.step_started_at,
    };
  }

  /**
   * Get execution history
   */
  public getExecutionHistory(limit: number = 50) {
    return this.execution_history.slice(-limit);
  }

  /**
   * Create recipe from current state
   */
  public createRecipeFromState(
    recipe_id: string,
    recipe_name: string,
    device_states: Record<string, any>
  ): Scenario {
    const actions: DeviceCommand[] = [];

    for (const [device_id, state] of Object.entries(device_states)) {
      actions.push({
        id: `cmd_${device_id}`,
        device_id,
        command: 'SET',
        params: state,
        timestamp: new Date(),
        executed: false,
      });
    }

    const scenario: Scenario = {
      id: recipe_id,
      name: recipe_name,
      symbol: AlchemicSymbols.GOLD,
      description: `Custom recipe: ${recipe_name}`,
      steps: [
        {
          id: 'step_1',
          order: 1,
          condition: 'manual',
          actions,
        },
      ],
      created_at: new Date(),
      updated_at: new Date(),
    };

    this.registerScenario(scenario);
    return scenario;
  }
}
