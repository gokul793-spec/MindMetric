import json
import math
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    davies_bouldin_score,
    f1_score,
    log_loss,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MODEL_VERSION = "v1.0.0"
DIFFICULTY_B = {1: -1.0, 2: 0.0, 3: 1.0}
DOMAINS = [
    "logical_reasoning",
    "quantitative_aptitude",
    "pattern_recognition",
    "verbal_comprehension",
]
TIER_LABELS = ["Needs Support", "Developing", "Proficient", "Mastery"]

ADAPTIVE_FEATURES = [
    "current_theta",
    "rolling_accuracy",
    "domain_accuracy",
    "avg_speed_ratio",
    "current_streak",
    "candidate_difficulty",
]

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

CLUSTER_FEATURES = [
    "overall_accuracy",
    "avg_speed_ratio",
    "avg_difficulty_attempted",
    "response_time_std",
]


def update_theta(
    theta: float, difficulty: int, is_correct: int, speed_ratio: float
) -> float:
    b = DIFFICULTY_B[difficulty]
    expected_p = 1.0 / (1.0 + math.exp(-(theta - b)))
    speed_factor = float(np.clip(1.25 - 0.5 * speed_ratio, 0.75, 1.25))
    updated = theta + 0.55 * speed_factor * (float(is_correct) - expected_p)
    return float(np.clip(updated, -3.0, 3.0))


def generate_psychometric_dataset(n_sessions: int = 2500, seed: int = 42):
    rng = np.random.default_rng(seed)

    X_adaptive = []
    y_adaptive = []
    X_session = []
    y_tier = []
    X_cluster = []

    archetypes = [
        (1.4, 0.55, 0.32, 0.08),
        (1.1, 0.55, 0.72, 0.09),
        (-1.2, 0.60, 0.24, 0.08),
        (-0.9, 0.60, 0.78, 0.09),
    ]

    for i in range(n_sessions):
        theta_mean, theta_std, speed_mean, speed_std = archetypes[i % 4]
        true_theta = float(np.clip(rng.normal(theta_mean, theta_std), -2.8, 2.8))
        base_speed = float(np.clip(rng.normal(speed_mean, speed_std), 0.12, 0.92))
        domain_offsets = rng.normal(0.0, 0.45, size=4)
        fatigue_rate = float(rng.normal(0.0, 0.05))

        domain_schedule = [0, 1, 2, 3] * 3
        rng.shuffle(domain_schedule)

        est_theta = 0.0
        streak = 0
        corrects = []
        diffs = []
        speed_ratios = []
        dom_correct = [0, 0, 0, 0]
        dom_total = [0, 0, 0, 0]
        dom_weighted_num = [0.0, 0.0, 0.0, 0.0]
        dom_weighted_den = [0.0, 0.0, 0.0, 0.0]

        for order, dom_idx in enumerate(domain_schedule):
            if order == 0:
                difficulty = 2
            elif rng.random() < 0.25:
                difficulty = int(rng.choice([1, 2, 3]))
            else:
                if est_theta >= 0.55:
                    difficulty = 3
                elif est_theta <= -0.55:
                    difficulty = 1
                else:
                    difficulty = 2

            rolling_acc = (sum(corrects) / order) if order > 0 else 0.5
            dom_acc = (
                (dom_correct[dom_idx] / dom_total[dom_idx])
                if dom_total[dom_idx] > 0
                else rolling_acc
            )
            avg_speed_so_far = float(np.mean(speed_ratios)) if speed_ratios else 0.5

            X_adaptive.append(
                [
                    est_theta,
                    rolling_acc,
                    dom_acc,
                    avg_speed_so_far,
                    float(streak),
                    float(difficulty),
                ]
            )

            eff_theta = (
                true_theta
                + float(domain_offsets[dom_idx])
                - fatigue_rate * (order / 11.0)
            )
            b = DIFFICULTY_B[difficulty]
            p_true = 0.20 + 0.80 / (1.0 + math.exp(-1.25 * (eff_theta - b)))
            is_correct = int(rng.random() < p_true)

            diff_bump = (difficulty - 2) * 0.07
            speed_ratio = float(
                np.clip(rng.normal(base_speed + diff_bump, 0.09), 0.08, 1.0)
            )

            y_adaptive.append(is_correct)
            corrects.append(is_correct)
            diffs.append(difficulty)
            speed_ratios.append(speed_ratio)

            dom_correct[dom_idx] += is_correct
            dom_total[dom_idx] += 1
            dom_weighted_num[dom_idx] += is_correct * difficulty
            dom_weighted_den[dom_idx] += difficulty

            est_theta = update_theta(est_theta, difficulty, is_correct, speed_ratio)
            if is_correct:
                streak = streak + 1 if streak >= 0 else 1
            else:
                streak = streak - 1 if streak <= 0 else -1

        overall_acc = sum(corrects) / 12.0
        diff_weighted = sum(c * d for c, d in zip(corrects, diffs)) / sum(diffs)
        hard_items = [c for c, d in zip(corrects, diffs) if d == 3]
        hard_acc = (
            (sum(hard_items) / len(hard_items))
            if hard_items
            else overall_acc * 0.6
        )
        domain_scores = [
            dom_weighted_num[d] / dom_weighted_den[d] for d in range(4)
        ]
        avg_speed = float(np.mean(speed_ratios))
        speed_std_val = float(np.std(speed_ratios))
        fatigue_slope = float(np.mean(corrects[6:]) - np.mean(corrects[:6]))

        X_session.append(
            [
                overall_acc,
                diff_weighted,
                est_theta,
                hard_acc,
                max(domain_scores),
                min(domain_scores),
                domain_scores[0],
                domain_scores[1],
                domain_scores[2],
                domain_scores[3],
                avg_speed,
                fatigue_slope,
            ]
        )

        X_cluster.append(
            [overall_acc, avg_speed, float(np.mean(diffs)), speed_std_val]
        )

        latent_score = (
            0.55 * ((true_theta + 3.0) / 6.0)
            + 0.35 * diff_weighted
            + 0.10 * (1.0 - avg_speed)
            + float(rng.normal(0.0, 0.03))
        )
        if latent_score >= 0.72:
            tier = "Mastery"
        elif latent_score >= 0.55:
            tier = "Proficient"
        elif latent_score >= 0.38:
            tier = "Developing"
        else:
            tier = "Needs Support"
        y_tier.append(tier)

    return (
        np.array(X_adaptive, dtype=np.float64),
        np.array(y_adaptive, dtype=np.int64),
        np.array(X_session, dtype=np.float64),
        np.array(y_tier),
        np.array(X_cluster, dtype=np.float64),
    )


