package com.cashflowscore.controller;

import com.cashflowscore.dto.AiExplanationRequest;
import com.cashflowscore.service.AiExplanationService;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.Map;

@RestController
@RequestMapping("/api/ai")
public class AiExplanationController {
    private final AiExplanationService explanations;

    public AiExplanationController(AiExplanationService explanations) {
        this.explanations = explanations;
    }

    @PostMapping("/explain")
    public Map<String, Object> explain(@RequestBody AiExplanationRequest request) {
        if (request == null || request.creditScore() == null || request.eligibilityStatus() == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "Request must contain creditScore and eligibilityStatus");
        }
        return explanations.explain(request);
    }
}
