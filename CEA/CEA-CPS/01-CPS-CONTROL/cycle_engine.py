// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
drivers/cycle_engine.py
Growth cycle automation daemon thread with bio-system integration.
"""

import time
import logging
import traceback

from config import CYCLE_ENGINE_SLEEP_S, logger
from models.cycle import evaluate_cycle
import models


def cycle_engine():
    """
    THREAD-SAFE: Growth cycle automation daemon thread.
    
    Responsibilities:
      1. Tracks elapsed time from cycle_start_ts
      2. Determines current growth stage by duration_days
      3. Evaluates photoperiod window (on/off times)
      4. Applies light modes across all planks
      5. Integrates bio-system analysis for state management
    
    Thread safety:
      - Reads: cycle_state dict (safe dict reads)
      - Writes: cycle_state state tracking fields
      - Commands: send_cmd() via light module
      - Frequency: ~0.5 Hz (CYCLE_ENGINE_SLEEP_S = 2.0s)
    
    Bio-System Integration:
      - Monitors health score and limiting factors
      - Can trigger state transitions based on system health
      - Provides context for light spectrum selection
    
    Integration: cycle_state updated by Flask /cycle/* endpoints
    """
    while not models.stop_threads:
        try:
            # Standard cycle evaluation (photoperiod, stages)
            evaluate_cycle()
            
            # Bio-system integration: periodic analysis
            if models.cycle_state["running"]:
                bio = models._init_bio_system()
                
                # Get latest sensor data and cycle timing
                cycle_start_ts = models.cycle_state.get("cycle_start_ts")
                
                # Run analysis (non-blocking, every CYCLE_ENGINE_SLEEP_S * N cycles)
                # For now, log analysis periodically
                analysis = bio.analyze(models.latest_sensor_data, cycle_start_ts)
                
                # Log health status
                health = analysis.get("system_health", {})
                limiting = analysis.get("limiting_factors", [])
                
                if limiting:
                    logger.info(
                        f"Bio-system health: {health.get('status')} "
                        f"(score: {health.get('score')}), "
                        f"limiting: {limiting}"
                    )
        
        except Exception as e:
            logger.error(f"Cycle engine error: {e}")
            traceback.print_exc()
        
        time.sleep(CYCLE_ENGINE_SLEEP_S)
