package com.cashflowscore.service;

import com.cashflowscore.dto.AiExplanationRequest;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.LinkedHashMap;
import java.util.Map;

@Service
public class AiExplanationService {
    private final ObjectProvider<ChatClient.Builder> chatClientBuilderProvider;
    private final String apiKey;
    private final boolean enabled;

    public AiExplanationService(
            ObjectProvider<ChatClient.Builder> chatClientBuilderProvider,
            @Value("${spring.ai.openai.api-key:not-configured}") String apiKey,
            @Value("${cashflowscore.ai.enabled:true}") boolean enabled) {
        this.chatClientBuilderProvider = chatClientBuilderProvider;
        this.apiKey = apiKey;
        this.enabled = enabled;
    }

    public Map<String, Object> explain(AiExplanationRequest request) {
        String explanation;
        String mode;
        ChatClient.Builder builder = chatClientBuilderProvider.getIfAvailable();

        if (enabled && builder != null && apiKey != null
                && !apiKey.isBlank() && !"not-configured".equals(apiKey)) {
            String facts = """
                    Credit score: %s
                    Positive-class probability: %s
                    Eligibility status: %s
                    Existing decision reason: %s
                    Financial inputs: %s
                    Model feature values: %s
                    """.formatted(
                    request.creditScore(),
                    request.positiveClassProbability(),
                    request.eligibilityStatus(),
                    request.decisionReason(),
                    request.financialInputs() == null ? Map.of() : request.financialInputs(),
                    request.modelFeatureValues() == null ? Map.of() : request.modelFeatureValues());

            explanation = builder.build()
                    .prompt()
                    .system("""
                            You explain the output of a synthetic-data credit-scoring prototype to a
                            non-technical business user. Use only the facts supplied by the user.
                            Do not recalculate, change, approve, reject, or recommend a credit decision.
                            Do not infer missing facts, invent feature importance, or claim this is a
                            validated credit rating. Clearly distinguish the model score from the
                            eligibility status. Use concise plain language and mention that a human
                            reviewer must validate any real lending decision.
                            """)
                    .user(facts)
                    .call()
                    .content();
            mode = "spring-ai";
        } else {
            explanation = fallbackExplanation(request);
            mode = "deterministic-fallback";
        }

        Map<String, Object> response = new LinkedHashMap<>();
        response.put("explanation", explanation);
        response.put("generation_mode", mode);
        response.put("credit_score_unchanged", true);
        response.put("prototype_notice",
                "Synthetic-data prototype only. This explanation is not a credit decision or loan offer.");
        return response;
    }

    private String fallbackExplanation(AiExplanationRequest request) {
        String status = request.eligibilityStatus() == null ? "not provided" : request.eligibilityStatus();
        String reason = request.decisionReason() == null ? "No decision reason was supplied." : request.decisionReason();
        return "The scoring service returned eligibility status " + status + ". " + reason
                + " This is an explanation of the supplied prototype output only; it does not validate "
                + "the model or replace review by a qualified human.";
    }
}
