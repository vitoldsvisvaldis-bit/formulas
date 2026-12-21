/**
 * MULTI-LOOP CONTROLLER
 * Synchronizes 3 parallel loops without conflicts
 * Lelya (FAST) → Moon (MEDIUM) → Sun (SLOW)
 */

import { LoopType, SystemState, MultiLoopState, LoopState, AlchemicSymbols } from './types';
import { StateEngine } from './state-engine';
import { TimeEngine } from './time-engine';

export class MultiLoopController {
  private fast_loop_state: LoopState;
  private medium_loop_state: LoopState;
  private slow_loop_state: LoopState;

  private global_state: SystemState = SystemState.IDLE;
  private state_engine: StateEngine;
  private time_engine: TimeEngine;

  private fast_callbacks: (() => Promise<void>)[] = [];
  private medium_callbacks: (() => Promise<void>)[] = [];
  private slow_callbacks: (() => Promise<void>)[] = [];

  private loop_running: boolean = false;
  private loop_timers: Map<LoopType, NodeJS.Timeout> = new Map();

  constructor(state_engine: StateEngine, time_engine: TimeEngine) {
    this.state_engine = state_engine;
    this.time_engine = time_engine;

    // Initialize loop states
    const now = new Date();
    this.fast_loop_state = {
      loop_type: LoopType.FAST,
      last_execution: now,
      next_execution: new Date(now.getTime() + 5000),
      active: false,
      state_snapshot: {},
    };

    this.medium_loop_state = {
      loop_type: LoopType.MEDIUM,
      last_execution: now,
      next_execution: new Date(now.getTime() + 300000),
      active: false,
      state_snapshot: {},
    };

    this.slow_loop_state = {
      loop_type: LoopType.SLOW,
      last_execution: now,
      next_execution: new Date(now.getTime() + 3600000),
      active: false,
      state_snapshot: {},
    };
  }

  /**
   * Register callback for fast loop (5 second interval)
   * LELYA: Sensor reactions, immediate control
   */
  public onFastLoop(callback: () => Promise<void>) {
    this.fast_callbacks.push(callback);
  }

  /**
   * Register callback for medium loop (5 minute interval)
   * MOON: System state, day/night, veg/gen transitions
   */
  public onMediumLoop(callback: () => Promise<void>) {
    this.medium_callbacks.push(callback);
  }

  /**
   * Register callback for slow loop (1 hour interval)
   * SUN: Growth stages, long-term cycles
   */
  public onSlowLoop(callback: () => Promise<void>) {
    this.slow_callbacks.push(callback);
  }

  /**
   * Start all loops
   */
  public async startLoops() {
    if (this.loop_running) return;
    this.loop_running = true;

    console.log(`[MULTI-LOOP] Starting loops...`);
    console.log(`${AlchemicSymbols.FIRE} FAST (Lelya) - 5s interval`);
    console.log(`${AlchemicSymbols.MOON} MEDIUM (Moon) - 5m interval`);
    console.log(`${AlchemicSymbols.SUN} SLOW (Sun) - 1h interval`);

    // Start fast loop
    this.fast_loop_state.active = true;
    this.startFastLoop();

    // Start medium loop
    this.medium_loop_state.active = true;
    this.startMediumLoop();

    // Start slow loop
    this.slow_loop_state.active = true;
    this.startSlowLoop();

    return this.getMultiLoopState();
  }

  /**
   * Stop all loops
   */
  public stopLoops() {
    this.loop_running = false;
    this.loop_timers.forEach((timer) => clearInterval(timer));
    this.loop_timers.clear();

    this.fast_loop_state.active = false;
    this.medium_loop_state.active = false;
    this.slow_loop_state.active = false;

    console.log('[MULTI-LOOP] All loops stopped');
  }

  /**
   * FAST LOOP execution (Lelya)
   */
  private startFastLoop() {
    const timer = setInterval(async () => {
      try {
        this.fast_loop_state.last_execution = new Date();

        // Execute all fast callbacks
        for (const callback of this.fast_callbacks) {
          await callback();
        }

        // Update state snapshot
        this.fast_loop_state.state_snapshot = {
          timestamp: new Date(),
          sensor_data_processed: true,
          state: this.global_state,
        };

        this.fast_loop_state.next_execution = new Date(Date.now() + 5000);
      } catch (e) {
        console.error('[MULTI-LOOP] Fast loop error:', e);
      }
    }, 5000);

    this.loop_timers.set(LoopType.FAST, timer);
  }

