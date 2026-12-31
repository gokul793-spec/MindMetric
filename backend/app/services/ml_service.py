import json
import math
from pathlib import Path
from typing import Any

import joblib
import numpy as np

DIFFICULTY_B = {1: -1.0, 2: 0.0, 3: 1.0}
DOMAINS = [
    "logical_reasoning",
    "quantitative_aptitude",
    "pattern_recognition",
    "verbal_comprehension",
]
DOMAIN_LABELS = {
    "logical_reasoning": "Logical & Deductive Reasoning",
    "quantitative_aptitude": "Quantitative Reasoning",
    "pattern_recognition": "Pattern & Sequence Recognition",
    "verbal_comprehension": "Analytical Verbal Reasoning",
}
SESSION_FEATURES = [
    "overall_accuracy",
    "difficulty_weighted_score",
    "final_theta",
    "hard_question_accuracy",
    "best_domain_score",
    "worst_domain_score",
    "logical_reasoning_score",
    "quantitative_aptitude_score",
    "pattern_recognition_score",
    "verbal_comprehension_score",
    "avg_speed_ratio",
    "fatigue_slope",
]
FEATURE_LABELS = {
    "overall_accuracy": "Overall Accuracy",
    "difficulty_weighted_score": "Difficulty-Weighted Score",
    "final_theta": "IRT Ability Estimate (Theta)",
    "hard_question_accuracy": "Hard Question Accuracy",
    "best_domain_score": "Strongest Domain Score",
    "worst_domain_score": "Weakest Domain Score",
    "logical_reasoning_score": "Logical Reasoning",
    "quantitative_aptitude_score": "Quantitative Reasoning",
    "pattern_recognition_score": "Pattern Recognition",
    "verbal_comprehension_score": "Verbal Comprehension",
    "avg_speed_ratio": "Average Response Speed Ratio",
    "fatigue_slope": "Second-Half Endurance Trend",
}
OPTIMAL_SUCCESS_TARGET = 0.70


