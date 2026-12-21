# CEA Tools

## Unified interface

- [CEA Intelligence Console](./CEA-INTELLIGENCE-DASHBOARD/index.html) — unified climate/VPD, root-zone, nutrient recipe, EC trend, and lighting spectrum / photoperiod dashboard.

## Standalone source widgets

The original specialist views remain available in the repository root:

- [Climate / VPD](../../../widget_882baac2-ec4f-47c2-9717-198f92964d98.html)
- [Nutrient recipe / EC](../../../widget_2760d2a8-4154-48ca-8409-cae9d2e68ccc.html)
- [Lighting spectrum](../../../widget_252c22aa-fc0a-4228-8bd8-25eff9202ba4.html)

The additional UUID-named HTML files were byte-identical copies of these three widgets. They are retained as small compatibility redirects to the unified console, so old file URLs continue to resolve without maintaining duplicate application code.

## Model / safety boundary

- Browser-only local simulation; no live sensor inputs or API calls.
- No controller setpoint writes and no actuator path.
- Risk boundaries are outer review limits, separate from stage-specific reference bands.
- EC below 0.5 mS/cm is treated contextually during the modeled flush stage; it is not automatically reported as nutrient deficiency.
- CO2 above 1200 ppm is outside the model reference interval, not a toxicological limit.
- Lighting channel values are inherited relative units, not calibrated PPFD.
