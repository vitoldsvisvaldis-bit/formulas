# CROP STEERING QUICK START
## Operator's Practical Workbook

**For Hands-On Use in the Greenhouse**

---

## 1. YOUR FIRST 10 MINUTES

### Step 1: Login to Dashboard
```
http://<greenhouse-ip>:5000
```

### Step 2: Start New Cycle
Click: **[START CYCLE]** button

Expected response:
```
✓ Phase: INIT
✓ Day 0/5 
✓ All systems initialized
```

### Step 3: Take Baseline Photos
- Shoot full plant top-down (for area measurement)
- Shoot full plant side-view (for height)
- Label: "Day-0_INIT"
- Upload to system or local archive

### Step 4: Record Initial Metrics (Log Sheet 1)

```
┌─────────────────────────────────────────┐
│ STARTUP LOG - CYCLE DAY 0               │
├─────────────────────────────────────────┤
│                                         │
│ Temperature: ____ °C (day/night: __/__)│
│ Humidity: ____ % (VPD: ____ kPa)        │
│ Light: ____ PPFD (spectrum: __/__)      │
│ Soil VWC: ____ % (target: 52-58%)       │
│ EC: ____ mS/cm (target: 1.0-1.3)        │
│ pH: ____ (target: 6.0-6.2)              │
│                                         │
│ Germination status:  □ Seed  □ Radicle │
│                     □ First leaf       │
│                                         │
│ Any issues? _________________________  │
│                                         │
│ Operator: ________________ Time: _____ │
└─────────────────────────────────────────┘
```

**Dashboard should show:**
- ✓ Green lights on all major metrics
- ✓ Phase: INIT (light green)
- ✓ No alerts

---

## 2. DAILY CHECKLIST (Repeat Mornings Only)

### 06:00-08:00 AM ROUTINE

**[5 minutes]** Open Dashboard
- Check for RED ALERTS (critical: must fix immediately)
- Check for YELLOW ALERTS (warnings: plan correction)
- Copy metrics to Daily Log (section 8)

**[5 minutes]** Visual Inspection
- **Leaf turgor:** Stiff and upright = ✓ | Wilted = ⚠️ need water
- **Leaf color:** Green = ✓ | Yellow = ⚠️ N-low | Purple = ⚠️ P-low or cold
- **Stem:** Thick & strong = ✓ | Thin & weak = ⚠️ not enough light
- **Signs of pests/disease:** Check undersides of leaves

**[3 minutes]** Take Photo
- Same angle as Day 0 (for growth tracking)
- Date stamp: YYYY-MM-DD_Phase_Day#

**[2 minutes]** Log Metrics
- Write down: Temp, RH, VPD, EC, pH, VWC
- Compare against "OK" range in dashboard
- Note any changes from yesterday

**TOTAL TIME: 15 minutes/day**

---

## 3. WHEN YOU SEE A RED ALERT

### Alert: "VPD HIGH" (> 1.2 kPa)
```
IMMEDIATE ACTIONS (pick one or combo):
  ① Drop temperature 2-3°C (turn on cooling fan)
  ② Increase humidity (turn on mister / humidifier)
  ③ Reduce light intensity 10%
  
CHECK IN 30 MINUTES:
  → VPD should drop to 1.0-1.1 kPa
  
IF NOT FIXED after 1 hour:
  → Call technician (humidity system may be broken)
```

### Alert: "EC TOO HIGH" (> phase limit)
```
IMMEDIATE ACTIONS:
  ① Dilute system: drain 20% of water, replace with fresh
  ② Wait 2 hours for stabilization
  
RECHECK:
  → EC should drop 0.2-0.3 mS/cm
  
IF NOT FIXED after 4 hours:
  → Check for salt crystallization on substrate
  → May need complete water change
```

### Alert: "pH OUT OF RANGE" (< 5.5 or > 7.0)
```
IF pH > 7.0 (too high = nutrient lock-up):
  ① Add pH-DOWN: 1 tsp per 20L water
  ② Mix well, wait 2 hours
  
IF pH < 5.5 (too low = H+ toxicity):
  ① Add pH-UP: 0.5 tsp KOH or Na₂CO₃ per 20L water
  ② Mix well, wait 2 hours
  
RECHECK:
  → Should move 0.2-0.5 points toward 6.0-6.2
```

### Alert: "YELLOW LEAVES" (N-deficiency signal)
```
STEP 1: Check pH first
  → If pH > 6.8: This is N lock-up (not shortage)
  → Fix pH (see above)
  
STEP 2: Check EC
  → If EC > 2.0: Salt stress → Dilute 20%
  
STEP 3: If both OK, N is genuinely low
  ① Increase nutrient dosing by 10%
  ② Or: Dilute & re-dose (full solution change)
  ③ Wait 3-5 days for new growth to show green
  
IF NOT improving after 5 days:
  → May be root issue (disease, O₂ starvation)
  → Check roots for smell (rotten = problem)
```

