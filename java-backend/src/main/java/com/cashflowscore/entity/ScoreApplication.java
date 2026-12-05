package com.cashflowscore.entity;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(name = "score_applications")
public class ScoreApplication {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;
    private Integer creditScore;
    private Double positiveProbability;
    private String eligibilityStatus;
    private Double requestedLoanAmount;
    private Integer requestedTenureMonths;
    private Instant createdAt = Instant.now();
    protected ScoreApplication() {}
    public ScoreApplication(Integer score, Double probability, String status, Double amount, Integer tenure) {
        this.creditScore=score; this.positiveProbability=probability; this.eligibilityStatus=status;
        this.requestedLoanAmount=amount; this.requestedTenureMonths=tenure;
    }
    public Long getId(){return id;}
    public Integer getCreditScore(){return creditScore;}
    public Double getPositiveProbability(){return positiveProbability;}
    public String getEligibilityStatus(){return eligibilityStatus;}
    public Instant getCreatedAt(){return createdAt;}
}
