package com.cashflowscore.dto;

import java.util.Map;

/**
 * Facts already produced by the scoring workflow. Spring AI explains these facts;
 * it must never calculate or alter the credit score or eligibility decision.
 */
public record AiExplanationRequest(
        Integer creditScore,
        Double positiveClassProbability,
        String eligibilityStatus,
        String decisionReason,
        Map<String, Object> financialInputs,
        Map<String, Object> modelFeatureValues) {
}
