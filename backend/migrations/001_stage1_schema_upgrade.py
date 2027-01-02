import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text
from app.database import engine

TOPIC_PREREQUISITES = {
    ("logical_reasoning", "Analytical Reasoning"): "Logical Deduction",
    ("logical_reasoning", "Critical Reasoning"): "Logical Deduction",
    ("logical_reasoning", "Coding and Direction Reasoning"): "Logical Deduction",
    ("quantitative_aptitude", "Arithmetic"): "Number Systems",
    ("quantitative_aptitude", "Algebra and Equations"): "Arithmetic",
    ("quantitative_aptitude", "Data Interpretation"): "Arithmetic",
    ("pattern_recognition", "Matrix and Sequence Completion"): "Number and Symbol Patterns",
    ("pattern_recognition", "Abstract Reasoning"): "Visual and Spatial Patterns",
    ("verbal_comprehension", "Reading Comprehension"): "Vocabulary",
    ("verbal_comprehension", "Verbal Logic"): "Reading Comprehension",
}

QUESTION_TOPIC_MAP = {
    # Logical Reasoning
    "8e6e062e-b191-4a61-8454-2660e3a67411": ("logical_reasoning", "Logical Deduction"),
    "65a242b1-ce07-48a0-9f6f-63db0272bb0c": ("logical_reasoning", "Logical Deduction"),
    "753c4246-72e3-4568-a25b-b19a29e26ee6": ("logical_reasoning", "Analytical Reasoning"),
    "b4959064-bf81-4527-86a8-3252030e4268": ("logical_reasoning", "Logical Deduction"),
    "eb8351a4-e42d-4257-accf-1ea4f09ba191": ("logical_reasoning", "Analytical Reasoning"),
    "6704b816-ec89-4910-99fa-dd8998096012": ("logical_reasoning", "Critical Reasoning"),
    "a6f273a7-5f34-4d1d-993f-19873e30789a": ("logical_reasoning", "Analytical Reasoning"),
    "f4e815ee-2fec-4d09-a5a6-70002857830d": ("logical_reasoning", "Analytical Reasoning"),
    "06ba6676-e387-407d-9be8-3f8d2ee60e56": ("logical_reasoning", "Critical Reasoning"),
    # Pattern Recognition
    "f4aad0c3-8667-4873-8f1b-e5e9eeb88fac": ("pattern_recognition", "Number and Symbol Patterns"),
    "396c5f5d-bc4e-4bba-bb3d-ca1fa12ae29a": ("pattern_recognition", "Number and Symbol Patterns"),
    "f6e0c892-07f1-4641-bb45-480ec00d7c29": ("pattern_recognition", "Number and Symbol Patterns"),
    "eb41b4b0-ddf0-4f41-9fea-eb067fa6c0e0": ("pattern_recognition", "Number and Symbol Patterns"),
    "4971d104-7432-4793-8a53-e55fd7d01df3": ("pattern_recognition", "Abstract Reasoning"),
    "843badf8-34d3-46f5-a0d1-67433bec9b12": ("pattern_recognition", "Matrix and Sequence Completion"),
    "faff0bd0-400f-4b1e-8235-9669e16f061b": ("pattern_recognition", "Matrix and Sequence Completion"),
    "eeb45367-b3d4-4432-b84f-2fc838ac0ce8": ("pattern_recognition", "Matrix and Sequence Completion"),
    "db862cb2-57f2-4019-9460-fa5c60533d28": ("pattern_recognition", "Abstract Reasoning"),
    # Quantitative Aptitude
    "848bdf30-46d4-4623-aab6-ba765e823189": ("quantitative_aptitude", "Arithmetic"),
    "b2d8d6da-400c-4556-a92b-3e33aa8b6f3b": ("quantitative_aptitude", "Arithmetic"),
    "ffdc103c-f006-4dd7-bd25-451f09c8f0ac": ("quantitative_aptitude", "Arithmetic"),
    "39cfd7e2-3a9b-4ad4-a71c-2901cddb8093": ("quantitative_aptitude", "Algebra and Equations"),
    "0819dbef-92b3-4984-b3c0-f40af4991cc3": ("quantitative_aptitude", "Data Interpretation"),
    "7c4bda49-037a-4feb-bb4d-7ad11be984ed": ("quantitative_aptitude", "Algebra and Equations"),
    "9b7fda90-6762-408b-bcf0-4ab298225def": ("quantitative_aptitude", "Arithmetic"),
    "6221434f-03ca-48dc-b174-79ca9132e617": ("quantitative_aptitude", "Number Systems"),
    "1e4cf366-881a-483b-b839-1108086fd230": ("quantitative_aptitude", "Arithmetic"),
    # Verbal Comprehension
    "f0b5ce8a-2c4b-42ca-95f1-5a099f925dd7": ("verbal_comprehension", "Verbal Logic"),
    "19d10290-5a87-4cec-bd22-5fc80f63cc45": ("verbal_comprehension", "Vocabulary"),
    "1ffe3e04-a930-4408-9914-3cf622bb3e60": ("verbal_comprehension", "Reading Comprehension"),
    "7d8c3421-b620-45bb-a932-99aeae6a62d8": ("verbal_comprehension", "Verbal Logic"),
    "6d2b3c93-b4b2-4c08-a678-e25bac67e939": ("verbal_comprehension", "Reading Comprehension"),
    "9c0dfdb5-dd1d-4e4e-a364-5ae43a3197b2": ("verbal_comprehension", "Vocabulary"),
    "052c1a34-4978-499b-95a4-0b0fa3ab8687": ("verbal_comprehension", "Verbal Logic"),
    "aeb2d9dd-16a7-4308-93d1-8bee011f5021": ("verbal_comprehension", "Verbal Logic"),
    "db934fa1-cf2d-42bb-a6a7-0397e3e2c81a": ("verbal_comprehension", "Reading Comprehension"),
}


