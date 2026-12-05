package com.cashflowscore.events;
import java.time.Instant;
public record ScoreGeneratedEvent(Long applicationId, Integer creditScore, String eligibilityStatus, Instant occurredAt) { }