---

## 4. WEEKLY DECISION POINTS

### Every Sunday: Phase Health Review

**Q1: Is the plant healthy?**
- ✓ Green leaves, strong stem → Continue
- ⚠️ Any deficiencies → Correct before advancing

**Q2: Is growth rate on target?**

For **VEGETATIVE** phase (Days 5-15):
- Measure plant height with ruler
- Should increase 2-3 cm since last week
- If < 1 cm: ↑ light, ↑ N, check temp (should be > 20°C)

For **BULKING** phase (Days 25-50):
- Measure fruit diameter (use calipers or ruler)
- Should increase 2-3 mm per day
- If < 1 mm/day: ↑ water (increase irrigation cycles)

**Q3: Photo Documentation**
- Take standardized photos (same angle as Day 0)
- Save as: `YYYY-MM-DD_Phase_Day#_Height-XXcm.jpg`
- Use for historical tracking

---

## 5. CRITICAL PHASE: TRANSITION (Days 15-18)

### ⚠️ THIS IS THE MOST IMPORTANT 3 DAYS ⚠️

**Why?** Any mistake now cascades through final product quality.

### TRANSITION PHASE CHECKLIST

```
┌─────────────────────────────────────────────────────┐
│ TRANSITION PHASE CRITICAL CHECKLIST                 │
│ Days 15-18 - HIGHEST SENSITIVITY ZONE               │
├─────────────────────────────────────────────────────┤
│                                                     │
│ EVERY 4 HOURS during day (06:00-22:00):            │
│ □ Check VPD (target: 0.8-1.1 kPa)                  │
│   Current: ____ kPa → In range? Y/N                 │
│ □ Check EC (target: 1.5-1.8 mS/cm)                 │
│   Current: ____ mS/cm → In range? Y/N               │
│ □ Visual: Any Ca-deficiency spots on new leaves?   │
│   Y/N → If YES, emergency: fix VPD first!          │
│                                                     │
│ ONCE PER DAY (morning):                             │
│ □ Photo of shoot apex (look for flower bud)        │
│   Visible? Y/N / Date: ____                         │
│ □ Check pH (target: 6.0±0.2)                       │
│   Current: ____ → In range? Y/N                     │
│                                                     │
│ EMERGENCY CONTACTS:                                │
│ If VPD spike (> 1.2): Call HVAC tech immediately   │
│ If Ca-deficiency appears: Reduce all activity 50%  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Signs of Successful TRANSITION
- ✓ Flower bud primordia visible (under 10x magnifier)
- ✓ VPD held steady (no spikes > 1.2)
- ✓ EC stable (no jumps > 0.2 mS/cm in 24h)
- ✓ pH 6.0-6.2
- ✓ No Ca-tip-burn on new leaves

### Manual Override: If Things Go Wrong

**If you see flower buds but structure not ready:**
```
ACTION: Hold back flowering
POST /api/v1/crop_steering/override
{
  "override_key": "hold_vegetative",
  "value": 1.0
}
→ Extends VEG phase by 3 days
```

**If no flower signals by Day 17:**
```
ACTION: Force flowering
POST /api/v1/crop_steering/override
{
  "override_key": "force_flowering",
  "value": 1.0
}
→ Advance to GENERATIVE immediately
```

---

## 6. BULKING PHASE TACTICS (Days 25-50)

### ★ This phase = 70% of final yield

**Weekly Decision: Quality vs. Yield**

#### Option A: QUALITY BOOST (best flavor/aroma)
```
POST /api/v1/crop_steering/override
{
  "override_key": "quality_boost",
  "value": 1.0
}

Effects:
  • Reduces N to 15% (was 20%)
  • Increases K to 55% (was 55% → tighter control)
  • Tightens VWC window (60-68% instead of 62-72%)
  • Result: Lower yield but higher sugar + flavor
  
Use when: You have room for 1-2 extra days ripening
```

#### Option B: YIELD BOOST (maximum size)
```
POST /api/v1/crop_steering/override
{
  "override_key": "yield_boost",
  "value": 1.0
}

Effects:
  • Increases light 10% (if system can handle)
  • Maintains high water uptake (20-40 L/day)
  • Keeps N at 15%, K at 55%
  • Result: Larger fruit, slightly less flavor
  
Use when: You need to hit harvest date exactly
```

### Bulking Phase Weekly Milestones

```
WEEK 1 (Days 25-31): Rapid expansion
  □ Fruit diameter: 20-40 mm
  □ Growth rate: 2-3 mm/day
  □ Water uptake: 20-30 L/day
  ACTION if slow: ↑ light 50 PPFD, ↑ K 10%

