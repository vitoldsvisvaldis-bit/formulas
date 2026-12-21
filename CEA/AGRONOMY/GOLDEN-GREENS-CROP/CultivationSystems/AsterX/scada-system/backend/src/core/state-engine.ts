/**
 * STATE ENGINE - Finite State Machine with Transitions
 * Implements hermetic mapping and state stability
 */

import { SystemState, StateMetadata, TransitionState, AlchemicSymbols } from './types';

export class StateEngine {
  private current_state: SystemState = SystemState.IDLE;
  private transition?: TransitionState;
  private state_lock_until: Date = new Date();
  private transition_delay_ms: number = 2000; // Default transition delay

  private state_history: { state: SystemState; timestamp: Date }[] = [];

  constructor(initial_state: SystemState = SystemState.IDLE) {
    this.current_state = initial_state;
    this.state_history.push({ state: initial_state, timestamp: new Date() });
  }

  /**
   * Attempt state transition with hermetic checks
   */
  public async transitionTo(
    new_state: SystemState,
    delay_ms?: number
  ): Promise<{
    success: boolean;
    reason: string;
    current_state: SystemState;
  }> {
    // Check lock
    if (new Date() < this.state_lock_until) {
      return {
        success: false,
        reason: `State locked until ${this.state_lock_until.toISOString()}`,
        current_state: this.current_state,
      };
    }

    // Validate transition path
    const valid_transitions = this.getValidTransitions(this.current_state);
    if (!valid_transitions.includes(new_state)) {
      return {
        success: false,
        reason: `Invalid transition: ${this.current_state} → ${new_state}`,
        current_state: this.current_state,
      };
    }

    // Create transition state
    const delay = delay_ms || this.transition_delay_ms;
    this.transition = {
      from_state: this.current_state,
      to_state: new_state,
      progress: 0,
      duration_ms: delay,
      started_at: new Date(),
      delay_ms: delay,
    };

    // Wait for transition (simulate hermetic passage)
    await new Promise((resolve) => setTimeout(resolve, delay));

    // Apply new state
    this.current_state = new_state;
    this.state_lock_until = new Date(Date.now() + 1000); // Lock for 1 sec after transition
    this.transition = undefined;

    this.state_history.push({ state: new_state, timestamp: new Date() });

    return {
      success: true,
      reason: "State transition successful",
      current_state: this.current_state,
    };
  }

  /**
   * Get valid transition targets
   */
  private getValidTransitions(from: SystemState): SystemState[] {
    const transitions: Record<SystemState, SystemState[]> = {
      [SystemState.IDLE]: [
        SystemState.DAY,
        SystemState.NIGHT,
        SystemState.EMERGENCY,
      ],
      [SystemState.DAY]: [
        SystemState.NIGHT,
        SystemState.STRESS,
        SystemState.EMERGENCY,
      ],
      [SystemState.NIGHT]: [
        SystemState.DAY,
        SystemState.STRESS,
        SystemState.EMERGENCY,
      ],
      [SystemState.VEGETATIVE]: [
        SystemState.GENERATIVE,
        SystemState.STRESS,
        SystemState.EMERGENCY,
      ],
      [SystemState.GENERATIVE]: [
        SystemState.VEGETATIVE,
        SystemState.STRESS,
        SystemState.EMERGENCY,
      ],
      [SystemState.STRESS]: [
        SystemState.DAY,
        SystemState.NIGHT,
        SystemState.EMERGENCY,
      ],
      [SystemState.EMERGENCY]: [
        SystemState.IDLE,
        SystemState.DAY,
        SystemState.NIGHT,
      ],
    };

    return transitions[from] || [];
  }

  /**
   * Get current state with metadata
   */
  public getState() {
    return {
      state: this.current_state,
      symbol: StateMetadata[this.current_state],
      transition: this.transition,
      locked: new Date() < this.state_lock_until,
      history_count: this.state_history.length,
    };
  }

  /**
   * Get transition progress (0-1)
   */
  public getTransitionProgress(): number {
    if (!this.transition) return 0;

    const elapsed = Date.now() - this.transition.started_at.getTime();
    const progress = Math.min(1, elapsed / this.transition.duration_ms);

    this.transition.progress = progress;
    return progress;
  }

  /**
   * Get state history
   */
  public getHistory(limit: number = 20) {
    return this.state_history.slice(-limit);
  }

  /**
   * Reset to initial state
   */
  public reset(initial_state: SystemState = SystemState.IDLE) {
    this.current_state = initial_state;
    this.transition = undefined;
    this.state_lock_until = new Date();
    this.state_history = [{ state: initial_state, timestamp: new Date() }];
  }
}
