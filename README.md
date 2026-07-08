# EpiAge Explorer

Streamlit research platform for methylation-derived age prediction and biological interpretation.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Add your real outputs

- `data/predictions.csv`: `sample_id, actual_age, predicted_age`
- `data/cpg_features.csv`: `cpg, coefficient, gene, chromosome, gene_region, island_context`
- `data/kegg_pathways.csv`: `pathway, p_value, adjusted_p_value, gene_count, genes`
- `models/epia_ge_pipeline.joblib`: fitted prediction object
- `models/model_features.csv`: exact ordered model input CpGs in a column called `cpg`

The prediction page intentionally stays disabled until real artifacts are provided.
