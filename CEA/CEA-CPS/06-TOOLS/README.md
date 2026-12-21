# CEA Tools

## Unified widget

- [CEA Unified Workbench](../../../widget_a8a8f5d5-061c-49e1-bf9c-cbf293dd2514.html) — one standalone HTML document with three internal modules and one navigation system.

### Integrated modules

- **Nutrient recipe:** 12-week matrix, six preparation components, 10 L batch calculation, mixing steps, EC/pH, nutrient trend chart.
- **Lighting:** five spectral channels, 12-week chart, 24-hour profile, phase controls, channel visibility.
- **Climate:** VPD map, VPD/quadrant modes, temperature and relative humidity controls, dew-point calculation.

The modules retain their original calculation logic and data. Their styles and DOM access are isolated by module. There are no nested iframes. The unified page provides a sticky three-tab navigation, a shared week selector for nutrient and lighting models, and adjustable interface scale.

The source widgets remain available as standalone files:
- [Nutrient recipe source](../../../widget_2760d2a8-4154-48ca-8409-cae9d2e68ccc.html)
- [Lighting source](../../../widget_252c22aa-fc0a-4228-8bd8-25eff9202ba4.html)
- [Climate source](../../../widget_882baac2-ec4f-47c2-9717-198f92964d98.html)

The legacy UUID URLs for lighting and climate route to the unified widget. The nutrient UUID is the unified file.

## Runtime dependencies and limits

- Chart.js and Chart.js DataLabels are loaded from jsDelivr; chart rendering requires network access.
- Google Fonts are requested by the original Luminous styles; system-font fallbacks remain available.
- The VPD map uses Canvas rendering.
- All values are editable model inputs, not live sensor telemetry.
- The widget has no API, controller setpoint, or actuator connection.
- Stage names differ between the source nutrient and lighting models for several weeks. The combined UI flags these differences rather than silently rewriting either source model.
- Lighting channel values are relative model values, not calibrated PPFD.