def run():
    with engine.begin() as conn:
        conn.execute(text("""
            ALTER TABLE topics
            ADD COLUMN IF NOT EXISTS prerequisite_topic_id UUID REFERENCES topics(id) ON DELETE SET NULL;
        """))
        conn.execute(text("""
            ALTER TABLE questions
            ADD COLUMN IF NOT EXISTS topic_id UUID REFERENCES topics(id) ON DELETE SET NULL;
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS ix_questions_topic_id ON questions(topic_id);
        """))
        conn.execute(text("""
            ALTER TABLE assessment_sessions
            ADD COLUMN IF NOT EXISTS mode VARCHAR(30) NOT NULL DEFAULT 'adaptive';
        """))
        conn.execute(text("""
            ALTER TABLE assessment_sessions
            ADD COLUMN IF NOT EXISTS target_topic_id UUID REFERENCES topics(id) ON DELETE SET NULL;
        """))

        topic_rows = conn.execute(text("""
            SELECT d.code, t.name, t.id
            FROM topics t
            JOIN cognitive_domains d ON t.domain_id = d.id
        """)).fetchall()
        topic_lookup = {(r[0], r[1]): r[2] for r in topic_rows}

        prereqs_set = 0
        for (domain_code, topic_name), prereq_name in TOPIC_PREREQUISITES.items():
            tid = topic_lookup.get((domain_code, topic_name))
            pid = topic_lookup.get((domain_code, prereq_name))
            if tid and pid:
                conn.execute(
                    text("UPDATE topics SET prerequisite_topic_id = :pid WHERE id = :tid"),
                    {"pid": pid, "tid": tid},
                )
                prereqs_set += 1

        questions_updated = 0
        for qid, (domain_code, topic_name) in QUESTION_TOPIC_MAP.items():
            tid = topic_lookup.get((domain_code, topic_name))
            if tid:
                res = conn.execute(
                    text("UPDATE questions SET topic_id = :tid WHERE id = CAST(:qid AS uuid)"),
                    {"tid": tid, "qid": qid},
                )
                questions_updated += res.rowcount

        unmapped = conn.execute(
            text("SELECT COUNT(*) FROM questions WHERE topic_id IS NULL")
        ).scalar()

    print(f"Schema upgraded. Prerequisites linked: {prereqs_set}, Questions mapped: {questions_updated}, Unmapped questions: {unmapped}")


if __name__ == "__main__":
    run()