WEEK 2 (Days 32-38): Filling phase
  □ Fruit diameter: 40-80 mm
  □ Growth rate: 1.5-2 mm/day (slowing)
  □ Brix: ↑ 0.5-1.0° from start
  ACTION if stalled: Check for pest damage, ↑ water

WEEK 3+ (Days 39+): Plateau & ripen
  □ Fruit diameter plateauing (< 1 mm/day growth)
  □ Brix stabilizing or declining (normal)
  □ Sugar concentration peak
  DECISION: Harvest now, or extend 1 week?
```

---

## 7. RIPENING PROTOCOL (Days 50-60)

### Week 1: Color Development

**Visual Checklist:**
- □ Color fully developed (red/orange/yellow depending on crop)
- □ No green patches
- □ Fruit glossy, not dull

**Measurements:**
- Brix: should be 8-15° (crop-dependent)
- Flavor: taste a sample (subjective but important!)
- Texture: should be firm, not mushy

### Week 2: Harvest Readiness

**Final Quality Check:**
- Aroma: strong, sweet, characteristic
- Texture: firm but not hard
- Color: uniform

**If ready: Trigger harvest**
```
POST /api/v1/crop_steering/override
{
  "override_key": "harvest_now",
  "value": 1.0
}
→ Moves to STABILIZATION (final hold state)
```

**If not ready: Extend 2-3 days**
```
POST /api/v1/crop_steering/override
{
  "override_key": "extend_ripening",
  "value": 1.0
}
→ Holds RIPENING conditions for additional time
```

---

## 8. DAILY LOG SHEET (Printable Template)

```
╔════════════════════════════════════════════════════════════════╗
║ DAILY CROP STEERING LOG - GREENHOUSE OPERATIONS               ║
╠════════════════════════════════════════════════════════════════╣
║                                                                ║
║ Date: ____________    Cycle Day: ___    Phase: ________________
║                                                                ║
║ ┌──────────────────────────────────────────────────────────┐   ║
║ │ MORNING METRICS (06:00-08:00)                            │   ║
║ ├──────────────────────────────────────────────────────────┤   ║
║ │ Temperature:  ____ °C   (day/night: ____/____) °C        │   ║
║ │ Humidity:     ____ %    VPD: ____ kPa  [OK □  ⚠️ □]     │   ║
║ │ Light:        ____ PPFD Blue:___% Red:___% FR:___%       │   ║
║ │ Soil VWC:     ____ %    [OK □  DRY □  WET □]             │   ║
║ │ EC:           ____ mS/cm [OK □  LOW □  HIGH □]           │   ║
║ │ pH:           ____      [OK □  LOW □  HIGH □]            │   ║
║ │ Water Uptake: ____ L (since yesterday)                   │   ║
║ │ Pump Cycles:  ____ (manual count)                        │   ║
║ │                                                          │   ║
║ │ Visual Assessment:                                       │   ║
║ │ □ Leaf color: Normal / Pale / Yellow / Purple            │   ║
║ │ □ Turgor:     Good / Slightly wilted / Very wilted       │   ║
║ │ □ Pests/Disease: None / Spotted / Describe: ___________  │   ║
║ │ □ Structural: Upright / Leaning / Lodged                 │   ║
║ │                                                          │   ║
║ └──────────────────────────────────────────────────────────┘   ║
║                                                                ║
║ ┌──────────────────────────────────────────────────────────┐   ║
║ │ DASHBOARD ALERTS (from UI)                               │   ║
║ ├──────────────────────────────────────────────────────────┤   ║
║ │ Alert 1: ________________ Level: □ WARNING  □ CRITICAL   │   ║
║ │ Action taken: _________________________________________   │   ║
║ │                                                          │   ║
║ │ Alert 2: ________________ Level: □ WARNING  □ CRITICAL   │   ║
║ │ Action taken: _________________________________________   │   ║
║ │                                                          │   ║
║ └──────────────────────────────────────────────────────────┘   ║
║                                                                ║
║ ┌──────────────────────────────────────────────────────────┐   ║
║ │ ACTIONS COMPLETED TODAY                                  │   ║
║ ├──────────────────────────────────────────────────────────┤   ║
║ │ □ Photo taken (file: _____________________________)      │   ║
║ │ □ Sensor calibration check                               │   ║
║ │ □ System maintenance (___________________________)        │   ║
║ │ □ Manual override applied: _____________________         │   ║
║ │ □ Other: ________________________________________         │   ║
║ │                                                          │   ║
║ └──────────────────────────────────────────────────────────┘   ║
║                                                                ║
║ Operator Name: ____________________  Time: __________         ║
║ Supervisor Signature: ___________________________ (if needed)  ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
```

---

## 9. EMERGENCY DECISION TREE

### Scenario 1: Plant looks sick (wilting, yellowing)

```
Q1: When did it start?
  → Today: Check VPD & water first (usually problem)
  → 3-5 days ago: Check for nutrient issue (N, P, K, Ca deficiency)
  → Week ago: May be disease or root issue

