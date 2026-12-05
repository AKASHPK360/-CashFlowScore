package com.cashflowscore.service;

import ml.dmlc.xgboost4j.java.Booster;
import ml.dmlc.xgboost4j.java.DMatrix;
import ml.dmlc.xgboost4j.java.XGBoost;
import ml.dmlc.xgboost4j.java.util.BigDenseMatrix;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import jakarta.annotation.PostConstruct;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

@Service
public class XgboostModelService {
    public static final List<String> FEATURE_ORDER = List.of(
        "business_age_years", "monthly_upi_volume", "monthly_bank_volume",
        "monthly_cash_volume", "gst_filing_regularity", "gst_turnover",
        "bounce_frequency", "avg_monthly_balance", "income_stability",
        "seasonality_score", "loan_default_history"
    );

    @Value("${cashflowscore.model-path:}")
    private String externalModelPath;
    private Booster booster;

    @PostConstruct
    public void loadModel() throws Exception {
        if (externalModelPath != null && !externalModelPath.isBlank()) {
            booster = XGBoost.loadModel(externalModelPath);
        } else {
            try (InputStream in = getClass().getResourceAsStream("/model/xgb_model.json")) {
                if (in == null) throw new IllegalStateException("XGBoost model resource not found");
                Path temp = Files.createTempFile("cashflowscore-model-", ".json");
                Files.copy(in, temp, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                temp.toFile().deleteOnExit();
                booster = XGBoost.loadModel(temp.toString());
            }
        }
    }

    public Prediction predict(Map<String, Double> values) throws Exception {
        float[] row = new float[FEATURE_ORDER.size()];
        for (int i = 0; i < FEATURE_ORDER.size(); i++) {
            String key = FEATURE_ORDER.get(i);
            Double value = values.get(key);
            if (value == null || !Double.isFinite(value)) {
                throw new IllegalArgumentException("Missing or invalid model feature: " + key);
            }
            row[i] = value.floatValue();
        }
        // XGBoost4J 2.1.4 expects a BigDenseMatrix for dense input.
        BigDenseMatrix dense = new BigDenseMatrix(1, row.length);
        for (int column = 0; column < row.length; column++) {
            dense.set(0, column, row[column]);
        }
        DMatrix matrix = new DMatrix(dense, Float.NaN);
        dense.dispose();

        float[][] probabilities = booster.predict(matrix);

        if (probabilities.length == 0 || probabilities[0].length == 0) {
            throw new IllegalStateException("Empty XGBoost prediction output");
        }

        double positiveProbability = probabilities[0][0];

        if (!Double.isFinite(positiveProbability)
                || positiveProbability < 0.0
                || positiveProbability > 1.0) {
            throw new IllegalStateException("Invalid binary probability output");
        }

        double negativeProbability = 1.0 - positiveProbability;
        double confidence = Math.max(positiveProbability, negativeProbability);
        return new Prediction((int) Math.round(positiveProbability * 100), positiveProbability, confidence);
    }

    public record Prediction(int score, double positiveProbability, double confidence) { }
}
