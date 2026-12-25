![Finance publique & inflation — Freddy Asiani](docs/banner.svg)

# Finance publique & inflation | Public finance & inflation
### RDC · Kenya · Rwanda · Zambia | 2015–2024

[Profil GitHub](https://github.com/Frederic-Asiani) · [Travaux sélectionnés](https://frederic-asiani.github.io/index.html#selection) · [Étude détaillée](https://frederic-asiani.github.io/projets/09-python-macro-finance/)

![Trajectoires fiscales et inflation](figures/fiscal-trends.png)

## FR — Étude de cas

**Question :** que révèle une lecture conjointe de la dette publique brute, du solde des administrations publiques et de l'inflation en RDC, par rapport à trois économies africaines choisies à titre comparatif ?

En 2024, la RDC présente une dette publique brute de **17,3 % du PIB**, un solde de **−1,7 % du PIB** et une inflation moyenne annuelle de **17,7 %**. La dette s'est accrue de 7,1 points de PIB entre 2015 et 2024 tandis que l'inflation a reculé de 2,2 points en un an. Un niveau de dette relativement faible ne suffit donc pas, à lui seul, à décrire la stabilité macroéconomique.

| Économie | Dette/PIB | Solde/PIB | Inflation |
|---|---:|---:|---:|
| RDC | 17,3 % | −1,7 % | 17,7 % |
| Kenya | 67,3 % | −5,7 % | 4,5 % |
| Rwanda | 63,4 % | −6,2 % | 4,8 % |
| Zambie | 125,5 % | −3,5 % | 15,0 % |

Les médianes des trois seuls comparateurs sont respectivement 67,3 %, −5,7 % et 4,8 %. Ce sont des repères descriptifs, pas un agrégat régional, une norme ou une notation.

## EN — Case study

**Question:** what does the joint reading of public debt, fiscal balance and inflation tell us about the DRC compared with three deliberately selected African economies?

In 2024, DRC gross public debt was **17.3% of GDP**, net lending/borrowing **−1.7% of GDP**, and annual average CPI inflation **17.7%**. Debt rose 7.1 percentage points of GDP since 2015, while inflation eased 2.2 points from 2023. A relatively low debt ratio alone does not establish macroeconomic stability. The table above uses official WEO data; the median of the three selected comparators is a descriptive reference only.

[2024 comparison chart](figures/fiscal-2024-comparison.png) · [Complete results](results.json) · [Source metadata](data/sources.json)

## Méthode / Method

- Official IMF World Economic Outlook, October 2026 vintage: 40 economy-years × 3 indicators, 120 observed data cells, 2015–2024. No forecasts included.
- Python: ingest cached data, validate country-year uniqueness, coverage and completeness, calculate changes in percentage points and selected peer medians, render charts, export machine-readable results.
- Debt: general government gross debt as % of GDP (stock). Fiscal balance: general government net lending/borrowing in % of GDP (flow). Inflation: annual average CPI percentage change.
- No missing values or duplicate economy-year keys. No imputation, interpolation, model fitting or forecasting.

**Limites / Limitations:** les historiques WEO peuvent comprendre des estimations et être révisés. Les définitions institutionnelles et la valorisation peuvent différer entre pays. La dette brute ne mesure pas le service de la dette ni sa soutenabilité. Le solde n'est pas le solde primaire ; l'inflation n'est pas une mesure du bien-être. Comparaison descriptive à quatre économies, aucune inférence causale. / Historical WEO figures may be estimates, rounded and revised; comparability varies by country. Debt is not debt service or sustainability, fiscal balance is not primary balance, and inflation is not welfare. Descriptive comparison only, not causal or investment advice.

## Reproduction

Run from the project root, using Python 3.10+:

```bash
python -m venv .venv
# Activate the virtual environment for your OS.
pip install -r requirements.txt
python analysis.py
python -m unittest -v test_analysis.py
```

The analysis is fully offline from the cached dataset. Optional source refresh (`python extract.py`) needs internet and may retrieve a newer WEO vintage with revised values. It is not required for reproducing this snapshot. See [QA](QA.md).

| File | Purpose |
|---|---|
| `data/weo_2015_2024.csv` | Exact cached WEO values, normalized country/year table |
| `data/sources.json` | URLs, vintage, units and retrieval metadata |
| `extract.py` | Official API extraction |
| `analysis.py` | Reusable validation, analytics and visualization |
| `analysis_data.csv`, `comparison_2024.csv`, `results.json` | Derived, machine-readable results |
| `fiscal-analysis.ipynb` | Guided notebook (optional Jupyter environment) |
| `figures/` | PNG and SVG visualizations |
| `test_analysis.py` | Independent arithmetic and structural tests |

## Source & attribution

International Monetary Fund (IMF), [World Economic Outlook (October 2026), DataMapper](https://www.imf.org/external/datamapper/datasets/WEO); accessed 25 December 2026. [API](https://www.imf.org/external/datamapper/api/help) · [WEO disclaimer](https://www.imf.org/en/publications/weo/weo-database/disclaimer) · [IMF terms](https://www.imf.org/en/About/copyright-and-terms). Source figures have not been altered; derived changes/medians, visualizations and interpretation are original analyses. Educational portfolio case, not IMF-endorsed; IMF source-data terms continue to apply.


---
**Freddy Asiani — Data Analytics Studio 2027** · [Portfolio](https://frederic-asiani.github.io/) · [LinkedIn](https://www.linkedin.com/in/freddy-asiani/)

## Contrôle qualité & périmètre / Quality review

Étude de démonstration élaborée avec assistance technique. Les résultats de l’instantané WEO ont été reproduits ; aucune approbation du FMI ni mission client n’est revendiquée. Le notebook doit être exécuté avec le projet complet.

[Contrôles réalisés, limites et améliorations](https://frederic-asiani.github.io/projets/09-python-macro-finance/#qualite).
