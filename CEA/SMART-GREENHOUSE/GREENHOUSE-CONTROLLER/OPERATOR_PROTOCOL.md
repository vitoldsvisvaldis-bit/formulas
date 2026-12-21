"""
OPERATOR PROTOCOL FOR CROP STEERING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Practical guide for greenhouse operators to monitor, assess, and intervene
in the Crop Steering system. This document bridges physiological theory with
real-world decision-making.

# SECTION 1: DAILY MONITORING CHECKLIST
# SECTION 2: CRITICAL METRICS & ALERT THRESHOLDS
# SECTION 3: PHASE-SPECIFIC INTERVENTION POINTS
# SECTION 4: TROUBLESHOOTING & DECISION TREES
# SECTION 5: LOG SHEET TEMPLATES

═══════════════════════════════════════════════════════════════════════════════
SECTION 1: DAILY MONITORING CHECKLIST
═══════════════════════════════════════════════════════════════════════════════

▶ EVERY MORNING (06:00-08:00):
  □ Check system alerts (UI Dashboard)
  □ Record temperature & humidity (note day/night transition)
  □ Inspect leaf color & turgor (visual assessment)
  □ Check soil moisture (VWC reading)
  □ Note any visible pest/disease signs
  → Record in Daily Log Sheet (Section 5)

▶ MIDDAY (12:00-14:00):
  □ Check light intensity (PPFD reading)
  □ Verify VPD is in target range
  □ Check EC and pH readings
  □ Monitor irrigation cycles (if manual)
  → Compare against setpoints (control_algorithm.py)

▶ EVENING (17:00-19:00):
  □ Check water uptake rate (L/day total)
  □ Visual leaf assessment (size, color, damage)
  □ Check nutrient solution temperature
  □ Verify no equipment failures
  → Log any deviations

▶ WEEKLY (Sunday):
  □ Photogrammetry shoot (structural assessment)
  □ Tissue sample lab analysis (N, P, K, Ca, Mg)
  □ Root inspection (if accessible: color, smell)
  □ Clean sensors (EC, pH probes)
  □ Back up system logs
  → Update Phase History

═══════════════════════════════════════════════════════════════════════════════
SECTION 2: CRITICAL METRICS & ALERT THRESHOLDS
═══════════════════════════════════════════════════════════════════════════════

METRIC 1: VPD (Vapor Pressure Deficit)
┌─────────────────┬──────┬──────┬──────┬──────┐
│ Phase           │ LOW  │ OK   │ HIGH │ CRIT │
├─────────────────┼──────┼──────┼──────┼──────┤
│ INIT            │ 0.5  │0.6-0.9 │1.0  │ 1.2+ │
│ VEG             │ 0.9  │1.0-1.4 │1.5  │ 1.8+ │
│ TRANSITION ⚠️   │ 0.7  │0.8-1.1 │1.2  │ 1.4+ │
│ GENERATIVE      │ 0.9  │1.0-1.3 │1.4  │ 1.6+ │
│ BULKING         │ 1.0  │1.1-1.4 │1.5  │ 1.8+ │
│ RIPENING        │ 0.9  │1.0-1.3 │1.4  │ 1.6+ │
└─────────────────┴──────┴──────┴──────┴──────┘

ACTION RULES:
  • VPD < LOW: Too humid → ↓ misting, ↑ ventilation, ↓ irrigation
  • VPD > HIGH: Too dry → ↑ humidity, ↓ temperature (evening cooling)
  • TRANSITION phase: Keep VPD stable (±0.2 kPa) - any spike = stress signal

METRIC 2: EC (Electrical Conductivity)
┌─────────────────┬──────┬──────┬──────┬──────┐
│ Phase           │ LOW  │ OK   │ HIGH │ CRIT │
├─────────────────┼──────┼──────┼──────┼──────┤
│ INIT            │ 0.8  │1.0-1.3 │1.5  │ 1.8+ │
│ VEG             │ 1.2  │1.3-1.6 │1.8  │ 2.2+ │
│ TRANSITION      │ 1.4  │1.5-1.8 │2.0  │ 2.4+ │
│ GENERATIVE      │ 1.5  │1.6-1.9 │2.1  │ 2.5+ │
│ BULKING         │ 1.7  │1.8-2.1 │2.3  │ 2.8+ │
│ RIPENING        │ 1.5  │1.6-1.9 │2.1  │ 2.5+ │
└─────────────────┴──────┴──────┴──────┴──────┘

ACTION RULES:
  • EC > HIGH: Roots getting stressed → Dilute (↑ water ratio), ↓ nutrients
  • EC < LOW: Insufficient nutrition → ↑ nutrient dosing
  • EC jump (+0.3 in 24h): Check for salt accumulation or sensor error

METRIC 3: VWC (Volumetric Water Content)
┌─────────────────┬──────┬──────┬──────┬──────┐
│ Phase           │ DRY  │ OK   │ WET  │ CRIT │
├─────────────────┼──────┼──────┼──────┼──────┤
│ INIT            │ 50   │52-58 │ 60   │ 65+  │
│ VEG             │ 58   │60-68 │ 70   │ 75+  │
│ TRANSITION      │ 55   │58-63 │ 65   │ 70+  │
│ GENERATIVE      │ 55   │57-63 │ 65   │ 70+  │
│ BULKING         │ 58   │60-68 │ 70   │ 75+  │
│ RIPENING        │ 48   │50-58 │ 60   │ 65+  │
└─────────────────┴──────┴──────┴──────┴──────┘

ACTION RULES:
  • VWC > WET: Risk of root rot → ↓ irrigation, improve drainage/aeration
  • VWC < DRY: Water stress → Increase irrigation frequency or volume
  • Fluctuation > 10% in 1 day: Check sensor calibration or system leak

METRIC 4: pH
┌─────────────────┬──────┬──────┬──────┬──────┐
│ All phases      │ <5.5 │5.6-6.5 │>7.0 │ >7.5 │
│ Target          │ LOW  │ OK   │ HIGH │ CRIT │
└─────────────────┴──────┴──────┴──────┴──────┘

ACTION RULES:
  • pH > 7.0: Limestone precipitation (nutrient lock-up) → Add pH-down
  • pH < 5.5: Acid shock, possible H⁺ toxicity → Add pH-up (KOH)
  • Stable target: 6.0-6.2 (optimal nutrient availability)

METRIC 5: PPFD (Photosynthetic Photon Flux Density)
┌─────────────────┬──────┬──────┬──────┬──────┐
│ Phase           │ LOW  │ OK   │ HIGH │ CRIT │
├─────────────────┼──────┼──────┼──────┼──────┤
│ INIT            │ 200  │300-400 │ 500  │ 600+ │
│ VEG             │ 600  │700-900 │1000  │1200+ │
│ TRANSITION      │ 800  │900-1100 │1200 │1400+ │
│ GENERATIVE      │ 900  │1000-1200 │1300 │1500+ │
│ BULKING         │1000  │1100-1300 │1400 │1600+ │
│ RIPENING        │ 900  │1000-1200 │1300 │1500+ │
└─────────────────┴──────┴──────┴──────┴──────┘

ACTION RULES:
  • PPFD > HIGH + VPD low: Photo-inhibition risk → ↓ light 10%, ↑ VPD
  • PPFD < LOW: Insufficient for growth → ↑ light intensity or duration
  • Photosynthesis ceiling: PPFD × CO₂ × Temp interaction

METRIC 6: Temperature Day/Night Difference
┌─────────────────┬──────┬──────┬──────┬──────┐
│ Phase           │ LOW  │ OK   │ HIGH │ CRIT │
├─────────────────┼──────┼──────┼──────┼──────┤
│ INIT            │ 2°C  │3-5°C │ 8°C  │10°C+ │
│ VEG             │ 3°C  │4-6°C │ 9°C  │12°C+ │
│ TRANSITION ⚠️   │ 2°C  │3-4°C │ 6°C  │ 8°C+ │
│ GENERATIVE      │ 3°C  │4-6°C │ 8°C  │10°C+ │
│ BULKING         │ 4°C  │5-7°C │10°C  │12°C+ │
│ RIPENING        │ 5°C  │6-8°C │12°C  │15°C+ │
└─────────────────┴──────┴──────┴──────┴──────┘

ACTION RULES:
  • Day-night = 0°C (no drop): → Program night cooling (5°C below day)
  • Day-night > HIGH: Risk of sugar exfiltration → Moderate cool

═══════════════════════════════════════════════════════════════════════════════
SECTION 3: PHASE-SPECIFIC INTERVENTION POINTS
═══════════════════════════════════════════════════════════════════════════════

▶ INIT PHASE (Days 0-5): "Root Establishment"
────────────────────────────────────────────────

Critical Decision Point 1: GERMINATION SUCCESS
  Indicator: Radicle emergence + first leaf unfolding
  Intervention: 
    • If slow root: ↑ humidity, ↓ light to 300 PPFD
    • If slow leaf: Check seedling for vigor, light may be too low

Critical Decision Point 2: VWC STABILITY
  Indicator: Consistent 52-58% (not fluctuating)
  Intervention:
    • If fluctuating: Reduce irrigation frequency, improve sensor calibration
    • Root zone must be stable for microbial colonization

MANUAL OVERRIDES AVAILABLE:
  → extend_init_phase (if roots not established)
  → force_vegetative (if good root vigor detected)

─────────────────────────────────────────────────────────────────────────────

▶ VEGETATIVE PHASE (Days 5-15): "Leaf & Root Expansion"
─────────────────────────────────────────────────────────

Critical Decision Point 1: GROWTH RATE ASSESSMENT (Day 7-10)
  Indicator: Relative Growth Rate (RGR) = (ln(W₂/W₁))/(t₂-t₁) [g/day]
  Target: 5-15 g/day (species-dependent)
  Intervention:
    • RGR < 5: Boost N, ↑ PPFD, check for pH/EC issues
    • RGR > 20: May be too vigorous → Slight N reduction

Critical Decision Point 2: LEAF MORPHOLOGY
  Indicator: Leaf Area Index (LAI), internode length, leaf angle
  Target:
    • LAI: 3-6 m²/m² (optimal canopy)
    • Internode: 4-8 cm (not too compact, not too stretched)
  Intervention:
    • Too compact (internode < 3 cm): ↑ FR light (20%), ↑ photoperiod
    • Too stretched (internode > 10 cm): ↓ N, ↑ light intensity
    • Narrow leaves: ↑ P, improve light quality

Critical Decision Point 3: LIGHT EFFICIENCY
  Indicator: Photosynthesis rate per unit light
  Measurement: Portable PAM fluorimeter (optional)
  Intervention:
    • Fv/Fm < 0.75: Light stress → ↓ PPFD 20%, ↑ VPD to allow cooling
    • Poor stomatal conductance: Check humidity/VPD

MANUAL OVERRIDES AVAILABLE:
  → boost_growth (↑ N, ↑ light, expand VWC window)
  → compact_growth (↓ N, ↓ FR, tighter spacing)
  → force_transition (if structure is sufficient)

─────────────────────────────────────────────────────────────────────────────

▶ TRANSITION PHASE (Days 15-18): "🚨 CRITICAL STATE MACHINE"
────────────────────────────────────────────────────────────

⚠️ WARNING: Highest-sensitivity period. Any error here cascades through final product.

Critical Decision Point 1: HORMONAL SWITCH DETECTION (Day 15-16)
  Biological Signals:
    • Cessation of new leaf primordia
    • Flower bud differentiation (microscopy: observation of sepal/petal primordia)
    • Shift from apex dominance to lateral branching
  Measurement: 
    • Weekly photo analysis (shoot architecture change)
    • Cytokinin/Auxin ratio adjustment
  Intervention:
    • If slow flowering: ↑ P, ↓ N, ↓ FR spectrum, reduce photoperiod to 12h
    • If pre-mature flowering: ↑ N, extend vegetative (hold_vegetative override)

Critical Decision Point 2: VPD STABILITY (CRUCIAL)
  Target Range: 0.8-1.1 kPa (very narrow!)
  Measurement: Every 2 hours during day, continuous logging
  Intervention:
    • Spike > 1.2: Immediate ↓ temp or ↑ humidity (Ca transport block)
    • Drop < 0.7: ↑ ventilation, ↓ misting
    • Any fluctuation > 0.3 kPa in 30 min: Check fan/humidifier

Critical Decision Point 3: EC CONTROL (Salt buildup risk)
  Target: 1.5-1.8 mS/cm (narrow, slightly higher to drive K uptake)
  Measurement: Daily logging
  Intervention:
    • If EC rises > 2.0: Immediate 10% water exchange (dilute)
    • If EC drops < 1.4: Add nutrition proportionally

Critical Decision Point 4: NITROGEN RAMP DOWN
  Current N: 50% of ratio (from VEGETATIVE)
  Target: Ramp to 35% by end of phase
  Method: Gradual reduction every 12h
  Intervention:
    • If leaves yellow early: Slow N reduction
    • If leaves stay dark green: Acceptable (indicates high N buffer)

SYSTEM PERFORMANCE: Expected Outcome
  ✓ End of TRANSITION: Visible flower bud initiation on all plants
  ✓ EC stable, pH 6.0±0.2
  ✓ No Ca/Mg deficiency visible
  ✓ Plant architecture = dense, compact (not stretched)

MANUAL OVERRIDES AVAILABLE:
  → hold_vegetative (delay flowering if structure not ready)
  → force_flowering (trigger GENERATIVE if biological signals are weak)
  → stabilize_vpd (lock current VPD, disable humidity auto-control)

─────────────────────────────────────────────────────────────────────────────

▶ GENERATIVE PHASE (Days 18-25): "Flower Initiation"
──────────────────────────────────────────────────────

Critical Decision Point 1: FLOWER DENSITY ASSESSMENT (Day 20-22)
  Indicator: Flower count per node, clustering
  Target: 3-8 flowers/node (species-dependent)
  Intervention:
    • Low density: ↑ P, stable cool nights, no stress
    • High density: Risk of flower drop → Ensure K is high, VPD stable

Critical Decision Point 2: FRUIT SET ESTIMATION (Day 23-24)
  Indicator: % of flowers that set fruit (visual)
  Target: 70-90%
  Intervention:
    • Low set: ↑ pollination support (air movement), check for boron deficiency
    • Perfect conditions likely if EC stable, VPD 1.0-1.3 kPa

MANUAL OVERRIDES AVAILABLE:
  → boost_fruiting (↑ P, ↑ K, stable EC, stable VPD)

─────────────────────────────────────────────────────────────────────────────

▶ BULKING PHASE (Days 25-50): "★ MAIN PRODUCTION - Yield Critical"
────────────────────────────────────────────────────────────────────

This phase has the longest duration and largest economic impact.

Critical Decision Point 1: GROWTH RATE MONITORING (Weekly)
  Indicator: Fruit diameter increase [mm/day]
  Target: 
    • Week 1: 2-3 mm/day
    • Week 2: 1.5-2 mm/day (slowing as size increases)
  Measurement: Calipers or photogrammetry (measure same fruit)
  Intervention:
    • Growth slowing too fast: ↑ water, ↑ K, ensure Ca/Mg adequate
    • Growth too slow: Check for pest damage, light limitation

Critical Decision Point 2: SUGAR ACCUMULATION (Week 2-3 of BULKING)
  Indicator: Brix, flavor compounds (sensory assessment)
  Target: Brix increasing 0.5-1.0° per week
  Measurement: Refractometer (sample tissue), taste test
  Intervention:
    • High Brix early: ↑ light, maintain stable water (concentrate sugars)
    • Low Brix: ↑ photoperiod, optimize VPD for photosynthesis

Critical Decision Point 3: WATER & K DYNAMICS (Critical)
  Indicators: 
    • Water uptake: 20-40 L/day (plant dependent)
    • K uptake: Monitor EC drop (should be gradual)
  Target: K-driven osmosis is the main bulk-fill mechanism
  Intervention:
    • If EC drops too fast: K is being depleted → ↑ K dosing
    • If EC stable: Balance is good, continue
    • If water uptake drops: May indicate root issues or EC stress

QUALITY vs. YIELD Decision (Mid-bulking, Day 35):
  ✗ Quality Boost Mode: ↑ K, ↓ N, tighter water control, extend ripening
  ✓ Yield Mode: Maintain high water uptake, K:N = 3:1, push ripening faster

MANUAL OVERRIDES AVAILABLE:
  → quality_boost (↑ K to 65%, ↓ N to 10%, tighter VWC)
  → yield_boost (↑ light 10%, maintain high water uptake)
  → extend_bulking (delay ripening if size still increasing)

─────────────────────────────────────────────────────────────────────────────

▶ RIPENING PHASE (Days 50-60): "Color, Flavor, Dry Matter"
────────────────────────────────────────────────────────────

Critical Decision Point 1: COLOR DEVELOPMENT
  Indicator: Hue, saturation (visual or spectrophotometer)
  Target: Full color development (species-specific)
  Intervention:
    • Delayed color: ↑ FR light (supports carotenoid synthesis)
    • Weak flavor: ↑ day-night temperature difference (5-8°C), ↑ K

Critical Decision Point 2: DRY MATTER ACCUMULATION
  Indicator: Fruit firmness, tissue density
  Target: DM% increases 1-2% per week
  Measurement: Brix (proxy), destructive sampling (optional)
  Intervention:
    • Slow DM gain: ↑ light, slightly reduce water (concentrate)
    • Good progress: Maintain current conditions

Critical Decision Point 3: RIPENING QUALITY CHECK (Day 57-58)
  Sensory assessment: Taste, aroma, texture
  Decision: Ready to harvest?
    • If YES: → STABILIZATION phase, prepare harvest
    • If NO: Extend ripening 2-3 more days

MANUAL OVERRIDES AVAILABLE:
  → speed_ripening (↓ N, ↓ water, ↑ light)
  → extend_ripening (maintain current conditions, delay harvest)

─────────────────────────────────────────────────────────────────────────────

▶ STABILIZATION PHASE (Days 60+): "Harvest Ready"
───────────────────────────────────────────────────

No growth expected. Final QA & harvest logistics.

Metrics:
  • Maintain 95%+ harvest readiness
  • Hold temperature steady (no fluctuations)
  • Continue light to prevent senescence

Trigger Harvest:
  → harvest_now (trigger harvest procedure)

═══════════════════════════════════════════════════════════════════════════════
SECTION 4: TROUBLESHOOTING & DECISION TREES
═══════════════════════════════════════════════════════════════════════════════

PROBLEM 1: Yellowing Leaves (Nitrogen Deficiency)
────────────────────────────────────────────────
Symptoms: Lower/older leaves yellow first, veins stay green initially

Diagnosis Tree:
  Q1: Is it in VEGETATIVE or TRANSITION phase?
    → VEG: Should not happen (N ratio = 50%). Check for:
        • pH too high (> 6.8) → N lock-up → Add pH-down
        • EC too high (> 2.0) → Salt stress blocks uptake → Dilute
        • Temperature too low (< 15°C) → Reduces uptake → Heat
    → TRANSITION: Expected! (gradual N ramp-down to 35%)
      • If too rapid: Extend TRANSITION phase, slow N reduction

Solution:
  Step 1: Check pH (should be 6.0-6.2)
  Step 2: Check EC (should be in range)
  Step 3: If both OK → N concentration is legitimately low
  Step 4: If N-deficient, restore by:
    • Dilute solution 20% (removes excess salt)
    • ↑ N ratio 10% points
    • Wait 3-5 days for recovery

─────────────────────────────────────────────────────────────────────────────

PROBLEM 2: Purple/Red Discoloration (Phosphorus or Cold Stress)
───────────────────────────────────────────────────────────────
Symptoms: Purpling on stems, leaf undersides, especially young leaves

Diagnosis Tree:
  Q1: What is the temperature?
    → < 12°C day temp: COLD STRESS. Solution: ↑ heating
    → > 18°C day temp: Likely P deficiency. Check:
        • Is pH correct? (P uptake is pH-sensitive, optimal 6.0-6.5)
        • Is EC adequate? (if too low, insufficient P supply)

Solution:
  Step 1: Measure leaf temperature (target: 18-24°C)
  Step 2: If cold: Increase heating
  Step 3: If warm but purpling: ↑ P concentration (+5% points in ratio)
  Step 4: Improve light intensity (stimulates P uptake)

─────────────────────────────────────────────────────────────────────────────

PROBLEM 3: Tip Burn (Calcium Deficiency - Most Critical)
──────────────────────────────────────────────────────────
Symptoms: Brown/necrotic tips on new leaves, especially during TRANSITION

⚠️ ROOT CAUSE: Almost always linked to VPD spike or water stress
   Ca is transported passively via transpiration (water stream).
   If VPD drops or water uptake is disrupted → immediate Ca starvation of new growth.

Diagnosis Tree:
  Q1: What was VPD in the last 48 hours?
    → VPD spiked > 1.5 kPa or dropped < 0.6 kPa: VPD stress → FIX FIRST
    → VPD stable: Check water regime

  Q2: What was water uptake like?
    → Dropped significantly: Irrigation malfunction or root disease
    → Stable: Ca concentration may be low

Solution (Priority order):
  Step 1: STABILIZE VPD (target: 1.0-1.2 kPa, hold for 48h)
  Step 2: Check irrigation system (no blockages?)
  Step 3: Increase Ca concentration:
    • If EC < 1.5: ↑ overall EC, Ca follows
    • If EC OK: ↑ Ca specifically (add more fertilizer with Ca)
  Step 4: Monitor new growth (takes 3-5 days for recovery signal)

Prevention (TRANSITION phase especially):
  • Keep VPD ±0.2 kPa (no sudden changes)
  • Ensure water uptake is consistent
  • Consider humidity buffering (fog system or humidifier)

─────────────────────────────────────────────────────────────────────────────

PROBLEM 4: Low Yield / Poor Fruit Set
──────────────────────────────────────
Symptoms: Few fruits, many aborted flowers, or small final size

Diagnosis Tree:
  Q1: When did quality drop?
    → During GENERATIVE: Pollination or stress issue
      • Check: Were flowers pollinated? (visual: center stigma should have pollen)
      • Solution: ↑ air movement (improves pollination), hand-pollinate if needed
    → During BULKING: Growth slowed or stress occurred
      • Check: Water uptake dropped? EC spiked? Temperature shock?

  Q2: Is it a structural issue (too few flowers) or a load issue (too many aborted)?
    → Too few flowers: N was reduced too early → Extend TRANSITION
    → Too many abort: Stress during fruit set (heat, water stress, etc.)

Solution:
  Step 1: Review logs from GENERATIVE phase
  Step 2: If low flower count: Next cycle, extend TRANSITION
  Step 3: If high abort: Check environmental logs for stress signals
  Step 4: For current cycle: Optimize remaining fruit
    • Reduce competing sinks (prune weak fruit)
    • ↑ K, stable water, optimal light

─────────────────────────────────────────────────────────────────────────────

PROBLEM 5: Bounding / Excessive Growth
────────────────────────────────────────
Symptoms: Very large, vigorous plants; internode stretch; risk of collapse

Diagnosis Tree:
  Q1: Is it VEG phase?
    → Yes: This is normal. Can continue.
    → No: Growth should be slowing by TRANSITION+

  Q2: What is N ratio?
    → > 50% in VEG: Aggressive growth mode (OK if structural support exists)
    → > 35% in TRANSITION/GENERATIVE: Too high, reduces flowering

Solution:
  Step 1: Assess structure (stems, support system)
  Step 2: If concern: Gradually ↓ N to target ratio
  Step 3: ↑ light intensity (promotes structural strength)
  Step 4: Verify photoperiod is not too long (keep ≤ 20h in VEG)

═══════════════════════════════════════════════════════════════════════════════
SECTION 5: LOG SHEET TEMPLATES
═══════════════════════════════════════════════════════════════════════════════

DAILY MONITORING LOG
────────────────────
Date: ________    Cycle Day: ____    Phase: _______________

TIME    PPFD    VPD     VWC     EC      pH    Temp(d/n)   Notes
─────────────────────────────────────────────────────────────────
06:00   ____    ____    ____    ____    ____   ____/____   
12:00   ____    ____    ____    ____    ____   ____/____   
18:00   ____    ____    ____    ____    ____   ____/____   

Visual Assessment (circle concerns):
  Leaf Color:    Normal / Pale / Yellow / Purple
  Turgor:        Normal / Wilted / Turgid
  Pests/Disease: None / Spotted / Describe: __________
  Structural:    Upright / Leaning / Lodged

Water Uptake: ____ L/day
Irrigation Events: ____ (number of cycles)

Issues/Actions Taken:
_________________________________________________________________

Operator Sign: ____________    Time: _______

─────────────────────────────────────────────────────────────────────

WEEKLY ASSESSMENT LOG
─────────────────────
Week of: ________    Cycle Days: __-__    Phase: _______________

MEASUREMENTS:
  Shoot Height: _____ cm (↑/↓ from last week: ____)
  Leaf Area (estimate): _____ m²
  Fruit/Flower Count: _____ 
  Brix (refractometer): _____°
  Stem Diameter: _____ mm

TISSUE ANALYSIS (Lab results if available):
  N: _____ (target: ____)
  P: _____ (target: ____)
  K: _____ (target: ____)
  Ca: _____ (target: ____)
  Mg: _____ (target: ____)

PHOTO DOCUMENTATION:
  Uploaded: Y/N    File: __________

ALERTS TRIGGERED:
  □ None
  □ VPD high/low
  □ EC out of range
  □ pH drift
  □ Nutrient deficiency visible
  □ Pest/Disease detected
  □ Equipment malfunction
  Describe: ________________________________________________

PHASE DECISION:
  □ Continue current phase
  □ Advance to next phase (override)
  □ Hold current phase (extend)
  □ Manual intervention: ___________________________________

Operator Sign: ____________    Time: _______

═══════════════════════════════════════════════════════════════════════════════
END OF OPERATOR PROTOCOL
═══════════════════════════════════════════════════════════════════════════════
"""

# This file is documentation. Can be rendered as Markdown in UI.
