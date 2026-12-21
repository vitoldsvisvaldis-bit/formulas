# CEA Tools

## Unified interface

- [CEA Intelligence Console](./CEA-INTELLIGENCE-DASHBOARD/index.html) — unified navigation and overview with the complete original climate, nutrient-recipe, and lighting modules embedded in their respective tabs.

The console embeds the canonical source files rather than reimplementing or reducing their functionality:

- [Climate / VPD](../../../widget_882baac2-ec4f-47c2-9717-198f92964d98.html) — VPD-zone map, quadrant view, temperature / humidity controls, and dew-point calculation.
- [Nutrient recipe / EC](../../../widget_2760d2a8-4154-48ca-8409-cae9d2e68ccc.html) — 12-week nutrient matrix, six preparation components, 10 L batch calculation, mixing sequence, EC / pH references, and trend chart.
- [Lighting spectrum](../../../widget_252c22aa-fc0a-4228-8bd8-25eff9202ba4.html) — five spectral channels, 12-week view, 24-hour schedule, phase selection, and channel visibility controls.

The unified week selector synchronizes the nutrient and lighting modules. Climate temperature and humidity are mirrored from the console scenario inputs. Each embedded module also retains its own controls and can be opened separately.

The additional UUID-named HTML files were byte-identical copies of these three widgets. They remain as compatibility redirects to the corresponding tab in the unified console.

## Runtime dependencies

- The climate visualization uses its own Canvas rendering.
- The nutrient and lighting charts load Chart.js from jsDelivr; the nutrient chart also loads Chart.js DataLabels from jsDelivr. Those two modules therefore require network access to load their chart libraries. They are not fully offline while those CDN references remain.
- The console itself makes no application API calls and has no sensor, controller, or actuator connection.

## Model / safety boundary

- Values are scenario inputs and model references, not live telemetry or validated process setpoints.
- No controller setpoint writes and no actuator path.
- Risk boundaries are outer review limits, separate from stage-specific reference bands.
- EC below 0.5 mS/cm is treated contextually during the modeled flush stage; it is not automatically reported as nutrient deficiency.
- CO₂ above 1200 ppm is outside the model reference interval, not a toxicological limit.
- Lighting channel values are inherited relative units, not calibrated PPFD.
- The nutrient model labels weeks 5–8 as flowering, while the lighting model labels weeks 5–6 as pre-flowering; the console does not silently reconcile this source-data mismatch.
