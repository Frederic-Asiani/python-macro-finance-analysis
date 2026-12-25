# Quality assurance / Contrôle qualité

**25 December 2026** • Offline reproduction succeeded from the bundled snapshot. Tested with Python 3.12.16, pandas 2.2.3, NumPy 2.3.5, Matplotlib 3.10.8, IPython 9.19.1.

- 40 exact country-year keys; 120 source indicator values; zero duplicate keys, zero missing values.
- Five automated checks passed: coverage, exact source values and independent decimal arithmetic, persisted JSON agreement, rejection of duplicate/missing observations, and PNG/SVG asset integrity.
- Both PNG graphics rendered at 2072 × 1022 pixels and visually inspected; SVG files parsed.
- Three notebook code cells executed successfully in a shared Python namespace using IPython. Notebook UI not separately tested.
- All results reproduce without network access. Refresh from the IMF live API is optional and can update the source vintage.
- Source numbers, percentage-point changes and comparator medians verified independently from cached CSV. No forecasts, personal records or inference of causation.
