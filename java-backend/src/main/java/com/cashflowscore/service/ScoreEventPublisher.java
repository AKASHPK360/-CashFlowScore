package com.cashflowscore.service;

import com.cashflowscore.events.ScoreGeneratedEvent;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;
import java.time.Instant;

@Service
public class ScoreEventPublisher {
    private final KafkaTemplate<String, ScoreGeneratedEvent> kafka;
    public ScoreEventPublisher(KafkaTemplate<String, ScoreGeneratedEvent> kafka) { this.kafka = kafka; }
    public void publish(ScoreGeneratedEvent event) {
        kafka.send("credit.score.generated", String.valueOf(event.applicationId()), event);
    }
}
