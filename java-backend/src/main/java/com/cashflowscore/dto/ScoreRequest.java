package com.cashflowscore.dto;

import java.util.Map;

/** Values are numeric model features plus the four affordability inputs. */
public record ScoreRequest(Map<String, Double> features) { }
