# CEA Tools

## Unified widget

- [CEA Unified Workbench](../../../widget_a8a8f5d5-061c-49e1-bf9c-cbf293dd2514.html) — one standalone HTML document containing all three original CEA modules.

### Integrated modules

- **Nutrient recipe:** 12-week matrix, six preparation components, 10 L batch calculation, mixing steps, EC/pH, nutrient trend chart.
- **Lighting:** five spectral channels, 12-week chart, 24-hour profile, phase controls, channel visibility.
- **Climate:** VPD map, VPD/quadrant modes, temperature and relative humidity controls, dew-point calculation.

The module HTML, calculation data, styles and main scripts are embedded in the unified file. It does not fetch the three source widgets at runtime and does not use nested iframes. Module styles and DOM access are scoped to their respective roots. The interface provides one navigation system, shared week selection for nutrient and lighting modules, a 70–130% interface scale, and one parent `widget-resize` bridge for host-container resizing.

### Runtime dependencies

- Nutrient and lighting charts require Chart.js 4.4.1. The unified widget loads it from cdnjs and falls back to jsDelivr. Both external sources require network access.
- Chart.js is not bundled into the HTML file. If neither source is reachable, the widget displays an explicit chart-dependency error; the climate module remains independent of Chart.js.
- Google Fonts are optional; system-font fallbacks remain available.
- The VPD visualization uses the browser Canvas API.

### Original source files

The canonical source widgets remain unchanged:
- [Nutrient recipe source](../../../widget_2760d2a8-4154-48ca-8409-cae9d2e68ccc.html)
- [Lighting source](../../../widget_252c22aa-fc0a-4228-8bd8-25eff9202ba4.html)
- [Climate source](../../../widget_882baac2-ec4f-47c2-9717-198f92964d98.html)

The legacy UUID URLs for lighting and climate route to the unified widget. The nutrient UUID is the unified file.

### Model / safety boundary

- Values are scenario inputs and model references, not live sensor telemetry or validated process setpoints.
- No application API, controller setpoint write, or actuator route.
- The nutrient model labels weeks 5–8 as flowering, while the lighting model labels weeks 5–6 as pre-flowering; the unified widget flags source-model differences rather than silently reconciling them.
- Lighting channel values are relative model values, not calibrated PPFD.
