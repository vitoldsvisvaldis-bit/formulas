/**
 * TIME ENGINE - Multi-speed cycle management
 * Handles day/night, growth stages, and cosmodynamic timing
 */

import {
  LoopType,
  LoopMetadata,
  GrowthStage,
  DayNightCycle,
  SystemState,
  AlchemicSymbols,
} from './types';

export class TimeEngine {
  private day_start_hour: number = 6; // 6:00 AM
  private night_start_hour: number = 18; // 6:00 PM
  private current_phase: 'day' | 'night' = 'day';

  private growth_stages: GrowthStage[] = [];
  private current_stage_index: number = 0;
  private stage_started_at: Date = new Date();

  private loop_timers: Map<LoopType, NodeJS.Timeout> = new Map();
  private loop_callbacks: Map<LoopType, (() => void)[]> = new Map();

  constructor(day_start?: number, night_start?: number) {
    if (day_start) this.day_start_hour = day_start;
    if (night_start) this.night_start_hour = night_start;

    this.initializeLoopCallbacks();
    this.calculateCurrentPhase();
  }

  /**
   * Initialize growth stages (default cycle)
   */
  public initializeGrowthStages(stages?: GrowthStage[]) {
    if (stages) {
      this.growth_stages = stages;
    } else {
      // Default 4-stage cycle
      this.growth_stages = [
        {
          id: 'stage_1',
          name: 'Propagation',
          duration_days: 14,
          symbol: AlchemicSymbols.PRIMA_MATERIA,
          state: SystemState.VEGETATIVE,
          target_metrics: { light_intensity: 0.5, temperature: 22 },
        },
        {
          id: 'stage_2',
          name: 'Vegetative',
          duration_days: 30,
          symbol: AlchemicSymbols.GROWTH,
          state: SystemState.VEGETATIVE,
          target_metrics: { light_intensity: 0.7, temperature: 24 },
        },
        {
          id: 'stage_3',
          name: 'Generative',
          duration_days: 21,
          symbol: AlchemicSymbols.RUBEDO,
          state: SystemState.GENERATIVE,
          target_metrics: { light_intensity: 1.0, temperature: 26 },
        },
        {
          id: 'stage_4',
          name: 'Finish',
          duration_days: 7,
          symbol: AlchemicSymbols.GOLD,
          state: SystemState.GENERATIVE,
          target_metrics: { light_intensity: 0.8, temperature: 22 },
        },
      ];
    }

    this.stage_started_at = new Date();
    this.current_stage_index = 0;
  }

  /**
   * Calculate current day/night phase
   */
  private calculateCurrentPhase() {
    const now = new Date();
    const hour = now.getHours();

    this.current_phase =
      hour >= this.day_start_hour && hour < this.night_start_hour
        ? 'day'
        : 'night';
  }

  /**
   * Get current growth stage
   */
  public getCurrentStage(): GrowthStage {
    return this.growth_stages[this.current_stage_index] || this.growth_stages[0];
  }

  /**
   * Advance to next growth stage
   */
  public advanceStage() {
    if (this.current_stage_index < this.growth_stages.length - 1) {
      this.current_stage_index++;
      this.stage_started_at = new Date();
      return {
        success: true,
        stage: this.getCurrentStage(),
      };
    }

    return { success: false, message: 'Already at final stage' };
  }

  /**
   * Get day/night cycle info
   */
  public getDayNightCycle(): DayNightCycle {
    this.calculateCurrentPhase();

    const now = new Date();
    const hour = now.getHours();
    const minutes = now.getMinutes();
    const seconds = now.getSeconds();

    let transition_hour: number;
    if (this.current_phase === 'day') {
      transition_hour = this.night_start_hour;
    } else {
      transition_hour = this.day_start_hour;
    }

    const current_seconds = hour * 3600 + minutes * 60 + seconds;
    const transition_seconds = transition_hour * 3600;

    let time_until_transition: number;
    if (transition_hour > hour) {
      time_until_transition = transition_seconds - current_seconds;
    } else {
      time_until_transition = 86400 - current_seconds + transition_seconds;
    }

    return {
      day_start_hour: this.day_start_hour,
      night_start_hour: this.night_start_hour,
      current_phase: this.current_phase,
      time_until_transition,
    };
  }

  /**
   * Register callback for a loop
   */
  public onLoop(loop_type: LoopType, callback: () => void) {
    if (!this.loop_callbacks.has(loop_type)) {
      this.loop_callbacks.set(loop_type, []);
    }
    this.loop_callbacks.get(loop_type)!.push(callback);
  }

  /**
   * Start multi-loop execution
   */
  public startLoops() {
    Object.values(LoopType).forEach((loop) => {
      this.startLoop(loop);
    });
  }

  /**
   * Start individual loop
   */
  private startLoop(loop_type: LoopType) {
    if (this.loop_timers.has(loop_type)) {
      return; // Already running
    }

    const interval = LoopMetadata[loop_type].interval;
    const callbacks = this.loop_callbacks.get(loop_type) || [];

    const timer = setInterval(() => {
      callbacks.forEach((cb) => {
        try {
          cb();
        } catch (e) {
          console.error(`Loop ${loop_type} callback error:`, e);
        }
      });
    }, interval);

    this.loop_timers.set(loop_type, timer);
  }

  /**
   * Stop all loops
   */
  public stopLoops() {
    this.loop_timers.forEach((timer) => clearInterval(timer));
    this.loop_timers.clear();
  }

  /**
   * Stop individual loop
   */
  public stopLoop(loop_type: LoopType) {
    const timer = this.loop_timers.get(loop_type);
    if (timer) {
      clearInterval(timer);
      this.loop_timers.delete(loop_type);
    }
  }

  /**
   * Initialize loop callbacks map
   */
  private initializeLoopCallbacks() {
    Object.values(LoopType).forEach((loop) => {
      this.loop_callbacks.set(loop, []);
    });
  }

  /**
   * Get stage progress (0-1)
   */
  public getStageProgress(): number {
    const stage = this.getCurrentStage();
    const elapsed_ms = Date.now() - this.stage_started_at.getTime();
    const total_ms = stage.duration_days * 24 * 60 * 60 * 1000;

    return Math.min(1, elapsed_ms / total_ms);
  }

  /**
   * Get time info for display
   */
  public getTimeInfo() {
    const cycle = this.getDayNightCycle();
    const stage = this.getCurrentStage();
    const stage_progress = this.getStageProgress();

    return {
      day_night: cycle,
      growth_stage: {
        id: stage.id,
        name: stage.name,
        symbol: stage.symbol,
        progress: stage_progress,
        duration_days: stage.duration_days,
      },
      loop_metadata: LoopMetadata,
    };
  }
}