def map_cluster_personas(kmeans: KMeans, scaler: StandardScaler) -> dict[int, str]:
    centers = scaler.inverse_transform(kmeans.cluster_centers_)
    ranked_by_accuracy = sorted(
        range(len(centers)), key=lambda idx: centers[idx][0], reverse=True
    )

    high_acc_pair = sorted(ranked_by_accuracy[:2], key=lambda idx: centers[idx][1])
    low_acc_pair = sorted(ranked_by_accuracy[2:], key=lambda idx: centers[idx][1])

    return {
        int(high_acc_pair[0]): "Rapid Strategist",
        int(high_acc_pair[1]): "Methodical Analyst",
        int(low_acc_pair[0]): "Impulsive Guesser",
        int(low_acc_pair[1]): "High-Latency Learner",
    }


def train_all_models() -> None:
    artifacts_dir = Path(__file__).resolve().parent / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    X_adapt, y_adapt, X_sess, y_tier, X_clust = generate_psychometric_dataset()

    Xa_train, Xa_test, ya_train, ya_test = train_test_split(
        X_adapt, y_adapt, test_size=0.2, random_state=42, stratify=y_adapt
    )
    adaptive_model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=1.0, max_iter=1000, random_state=42)),
        ]
    )
    adaptive_model.fit(Xa_train, ya_train)
    ya_proba = adaptive_model.predict_proba(Xa_test)[:, 1]
    ya_pred = (ya_proba >= 0.5).astype(int)

    Xs_train, Xs_test, yt_train, yt_test = train_test_split(
        X_sess, y_tier, test_size=0.2, random_state=42, stratify=y_tier
    )
    tier_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=8,
        min_samples_leaf=4,
        random_state=42,
        n_jobs=1,
    )
    tier_model.fit(Xs_train, yt_train)
    yt_pred = tier_model.predict(Xs_test)
    cv_scores = cross_val_score(tier_model, X_sess, y_tier, cv=5, scoring="accuracy")

    cluster_scaler = StandardScaler()
    X_clust_scaled = cluster_scaler.fit_transform(X_clust)
    kmeans = KMeans(n_clusters=4, n_init=10, random_state=42)
    cluster_ids = kmeans.fit_predict(X_clust_scaled)
    cluster_map = map_cluster_personas(kmeans, cluster_scaler)

    joblib.dump(adaptive_model, artifacts_dir / "adaptive_model.joblib")
    joblib.dump(tier_model, artifacts_dir / "tier_classifier.joblib")
    joblib.dump(
        {
            "scaler": cluster_scaler,
            "kmeans": kmeans,
            "cluster_map": cluster_map,
        },
        artifacts_dir / "behavior_cluster.joblib",
    )

    feature_importances = sorted(
        [
            {"feature": name, "importance": round(float(imp), 4)}
            for name, imp in zip(SESSION_FEATURES, tier_model.feature_importances_)
        ],
        key=lambda item: item["importance"],
        reverse=True,
    )

    tier_counts = {
        label: int(np.sum(y_tier == label)) for label in TIER_LABELS
    }
    cluster_counts = {
        persona: int(np.sum(cluster_ids == cid))
        for cid, persona in cluster_map.items()
    }

    metrics = {
        "model_version": MODEL_VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "sessions": int(len(X_sess)),
            "item_responses": int(len(X_adapt)),
            "tier_distribution": tier_counts,
            "cluster_distribution": cluster_counts,
        },
        "adaptive_predictor": {
            "algorithm": "LogisticRegression + 1PL IRT",
            "features": ADAPTIVE_FEATURES,
            "accuracy": round(float(accuracy_score(ya_test, ya_pred)), 4),
            "roc_auc": round(float(roc_auc_score(ya_test, ya_proba)), 4),
            "log_loss": round(float(log_loss(ya_test, ya_proba)), 4),
            "brier_score": round(float(brier_score_loss(ya_test, ya_proba)), 4),
        },
        "tier_classifier": {
            "algorithm": "RandomForestClassifier (100 trees, max_depth=8)",
            "classes": TIER_LABELS,
            "features": SESSION_FEATURES,
            "accuracy": round(float(accuracy_score(yt_test, yt_pred)), 4),
            "macro_f1": round(
                float(f1_score(yt_test, yt_pred, average="macro")), 4
            ),
            "cv_5fold_mean": round(float(np.mean(cv_scores)), 4),
            "cv_5fold_std": round(float(np.std(cv_scores)), 4),
            "confusion_matrix": confusion_matrix(
                yt_test, yt_pred, labels=TIER_LABELS
            ).tolist(),
            "feature_importances": feature_importances,
        },
        "behavior_clustering": {
            "algorithm": "StandardScaler + KMeans (k=4)",
            "features": CLUSTER_FEATURES,
            "silhouette_score": round(
                float(silhouette_score(X_clust_scaled, cluster_ids)), 4
            ),
            "davies_bouldin_index": round(
                float(davies_bouldin_score(X_clust_scaled, cluster_ids)), 4
            ),
            "personas": cluster_map,
        },
    }

    with open(artifacts_dir / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Training complete ({MODEL_VERSION}) -> {artifacts_dir}")
    print(
        f"Adaptive Model  | ROC-AUC: {metrics['adaptive_predictor']['roc_auc']} | "
        f"Brier: {metrics['adaptive_predictor']['brier_score']}"
    )
    print(
        f"Tier Classifier | Accuracy: {metrics['tier_classifier']['accuracy']} | "
        f"Macro-F1: {metrics['tier_classifier']['macro_f1']} | "
        f"5-Fold CV: {metrics['tier_classifier']['cv_5fold_mean']}"
    )
    print(
        f"KMeans Cluster  | Silhouette: {metrics['behavior_clustering']['silhouette_score']} | "
        f"Davies-Bouldin: {metrics['behavior_clustering']['davies_bouldin_index']}"
    )


if __name__ == "__main__":
    train_all_models()