  /**
   * MEDIUM LOOP execution (Moon)
   */
  private startMediumLoop() {
    const timer = setInterval(async () => {
      try {
        this.medium_loop_state.last_execution = new Date();

        // Check day/night transition
        const cycle = this.time_engine.getDayNightCycle();
        const new_state = cycle.current_phase === 'day' ? SystemState.DAY : SystemState.NIGHT;

        if (this.global_state !== new_state && !this.isInTransition()) {
          const result = await this.state_engine.transitionTo(new_state, 1000);
          if (result.success) {
            this.global_state = new_state;
            console.log(`${AlchemicSymbols.MOON} [MEDIUM] State: ${new_state}`);
          }
        }

        // Execute all medium callbacks
        for (const callback of this.medium_callbacks) {
          await callback();
        }

        // Update state snapshot
        this.medium_loop_state.state_snapshot = {
          timestamp: new Date(),
          day_night_cycle: cycle,
          system_state: this.global_state,
          devices_checked: true,
        };

        this.medium_loop_state.next_execution = new Date(Date.now() + 300000);
      } catch (e) {
        console.error('[MULTI-LOOP] Medium loop error:', e);
      }
    }, 300000);

    this.loop_timers.set(LoopType.MEDIUM, timer);

    // Run immediately on start
    this.loop_timers.get(LoopType.MEDIUM)?.unref();
    setTimeout(() => {
      this.loop_timers.get(LoopType.MEDIUM)?._onTimeout?.();
    }, 100);
  }

  /**
   * SLOW LOOP execution (Sun)
   */
  private startSlowLoop() {
    const timer = setInterval(async () => {
      try {
        this.slow_loop_state.last_execution = new Date();

        // Check growth stage progression
        const stage = this.time_engine.getCurrentStage();
        const stage_progress = this.time_engine.getStageProgress();

        // Switch to generative if in vegetative and conditions met
        if (
          this.global_state === SystemState.VEGETATIVE &&
          stage_progress > 0.8 &&
          !this.isInTransition()
        ) {
          const result = await this.state_engine.transitionTo(SystemState.GENERATIVE, 2000);
          if (result.success) {
            this.global_state = SystemState.GENERATIVE;
            this.time_engine.advanceStage();
            console.log(`${AlchemicSymbols.SUN} [SLOW] Stage: ${stage.name} → GENERATIVE`);
          }
        }

        // Execute all slow callbacks
        for (const callback of this.slow_callbacks) {
          await callback();
        }

        // Update state snapshot
        this.slow_loop_state.state_snapshot = {
          timestamp: new Date(),
          current_stage: stage,
          stage_progress,
          global_state: this.global_state,
          growth_cycle_active: true,
        };

        this.slow_loop_state.next_execution = new Date(Date.now() + 3600000);
      } catch (e) {
        console.error('[MULTI-LOOP] Slow loop error:', e);
      }
    }, 3600000);

    this.loop_timers.set(LoopType.SLOW, timer);

    // Run immediately on start
    setTimeout(() => {
      this.loop_timers.get(LoopType.SLOW)?._onTimeout?.();
    }, 200);
  }

  /**
   * Check if system is in transition
   */
  private isInTransition(): boolean {
    const state = this.state_engine.getState();
    return state.transition !== undefined;
  }

  /**
   * Get complete multi-loop state
   */
  public getMultiLoopState(): MultiLoopState {
    return {
      fast_loop: this.fast_loop_state,
      medium_loop: this.medium_loop_state,
      slow_loop: this.slow_loop_state,
      global_state: this.global_state,
      transition: this.state_engine.getState().transition,
    };
  }

  /**
   * Get system status
   */
  public getStatus() {
    return {
      running: this.loop_running,
      state: this.global_state,
      loops: {
        fast: this.fast_loop_state.active,
        medium: this.medium_loop_state.active,
        slow: this.slow_loop_state.active,
      },
      state_machine: this.state_engine.getState(),
      time_info: this.time_engine.getTimeInfo(),
    };
  }

  /**
   * Manual state override (for testing/scenarios)
   */
  public async overrideState(new_state: SystemState): Promise<boolean> {
    if (!this.isInTransition()) {
      const result = await this.state_engine.transitionTo(new_state, 500);
      if (result.success) {
        this.global_state = new_state;
        return true;
      }
    }
    return false;
  }
}