Q2: Which leaves affected?
  → Bottom/old leaves: Normal senescence OR N-deficiency (mobile nutrient)
  → Top/new leaves: Stress signal OR Ca-deficiency (immobile nutrient) ⚠️
  → Random scattered: Pest damage OR disease

Q3: Check VPD immediately
  → If VPD > 1.3 AND wilting: Emergency - reduce transpiration now
    ACTION: Lower temp 3°C, increase humidity, reduce light 20%
  
  → If VPD normal AND wilting: Water/root issue
    ACTION: Check float trigger, verify pump is running

Q4: If not fixed within 4 hours
  → Call technician / quarantine plant
```

### Scenario 2: Phase not advancing (stuck on same day)

```
Normal progression:
  INIT: Days 0-5 (auto-advance)
  VEG: Days 5-15 (auto-advance)
  TRANSITION: Days 15-18 (auto-advance)
  etc.

If stuck after max_days:
  → Check sensor data: are measurements realistic?
  → If sensors broken: Fix calibration
  → If sensors OK: System will force-advance anyway (timer)
  → Nothing to do, just monitor
```

### Scenario 3: Manual override didn't work

```
Example: Applied "quality_boost" but nothing changed

Troubleshooting:
  1. Check Dashboard: Does override show as ACTIVE?
     → If NO: Refresh page, re-apply
     → If YES: Continue to step 2
  
  2. Check API response for errors
     → Look in browser console (F12)
  
  3. Check if conditions prevented override
     → Some overrides only work in specific phases
     → Example: "quality_boost" only works during BULKING
  
  4. If still stuck: Restart system
     → Power cycle Arduino
     → Refresh Flask server
```

---

## 10. REFERENCE: METRIC TARGETS BY PHASE

```
╔════════════════════════════════════════════════════════════════╗
║ QUICK REFERENCE: SETPOINTS & LIMITS                           ║
╠════════════╦═══════╦═══════╦═══════╦═══════╦═══════╦═══════════╣
║ PHASE      ║ PPFD  ║ VPD   ║ EC    ║ pH    ║ VWC   ║ N:P:K    ║
║            ║ µmol  ║ kPa   ║ mS/cm ║       ║ %     ║ %        ║
╠════════════╬═══════╬═══════╬═══════╬═══════╬═══════╬══════════╣
║ INIT       ║ 300   ║ 0.8   ║ 1.2   ║ 6.0   ║ 55    ║ 30:40:20 ║
║ VEG        ║ 800   ║ 1.2   ║ 1.4   ║ 6.1   ║ 65    ║ 50:20:25 ║
║ TRANSITION ║ 1000  ║ 0.9   ║ 1.6   ║ 6.0   ║ 60    ║ 35:30:30 ║
║ GENERATIVE ║ 1100  ║ 1.1   ║ 1.8   ║ 6.0   ║ 58    ║ 20:35:40 ║
║ BULKING    ║ 1200  ║ 1.3   ║ 2.0   ║ 5.9   ║ 62    ║ 15:25:55 ║
║ RIPENING   ║ 1100  ║ 1.2   ║ 1.8   ║ 5.8   ║ 55    ║ 5:20:70  ║
║ STAB       ║ 800   ║ 1.0   ║ 1.5   ║ 6.0   ║ 50    ║ 2:15:80  ║
╚════════════╩═══════╩═══════╩═══════╩═══════╩═══════╩══════════╝

WARNING RANGES (⚠️):
  VPD: ±0.2 kPa from target (especially TRANSITION)
  EC: -0.2 / +0.3 mS/cm from target
  pH: ±0.3 from target
  VWC: ±8% from target

CRITICAL RANGES (🚨):
  VPD: ±0.4 kPa (anything outside = action needed)
  EC: -0.3 / +0.5 mS/cm
  pH: ±0.5
  VWC: ±12%
```

---

## 11. CONTACT & SUPPORT

**System Issues?**
- Check logs: `/var/log/greenhouse.log`
- Dashboard status: http://localhost:5000/health
- Telegram bot: @CropSteeringBot (if configured)

**Sensor Issues?**
- EC probe: Clean with water, dry, store in storage solution
- pH probe: Calibrate monthly (two-point: pH 7.0 + pH 4.0 or 10.0)
- DHT22: Replace if > 12 months old or readings erratic

**Emergency Phone:**
Write here: ________________________

---

**Version:** 1.0  
**Last Updated:** April 2026  
**Print & Laminate for greenhouse use!**
