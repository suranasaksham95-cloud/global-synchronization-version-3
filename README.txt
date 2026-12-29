GSR EXPERIMENTAL EVIDENCE PACKAGE

Contents:
- GSR_Experimental_Evidence_Report.docx: report-ready evidence summary grounded in the uploaded notebook.
- overall_model_performance.csv: actual aggregate model metrics from the notebook.
- sector_model_performance.csv: actual sector-level MAE/RMSE outputs.
- training_thresholds.csv: final training-only shock thresholds.
- initial_synchronisation_distribution.csv: actual reported six-market shock-count distribution.
- paired_model_comparisons.csv: actual paired improvement summaries.
- row_level_prediction_records_SCHEMA_ONLY.csv: blank schema for exporting real prediction rows.

IMPORTANT:
The row-level prediction CSV is intentionally schema-only. The notebook stores predictions in in-memory dataframes but does not print/export the complete individual rows in the saved notebook. Re-run the original Colab prediction-generation cells and export predictions_df and predictions_df_83 to obtain the real individual prediction records. Do not fill this schema with invented values.

Research limitations:
- The model tests two sectors only: Agriculture and Manufacturing.
- The test sample is 21 country-year observations / 42 sector records per model.
- Predictive associations do not establish causality.
- Do not claim full global multi-industry forecasting or a completed integrated application.
