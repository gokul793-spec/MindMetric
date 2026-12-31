from app.database import SessionLocal
from app.models import CognitiveDomain, Question

DOMAINS = [
    {
        "code": "logical_reasoning",
        "name": "Logical & Deductive Reasoning",
        "description": "Evaluates syllogisms, conditional statements, deductive constraints, and structured inference.",
    },
    {
        "code": "quantitative_aptitude",
        "name": "Quantitative Reasoning",
        "description": "Measures numerical reasoning, ratios, rates, probability, and multi-step arithmetic.",
    },
    {
        "code": "pattern_recognition",
        "name": "Pattern & Sequence Recognition",
        "description": "Tests recognition of numeric, symbolic, and matrix rules across progressive sequences.",
    },
    {
        "code": "verbal_comprehension",
        "name": "Analytical Verbal Reasoning",
        "description": "Assesses verbal analogies, contextual precision, argument flaws, and passage inference.",
    },
]

QUESTIONS = [
    # Logical & Deductive Reasoning
    {
        "domain_code": "logical_reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "All engineers in the lab use Python. Maya works in the lab as an engineer. Which statement must be true?",
        "options": [
            "Maya uses Python",
            "Only Maya uses Python",
            "Maya uses only Python",
            "Some engineers do not use Python",
        ],
        "correct_option_index": 0,
        "explanation": "Since Maya belongs to the group of engineers in the lab, the universal rule applies to her.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "If it rains, the outdoor match is postponed. The outdoor match was not postponed. What can be concluded?",
        "options": [
            "It rained heavily",
            "It did not rain",
            "The match was canceled",
            "It might rain tomorrow",
        ],
        "correct_option_index": 1,
        "explanation": "By modus tollens, if P implies Q and Q is false, then P must also be false.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A is taller than B, and B is taller than C. Who is the shortest?",
        "options": ["A", "B", "C", "Cannot be determined"],
        "correct_option_index": 2,
        "explanation": "By transitivity, A > B > C, making C the shortest.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "No reptiles are warm-blooded. All snakes are reptiles. Which conclusion follows logically?",
        "options": [
            "Some snakes are warm-blooded",
            "No snakes are warm-blooded",
            "All cold-blooded animals are snakes",
            "Some reptiles are not snakes",
        ],
        "correct_option_index": 1,
        "explanation": "Because snakes are a subset of reptiles and reptiles have zero overlap with warm-blooded animals, no snakes are warm-blooded.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "In a row of five students (P, Q, R, S, T), P sits at the far left end and S sits at the far right end. Q sits immediately left of R, and T sits between R and S. Who sits in the exact middle?",
        "options": ["P", "Q", "R", "T"],
        "correct_option_index": 2,
        "explanation": "The only valid order from left to right is P, Q, R, T, S, placing R in the 3rd (middle) seat.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Claim: 'Every student who submitted the assignment early received bonus marks.' Which observation would prove this claim false?",
        "options": [
            "A student submitted late and received bonus marks",
            "A student submitted early and did not receive bonus marks",
            "A student submitted late and received no bonus marks",
            "All students submitted on time",
        ],
        "correct_option_index": 1,
        "explanation": "A universal conditional claim is disproven only by a counterexample where the condition is true and the outcome is false.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Four boxes are labeled Red, Blue, Green, and Yellow. Exactly one contains a prize. Clues: (1) It is not in Red. (2) If it is in Blue, then it is also in Green. (3) It is not in Yellow. Which box contains the prize?",
        "options": ["Red", "Blue", "Green", "Yellow"],
        "correct_option_index": 2,
        "explanation": "Red and Yellow are eliminated. If the prize were in Blue, Clue 2 would require two prizes, violating 'exactly one'. Therefore, it is in Green.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Five servers (A, B, C, D, E) restart in sequence. A restarts before B and C. D restarts after B, and E restarts immediately before D. C restarts last. Which server restarts third?",
        "options": ["B", "D", "E", "A"],
        "correct_option_index": 2,
        "explanation": "C is 5th. Since A < B < D and E immediately precedes D, the only valid order is A, B, E, D, C, so E restarts third.",
    },
    {
        "domain_code": "logical_reasoning",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Three colleagues (A, B, and C) each either always tell the truth or always lie. A says: 'B is lying.' B says: 'C is lying.' C says: 'A and B are both lying.' Who is telling the truth?",
        "options": ["Only A", "Only B", "Only C", "Both A and C"],
        "correct_option_index": 1,
        "explanation": "If C were truthful, both A and B would be lying, making A's claim true (contradiction). Thus C lies, making B truthful and A a liar.",
    },
    # Quantitative Reasoning
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A laptop priced at $800 is discounted by 15%. What is the sale price?",
        "options": ["$640", "$680", "$700", "$720"],
        "correct_option_index": 1,
        "explanation": "15% of $800 is $120, and $800 - $120 = $680.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A train travels 180 km in 3 hours at a constant speed. How far will it travel in 5 hours?",
        "options": ["240 km", "270 km", "300 km", "320 km"],
        "correct_option_index": 2,
        "explanation": "The speed is 180 / 3 = 60 km/h, so in 5 hours it covers 60 x 5 = 300 km.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "The ratio of boys to girls in a coding club is 3:2. If there are 18 boys, how many girls are in the club?",
        "options": ["10", "12", "14", "15"],
        "correct_option_index": 1,
        "explanation": "3 parts equal 18, so 1 part equals 6, and 2 parts equal 12 girls.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "The average of five numbers is 24. When a sixth number is added, the average becomes 26. What is the sixth number?",
        "options": ["32", "34", "36", "38"],
        "correct_option_index": 2,
        "explanation": "Sum of five numbers is 120; sum of six numbers is 156; 156 - 120 = 36.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Pipe A fills a tank in 6 hours and Pipe B fills the same tank in 3 hours. Working together, how long will they take to fill the tank?",
        "options": ["1.5 hours", "2 hours", "2.5 hours", "4.5 hours"],
        "correct_option_index": 1,
        "explanation": "Combined rate is 1/6 + 1/3 = 1/2 tank per hour, which fills the tank in 2 hours.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "A fair six-sided die is rolled twice. What is the probability that the sum of the two rolls is 9?",
        "options": ["1/6", "1/9", "1/12", "2/9"],
        "correct_option_index": 1,
        "explanation": "Four outcomes out of 36 sum to 9: (3,6), (4,5), (5,4), and (6,3), giving 4/36 = 1/9.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "A server's response latency decreased by 20% after optimization, and later increased by 25% under heavy traffic. What is the net percentage change from the original latency?",
        "options": [
            "0% (No change)",
            "+5% increase",
            "-5% decrease",
            "+4% increase",
        ],
        "correct_option_index": 0,
        "explanation": "Multiplying by 0.80 and then by 1.25 equals 1.00, resulting in a 0% net change.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "In how many distinct ways can a 3-member committee be formed from 4 engineers and 3 designers if the committee must include at least 2 engineers?",
        "options": ["18", "22", "24", "35"],
        "correct_option_index": 1,
        "explanation": "C(4,2) x C(3,1) = 18 ways with 2 engineers plus C(4,3) x C(3,0) = 4 ways with 3 engineers, totaling 22.",
    },
    {
        "domain_code": "quantitative_aptitude",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "A sum of $10,000 is invested at 10% annual interest compounded yearly. What is the difference between the interest earned in the 3rd year alone and the 2nd year alone?",
        "options": ["$100", "$110", "$121", "$210"],
        "correct_option_index": 1,
        "explanation": "Year 2 interest is 10% of $11,000 ($1,100). Year 3 interest is 10% of $12,100 ($1,210). The difference is $110.",
    },
    # Pattern & Sequence Recognition
    {
        "domain_code": "pattern_recognition",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "What number comes next in the sequence: 3, 7, 11, 15, 19, ___?",
        "options": ["21", "22", "23", "25"],
        "correct_option_index": 2,
        "explanation": "Each term increases by 4, so 19 + 4 = 23.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "What number comes next in the sequence: 2, 6, 18, 54, ___?",
        "options": ["108", "144", "162", "216"],
        "correct_option_index": 2,
        "explanation": "Each term is multiplied by 3, so 54 x 3 = 162.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Which letter pair continues the pattern: AB, DE, GH, JK, ___?",
        "options": ["LM", "MN", "NO", "KL"],
        "correct_option_index": 1,
        "explanation": "Each pair skips one letter (C, F, I, L), so the next pair after JK is MN.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Find the next number in the sequence: 2, 5, 10, 17, 26, ___?",
        "options": ["35", "36", "37", "39"],
        "correct_option_index": 2,
        "explanation": "The differences increase by consecutive odd numbers (+3, +5, +7, +9, +11), giving 26 + 11 = 37.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Find the missing term: 4, 9, 19, 39, 79, ___?",
        "options": ["149", "158", "159", "169"],
        "correct_option_index": 2,
        "explanation": "Each term follows 2n + 1, so 2(79) + 1 = 159.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Identify the odd number out in the sequence: 8, 27, 64, 100, 125.",
        "options": ["27", "64", "100", "125"],
        "correct_option_index": 2,
        "explanation": "8, 27, 64, and 125 are perfect cubes (2^3 through 5^3), whereas 100 is not.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "What number replaces the blank: 1, 2, 6, 21, 88, ___?",
        "options": ["356", "440", "445", "450"],
        "correct_option_index": 2,
        "explanation": "The rule is a(n) = a(n-1) x k + k for k = 1, 2, 3, 4, 5: 88 x 5 + 5 = 445.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "In a 3x3 number grid, Row 1 is (2, 5, 12), Row 2 is (3, 7, 24), and Row 3 is (4, 9, ?). Each row follows the same rule. What is the missing number?",
        "options": ["36", "40", "44", "45"],
        "correct_option_index": 1,
        "explanation": "Each row follows first x (second + 1): 2x6=12, 3x8=24, and 4x10=40.",
    },
    {
        "domain_code": "pattern_recognition",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "What comes next in the alphanumeric sequence: Z2, X5, U10, Q17, ___?",
        "options": ["L24", "L26", "M26", "K25"],
        "correct_option_index": 1,
        "explanation": "Letters step backward by 2, 3, 4, 5 (Q - 5 = L), and numbers increase by 3, 5, 7, 9 (17 + 9 = 26), yielding L26.",
    },
    # Analytical Verbal Reasoning
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Compiler is to Code as Translator is to ___.",
        "options": ["Keyboard", "Language", "Dictionary", "Grammar"],
        "correct_option_index": 1,
        "explanation": "A compiler converts code from one form to another, just as a translator converts language.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Choose the word most nearly opposite in meaning to 'Concise'.",
        "options": ["Brief", "Clear", "Verbose", "Accurate"],
        "correct_option_index": 2,
        "explanation": "'Concise' means brief and to the point, whereas 'verbose' means using more words than needed.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Read the sentence: 'Although the prototype crashed during testing, the team gained insights that prevented a costly production failure.' What is the main takeaway?",
        "options": [
            "The prototype was a complete waste of effort",
            "The early failure produced valuable preventive insights",
            "Production failed despite testing",
            "The team skipped testing",
        ],
        "correct_option_index": 1,
        "explanation": "The sentence emphasizes that the testing crash yielded insights that prevented a worse failure later.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Blueprint is to Architect as Algorithm is to ___.",
        "options": ["Database", "Programmer", "Hardware", "Network"],
        "correct_option_index": 1,
        "explanation": "An architect designs a blueprint, just as a programmer designs an algorithm.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Passage: 'Cities that expanded dedicated bus lanes saw an 18% drop in peak-hour commute times, even though total vehicle registrations rose by 6%.' Which statement is best supported?",
        "options": [
            "Car ownership declined in those cities",
            "Dedicated bus lanes can reduce commute times despite growing vehicle numbers",
            "Peak-hour traffic was completely eliminated",
            "Bus fares dropped by 18%",
        ],
        "correct_option_index": 1,
        "explanation": "Commute times fell even while vehicle registrations grew, supporting option B directly.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Choose the word that best completes the sentence: 'Because the sensor readings fluctuated wildly without any clear trigger, the engineers concluded the anomalies were ___ rather than systematic.'",
        "options": ["sporadic", "predictable", "deliberate", "permanent"],
        "correct_option_index": 0,
        "explanation": "'Sporadic' contrasts directly with 'systematic' and matches irregular, untriggered fluctuations.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Argument: 'Students who sleep more than 7 hours before exams score higher on average; therefore, sleeping longer directly causes higher exam scores.' Which option best identifies a flaw in this reasoning?",
        "options": [
            "It ignores that correlation does not rule out confounding factors like better study habits",
            "It assumes exams are always held in the morning",
            "It proves that sleeping 12 hours guarantees a perfect score",
            "It fails to mention the subject of the exam",
        ],
        "correct_option_index": 0,
        "explanation": "Observing a statistical correlation alone does not prove direct causation without controlling for confounding variables.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Passage: 'While open-source software lowers licensing costs, organizations must still budget for security audits, maintenance, and staff training.' What is the author's primary purpose?",
        "options": [
            "To argue against using open-source software",
            "To show that open-source adoption carries operational costs beyond licensing",
            "To prove proprietary software is always cheaper",
            "To criticize security auditing standards",
        ],
        "correct_option_index": 1,
        "explanation": "The author balances licensing savings against ongoing operational expenses.",
    },
    {
        "domain_code": "verbal_comprehension",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "A study found that employees who switched to a four-day workweek reported higher job satisfaction, yet overall client response times slowed by 12%. Which conclusion is most defensible?",
        "options": [
            "The four-day workweek improved every performance metric",
            "The policy created a trade-off between employee satisfaction and client responsiveness",
            "Employees were dissatisfied with clients",
            "A three-day workweek would speed up response times",
        ],
        "correct_option_index": 1,
        "explanation": "Higher satisfaction paired with slower response times directly reflects an operational trade-off.",
    },
]


