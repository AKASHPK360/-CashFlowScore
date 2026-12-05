package com.cashflowscore.controller;

import com.cashflowscore.dto.ScoreRequest;
import com.cashflowscore.entity.ScoreApplication;
import com.cashflowscore.events.ScoreGeneratedEvent;
import com.cashflowscore.repository.ScoreApplicationRepository;
import com.cashflowscore.service.DecisionService;
import com.cashflowscore.service.ScoreEventPublisher;
import com.cashflowscore.service.XgboostModelService;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class ScoringController {
    private final XgboostModelService model;
    private final DecisionService decisions;
    private final ScoreApplicationRepository applications;
    private final ScoreEventPublisher events;

    public ScoringController(XgboostModelService model, DecisionService decisions,
            ScoreApplicationRepository applications, ScoreEventPublisher events) {
        this.model=model; this.decisions=decisions; this.applications=applications; this.events=events;
    }

    @GetMapping("/health")
    public Map<String, String> health() { return Map.of("status", "healthy", "model", "loaded"); }

    @PostMapping("/score")
    public Map<String, Object> score(@RequestBody ScoreRequest request) {
        if (request == null || request.features() == null)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Request must contain a 'features' object");
        try {
            XgboostModelService.Prediction p = model.predict(request.features());
            Map<String, Object> result = new LinkedHashMap<>();
            result.put("credit_score", p.score());
            result.put("positive_class_probability", round2(p.positiveProbability() * 100));
            result.put("confidence", round2(p.confidence() * 100));
            Map<String,Object> decision = decisions.decide(request.features(), p.score());
            result.putAll(decision);
            result.put("prototype_notice", "Synthetic-data prototype only; not a validated credit rating, loan approval or offer.");

            Double amount = request.features().get("requested_loan_amount");
            Integer tenure = request.features().get("requested_tenure_months") == null ? null : request.features().get("requested_tenure_months").intValue();
            String status = String.valueOf(decision.get("eligibility_status"));
            ScoreApplication saved = applications.save(new ScoreApplication(p.score(), p.positiveProbability(), status, amount, tenure));
            result.put("application_id", saved.getId());
            events.publish(new ScoreGeneratedEvent(saved.getId(), p.score(), status, Instant.now()));
            return result;
        } catch (IllegalArgumentException e) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, e.getMessage(), e);
        } catch (Exception e) {
            throw new ResponseStatusException(HttpStatus.INTERNAL_SERVER_ERROR, "Scoring failed: " + e.getMessage(), e);
        }
    }
    private static double round2(double v) { return Math.round(v * 100.0) / 100.0; }
}