class MLService:
    def __init__(self) -> None:
        self.artifacts_dir = Path(__file__).resolve().parents[2] / "ml" / "artifacts"
        self.adaptive_model = None
        self.tier_model = None
        self.cluster_scaler = None
        self.kmeans = None
        self.cluster_map: dict[int, str] = {}
        self.metrics: dict[str, Any] = {}
        self.model_version: str = "v1.0.0"
        self.is_loaded: bool = False

    def load_models(self) -> None:
        self.adaptive_model = joblib.load(self.artifacts_dir / "adaptive_model.joblib")
        self.tier_model = joblib.load(self.artifacts_dir / "tier_classifier.joblib")
        cluster_bundle = joblib.load(self.artifacts_dir / "behavior_cluster.joblib")
        self.cluster_scaler = cluster_bundle["scaler"]
        self.kmeans = cluster_bundle["kmeans"]
        self.cluster_map = cluster_bundle["cluster_map"]

        metrics_path = self.artifacts_dir / "metrics.json"
        if metrics_path.exists():
            with open(metrics_path, "r", encoding="utf-8") as f:
                self.metrics = json.load(f)
                self.model_version = self.metrics.get("model_version", "v1.0.0")

        self.is_loaded = True

    def ensure_loaded(self) -> None:
        if not self.is_loaded:
            self.load_models()

    def get_metrics(self) -> dict[str, Any]:
        self.ensure_loaded()
        return self.metrics

    def update_theta(
        self, theta: float, difficulty: int, is_correct: bool, speed_ratio: float
    ) -> float:
        b = DIFFICULTY_B[difficulty]
        expected_p = 1.0 / (1.0 + math.exp(-(theta - b)))
        clamped_speed = float(np.clip(speed_ratio, 0.05, 1.0))
        speed_factor = float(np.clip(1.25 - 0.5 * clamped_speed, 0.75, 1.25))
        updated = theta + 0.55 * speed_factor * (float(int(is_correct)) - expected_p)
        return round(float(np.clip(updated, -3.0, 3.0)), 4)

    def predict_next_difficulty(
        self,
        current_theta: float,
        rolling_accuracy: float,
        domain_accuracy: float,
        avg_speed_ratio: float,
        current_streak: int,
    ) -> tuple[int, dict[int, float]]:
        self.ensure_loaded()

        candidates = np.array(
            [
                [
                    current_theta,
                    rolling_accuracy,
                    domain_accuracy,
                    avg_speed_ratio,
                    float(current_streak),
                    float(diff),
                ]
                for diff in (1, 2, 3)
            ],
            dtype=np.float64,
        )
        probs = self.adaptive_model.predict_proba(candidates)[:, 1]
        difficulty_probs = {
            diff: round(float(prob), 4) for diff, prob in zip((1, 2, 3), probs)
        }
        best_difficulty = min(
            (1, 2, 3),
            key=lambda d: abs(difficulty_probs[d] - OPTIMAL_SUCCESS_TARGET),
        )
        return best_difficulty, difficulty_probs

    def build_recommendations(
        self,
        domain_scores: dict[str, float],
        behavior_cluster: str,
        fatigue_slope: float,
    ) -> list[str]:
        recs: list[str] = []

        weakest_code = min(DOMAINS, key=lambda code: domain_scores.get(code, 0.0))
        strongest_code = max(DOMAINS, key=lambda code: domain_scores.get(code, 0.0))
        weakest_name = DOMAIN_LABELS[weakest_code]
        strongest_name = DOMAIN_LABELS[strongest_code]

        recs.append(
            f"Prioritize targeted practice in {weakest_name} ({round(domain_scores.get(weakest_code, 0.0) * 100)}% weighted score) while maintaining your strength in {strongest_name}."
        )

        persona_advice = {
            "Rapid Strategist": "Your pace and accuracy are both strong—challenge yourself with higher-difficulty timed sets to sustain peak accuracy.",
            "Methodical Analyst": "Your accuracy is strong, though pacing is cautious—practice timed sprints to speed up familiar problem patterns.",
            "Impulsive Guesser": "You respond quickly at the cost of accuracy—pause 5 to 10 seconds to verify constraints before locking in an option.",
            "High-Latency Learner": "Focus on strengthening core concepts on Easy and Medium drills first so recall becomes faster before attempting Hard items.",
        }
        recs.append(persona_advice[behavior_cluster])

        if fatigue_slope <= -0.15:
            recs.append(
                "Accuracy dropped noticeably in the second half of the session—practice full 12-question blocks in one sitting to build cognitive endurance."
            )
        elif fatigue_slope >= 0.15:
            recs.append(
                "You warmed up strongly during the second half—do two quick warm-up problems before future timed tests to start at full focus."
            )

        return recs

    def predict_session_outcome(
        self,
        responses: list[dict[str, Any]],
        domain_scores_by_code: dict[str, float],
        final_theta: float,
    ) -> dict[str, Any]:
        self.ensure_loaded()

        corrects = [1 if r["is_correct"] else 0 for r in responses]
        diffs = [int(r["difficulty"]) for r in responses]
        speeds = [float(np.clip(r["speed_ratio"], 0.05, 1.0)) for r in responses]

        total = len(corrects)
        overall_acc = (sum(corrects) / total) if total else 0.0
        diff_den = sum(diffs) if diffs else 1
        diff_weighted = sum(c * d for c, d in zip(corrects, diffs)) / diff_den

        hard_items = [c for c, d in zip(corrects, diffs) if d == 3]
        hard_acc = (
            (sum(hard_items) / len(hard_items))
            if hard_items
            else overall_acc * 0.6
        )

        ordered_domain_scores = [
            float(domain_scores_by_code.get(code, overall_acc)) for code in DOMAINS
        ]
        avg_speed = float(np.mean(speeds)) if speeds else 0.5
        speed_std = float(np.std(speeds)) if speeds else 0.0
        avg_diff = float(np.mean(diffs)) if diffs else 2.0

        mid = max(1, total // 2)
        first_half = float(np.mean(corrects[:mid])) if corrects[:mid] else overall_acc
        second_half = (
            float(np.mean(corrects[mid:])) if corrects[mid:] else overall_acc
        )
        fatigue_slope = second_half - first_half

        session_values = [
            overall_acc,
            diff_weighted,
            final_theta,
            hard_acc,
            max(ordered_domain_scores),
            min(ordered_domain_scores),
            ordered_domain_scores[0],
            ordered_domain_scores[1],
            ordered_domain_scores[2],
            ordered_domain_scores[3],
            avg_speed,
            fatigue_slope,
        ]
        X_session = np.array([session_values], dtype=np.float64)

        tier_probs_raw = self.tier_model.predict_proba(X_session)[0]
        tier_classes = [str(c) for c in self.tier_model.classes_]
        tier_probabilities = {
            label: round(float(prob), 4)
            for label, prob in zip(tier_classes, tier_probs_raw)
        }
        best_idx = int(np.argmax(tier_probs_raw))
        predicted_tier = tier_classes[best_idx]
        confidence_score = round(float(tier_probs_raw[best_idx]), 4)

        X_cluster = np.array(
            [[overall_acc, avg_speed, avg_diff, speed_std]], dtype=np.float64
        )
        X_cluster_scaled = self.cluster_scaler.transform(X_cluster)
        cluster_id = int(self.kmeans.predict(X_cluster_scaled)[0])
        behavior_cluster = self.cluster_map[cluster_id]

        cognitive_index = round(
            float(
                np.clip(
                    (
                        0.55 * ((final_theta + 3.0) / 6.0)
                        + 0.35 * diff_weighted
                        + 0.10 * (1.0 - avg_speed)
                    )
                    * 100.0,
                    0.0,
                    100.0,
                )
            ),
            2,
        )

        feature_snapshot = {
            name: round(float(val), 4)
            for name, val in zip(SESSION_FEATURES, session_values)
        }
        feature_importances = sorted(
            [
                {
                    "feature": name,
                    "label": FEATURE_LABELS[name],
                    "importance": round(float(imp), 4),
                    "value": round(float(val), 4),
                }
                for name, imp, val in zip(
                    SESSION_FEATURES,
                    self.tier_model.feature_importances_,
                    session_values,
                )
            ],
            key=lambda item: item["importance"],
            reverse=True,
        )[:6]

        recommendations = self.build_recommendations(
            domain_scores_by_code, behavior_cluster, fatigue_slope
        )

        return {
            "predicted_tier": predicted_tier,
            "confidence_score": confidence_score,
            "behavior_cluster": behavior_cluster,
            "estimated_ability_theta": round(float(final_theta), 4),
            "cognitive_index": cognitive_index,
            "tier_probabilities": tier_probabilities,
            "feature_snapshot": feature_snapshot,
            "feature_importances": feature_importances,
            "recommendations": recommendations,
            "model_version": self.model_version,
        }


ml_service = MLService()