def seed() -> None:
    db = SessionLocal()
    try:
        domain_by_code: dict[str, CognitiveDomain] = {}
        domains_added = 0

        for item in DOMAINS:
            existing = (
                db.query(CognitiveDomain)
                .filter(CognitiveDomain.code == item["code"])
                .first()
            )
            if existing is None:
                existing = CognitiveDomain(**item)
                db.add(existing)
                db.flush()
                domains_added += 1
            domain_by_code[item["code"]] = existing

        questions_added = 0
        for q in QUESTIONS:
            domain = domain_by_code[q["domain_code"]]
            existing_q = (
                db.query(Question)
                .filter(
                    Question.domain_id == domain.id,
                    Question.prompt == q["prompt"],
                )
                .first()
            )
            if existing_q is None:
                db.add(
                    Question(
                        domain_id=domain.id,
                        prompt=q["prompt"],
                        options=q["options"],
                        correct_option_index=q["correct_option_index"],
                        difficulty=q["difficulty"],
                        time_limit_seconds=q["time_limit_seconds"],
                        explanation=q["explanation"],
                    )
                )
                questions_added += 1

        db.commit()
        total_domains = db.query(CognitiveDomain).count()
        total_questions = db.query(Question).count()
        print(
            f"Seed complete | Added {domains_added} domains, {questions_added} questions | "
            f"Totals in Neon: {total_domains} domains, {total_questions} questions"
        )
    finally:
        db.close()


if __name__ == "__main__":
    seed()