from sqlalchemy import func

from app.database import SessionLocal
from app.models import Question, Topic

TOPIC_QUESTIONS = [
    # --- Vocabulary (4) ---
    {
        "topic": "Vocabulary",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Choose the word or phrase closest in meaning to 'concise'.",
        "options": [
            "Brief and clear",
            "Loud and forceful",
            "Confusing and long",
            "Careless and hasty",
        ],
        "correct_option_index": 0,
        "explanation": "'Concise' means expressing much in few words—brief and clear.",
    },
    {
        "topic": "Vocabulary",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Choose the antonym (opposite) of 'scarce'.",
        "options": ["Rare", "Abundant", "Fragile", "Hidden"],
        "correct_option_index": 1,
        "explanation": "'Scarce' means in short supply, so its opposite is 'abundant'.",
    },
    {
        "topic": "Vocabulary",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Despite initial skepticism, the engineer's _______ presentation convinced the board to approve the plan.",
        "options": ["ambiguous", "lucid", "redundant", "tentative"],
        "correct_option_index": 1,
        "explanation": "'Lucid' means clear and easy to understand, fitting a convincing presentation.",
    },
    {
        "topic": "Vocabulary",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Which word describes an argument that sounds plausible on the surface but is actually false?",
        "options": ["Veracious", "Specious", "Pragmatic", "Empirical"],
        "correct_option_index": 1,
        "explanation": "'Specious' refers to reasoning that appears valid superficially but is fallacious.",
    },
    # --- Grammar and Sentence Structure (6) ---
    {
        "topic": "Grammar and Sentence Structure",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Choose the grammatically correct sentence.",
        "options": [
            "Neither of the reports were accurate.",
            "Neither of the reports was accurate.",
            "Neither of the report was accurate.",
            "Neither of the reports are accurate.",
        ],
        "correct_option_index": 1,
        "explanation": "'Neither' is singular and takes the singular verb 'was' with a plural object ('reports').",
    },
    {
        "topic": "Grammar and Sentence Structure",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Which sentence uses the correct pronoun case?",
        "options": [
            "Between you and I, the test was fair.",
            "The coach praised Ravi and I.",
            "Between you and me, the test was fair.",
            "Her and me finished the lab early.",
        ],
        "correct_option_index": 2,
        "explanation": "'Between' is a preposition, so it requires the object pronoun 'me'.",
    },
    {
        "topic": "Grammar and Sentence Structure",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Identify the sentence with correct parallel structure.",
        "options": [
            "She likes reading, to jog, and cooking.",
            "She likes reading, jogging, and cooking.",
            "She likes to read, jogging, and to cook.",
            "She likes read, jog, and cook.",
        ],
        "correct_option_index": 1,
        "explanation": "All three items use matching gerund forms: reading, jogging, and cooking.",
    },
    {
        "topic": "Grammar and Sentence Structure",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Which revision fixes the dangling modifier in: 'Walking into the library, the silence immediately calmed her'?",
        "options": [
            "Walking into the library, her calmness grew from the silence.",
            "As she walked into the library, the silence immediately calmed her.",
            "Walking into the library, the quiet books calmed her.",
            "Walking into the library, it was immediately silent.",
        ],
        "correct_option_index": 1,
        "explanation": "Adding the explicit subject 'she' clarifies who walked into the library.",
    },
    {
        "topic": "Grammar and Sentence Structure",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Which sentence uses the subjunctive mood correctly?",
        "options": [
            "The professor insisted that every student submits the draft on Friday.",
            "The professor insisted that every student submit the draft on Friday.",
            "The professor insisted that every student submitted the draft on Friday.",
            "The professor insisted that every student will submit the draft on Friday.",
        ],
        "correct_option_index": 1,
        "explanation": "After verbs of demand like 'insisted that', formal English uses the base verb 'submit'.",
    },
    {
        "topic": "Grammar and Sentence Structure",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Select the sentence that properly punctuates two independent clauses joined by a conjunctive adverb.",
        "options": [
            "The experiment failed, however, the team gained useful data.",
            "The experiment failed; however, the team gained useful data.",
            "The experiment failed however; the team gained useful data.",
            "The experiment failed: however the team gained useful data.",
        ],
        "correct_option_index": 1,
        "explanation": "A semicolon precedes 'however' and a comma follows it when connecting two independent clauses.",
    },
    # --- Reading Comprehension (3) ---
    {
        "topic": "Reading Comprehension",
        "difficulty": 1,
        "time_limit_seconds": 50,
        "prompt": "Passage: 'Urban tree canopies lower street temperatures by up to 4°C while filtering airborne dust. Cities investing in street trees also report lower summer electricity bills.' What is the main idea?",
        "options": [
            "Street trees are expensive for cities to maintain.",
            "Urban trees provide measurable cooling and environmental benefits.",
            "Electricity bills rise sharply during winter.",
            "Airborne dust prevents trees from growing in cities.",
        ],
        "correct_option_index": 1,
        "explanation": "Both sentences highlight the cooling, air-filtering, and energy-saving benefits of urban trees.",
    },
    {
        "topic": "Reading Comprehension",
        "difficulty": 2,
        "time_limit_seconds": 65,
        "prompt": "Passage: 'Although early electric vehicles struggled with short ranges, advances in battery chemistry and fast-charging corridors have made intercity travel practical.' What role does the first clause play?",
        "options": [
            "It proves electric vehicles cannot travel on highways.",
            "It introduces a past limitation that recent progress has overcome.",
            "It argues that gasoline engines are more efficient.",
            "It shows that charging times have doubled.",
        ],
        "correct_option_index": 1,
        "explanation": "The 'Although...' clause contrasts an earlier drawback with modern improvements.",
    },
    {
        "topic": "Reading Comprehension",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Passage: 'When a museum removed explanatory plaques from one gallery, visitors spent 30% longer looking at each painting, yet post-visit quizzes showed lower recall of historical facts.' Which conclusion is best supported?",
        "options": [
            "Removing plaques improves factual retention.",
            "Longer visual engagement does not automatically produce stronger historical recall.",
            "Visitors dislike reading plaques in museums.",
            "Paintings without plaques are always more famous.",
        ],
        "correct_option_index": 1,
        "explanation": "The passage directly pairs longer viewing time with lower factual quiz recall.",
    },
    # --- Verbal Logic (3) ---
    {
        "topic": "Verbal Logic",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Complete the analogy: THERMOMETER : TEMPERATURE :: BAROMETER : _______",
        "options": [
            "Wind speed",
            "Atmospheric pressure",
            "Rainfall",
            "Humidity",
        ],
        "correct_option_index": 1,
        "explanation": "A thermometer measures temperature, and a barometer measures atmospheric pressure.",
    },
    {
        "topic": "Verbal Logic",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Argument: 'Every top-performing student in our class drinks coffee; therefore, drinking coffee causes high grades.' What reasoning flaw is present?",
        "options": [
            "Confusing correlation with causation",
            "Personal attack (ad hominem)",
            "Circular definition",
            "Appeal to authority",
        ],
        "correct_option_index": 0,
        "explanation": "Two traits occurring together does not prove one causes the other.",
    },
    {
        "topic": "Verbal Logic",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Claim: 'Expanding public transit will reduce highway congestion because commuters always prefer cheaper travel.' Which assumption is necessary for this claim?",
        "options": [
            "Public transit will be cheaper than driving and practical enough to attract highway commuters.",
            "Highways will be permanently closed to private vehicles.",
            "Fuel prices will fall by half next year.",
            "All commuters live within walking distance of their offices.",
        ],
        "correct_option_index": 0,
        "explanation": "For cheaper travel preference to cut highway congestion, transit must actually be cheaper and usable by drivers.",
    },
    # --- Logical Deduction (3) ---
    {
        "topic": "Logical Deduction",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "All laptops in the lab run Linux. This computer is a laptop in the lab. What must be true?",
        "options": [
            "This computer runs Linux.",
            "All Linux computers are in the lab.",
            "This computer is brand new.",
            "Some lab laptops do not run Linux.",
        ],
        "correct_option_index": 0,
        "explanation": "By direct universal instantiation, any lab laptop must run Linux.",
    },
    {
        "topic": "Logical Deduction",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Rule: 'If the server overheats, the backup fan turns on.' The backup fan did NOT turn on. What strictly follows?",
        "options": [
            "The server did not overheat.",
            "The server overheated anyway.",
            "The server is turned off.",
            "No conclusion can be drawn.",
        ],
        "correct_option_index": 0,
        "explanation": "By modus tollens (if P then Q; not Q -> therefore not P), the server did not overheat.",
    },
    {
        "topic": "Logical Deduction",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Premise 1: No reptiles are warm-blooded. Premise 2: Some aquatic animals are reptiles. What must follow?",
        "options": [
            "No aquatic animals are warm-blooded.",
            "Some aquatic animals are not warm-blooded.",
            "All warm-blooded animals live on land.",
            "All aquatic animals are reptiles.",
        ],
        "correct_option_index": 1,
        "explanation": "The aquatic animals that are reptiles cannot be warm-blooded, so at least some aquatic animals are not warm-blooded.",
    },
    # --- Analytical Reasoning (3) ---
    {
        "topic": "Analytical Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Four books—A, B, C, and D—are stacked vertically. A is directly above B, C is at the very bottom, and D is above A. Which book is on top?",
        "options": ["A", "B", "C", "D"],
        "correct_option_index": 3,
        "explanation": "From top to bottom the stack must be D, A, B, C, placing D on top.",
    },
    {
        "topic": "Analytical Reasoning",
        "difficulty": 2,
        "time_limit_seconds": 65,
        "prompt": "Five friends (P, Q, R, S, T) sit in a row from left to right. R is in the exact middle, P is at the far left, Q sits immediately to the right of R, and T is not next to P. Who sits immediately to the right of P?",
        "options": ["Q", "R", "S", "T"],
        "correct_option_index": 2,
        "explanation": "Positions 1, 3, and 4 are P, R, and Q. Since T cannot take position 2, S sits at position 2 immediately right of P.",
    },
    {
        "topic": "Analytical Reasoning",
        "difficulty": 3,
        "time_limit_seconds": 80,
        "prompt": "Three boxes are labeled 'Apples', 'Oranges', and 'Mixed', and EVERY label is wrong. You draw one fruit from the box labeled 'Mixed' and it is an apple. What must be inside the box labeled 'Oranges'?",
        "options": [
            "Only apples",
            "Only oranges",
            "Mixed apples and oranges",
            "Cannot be determined",
        ],
        "correct_option_index": 2,
        "explanation": "The 'Mixed' box cannot be mixed, so it holds only Apples. The 'Oranges' box cannot hold Oranges or Apples, so it must hold Mixed.",
    },
    # --- Critical Reasoning (4) ---
    {
        "topic": "Critical Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A company redesigned its logo and saw sales rise 20%, concluding the logo caused the growth. Which fact most weakens this conclusion?",
        "options": [
            "The company ran a 50% discount promotion during the exact same week.",
            "The new logo uses blue and white colors.",
            "The graphic designer won an industry award.",
            "The website loads in under two seconds.",
        ],
        "correct_option_index": 0,
        "explanation": "A major simultaneous discount offers a strong alternative explanation for the sales spike.",
    },
    {
        "topic": "Critical Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Which statement is an objective, verifiable fact rather than an opinion?",
        "options": [
            "Python is the most enjoyable programming language.",
            "Water boils at 100°C at standard atmospheric pressure.",
            "Classical music is superior to jazz.",
            "Morning classes are always too early.",
        ],
        "correct_option_index": 1,
        "explanation": "The boiling point of water at standard pressure is an empirically testable fact.",
    },
    {
        "topic": "Critical Reasoning",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "After installing bright LED streetlights on Main Street, nighttime accidents dropped 35%. What best strengthens the claim that the lights caused the drop?",
        "options": [
            "A nearby street with similar traffic but no new lights saw no decrease in accidents.",
            "Daytime traffic on Main Street increased slightly.",
            "The LED bulbs use less electricity than older lamps.",
            "Residents liked the modern design of the light poles.",
        ],
        "correct_option_index": 0,
        "explanation": "A comparable control street without the intervention helps rule out citywide trends.",
    },
    {
        "topic": "Critical Reasoning",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Poll: '90% of people who completed our voluntary online survey support building a new stadium.' Why is this poll unreliable for predicting a citywide vote?",
        "options": [
            "Voluntary online respondents often reflect self-selection bias rather than a representative sample.",
            "90% is mathematically impossible in survey statistics.",
            "Stadium construction takes multiple years.",
            "Online forms cannot record binary yes/no responses.",
        ],
        "correct_option_index": 0,
        "explanation": "People who feel strongly about the stadium are far more likely to volunteer responses, biasing the sample.",
    },
    # --- Coding and Direction Reasoning (6) ---
    {
        "topic": "Coding and Direction Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "In a shift cipher, every letter moves forward by 1 position (A->B, B->C, ..., Z->A). How is 'CAT' coded?",
        "options": ["DBU", "BZS", "DCU", "EBU"],
        "correct_option_index": 0,
        "explanation": "Shifting each letter forward by 1 turns C->D, A->B, and T->U, giving DBU.",
    },
    {
        "topic": "Coding and Direction Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Priya walks 5 km north, then turns right and walks 3 km. Which direction is she facing now?",
        "options": ["North", "South", "East", "West"],
        "correct_option_index": 2,
        "explanation": "Turning right (90° clockwise) from North faces East.",
    },
    {
        "topic": "Coding and Direction Reasoning",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Arun walks 6 m north, then turns right and walks 8 m. What is the shortest straight-line distance from his starting point?",
        "options": ["10 m", "12 m", "14 m", "8 m"],
        "correct_option_index": 0,
        "explanation": "By the Pythagorean theorem, sqrt(6^2 + 8^2) = sqrt(36 + 64) = 10 m.",
    },
    {
        "topic": "Coding and Direction Reasoning",
        "difficulty": 2,
        "time_limit_seconds": 65,
        "prompt": "If 'MIND' is coded as 'NKQH' (shifting letters by +1, +2, +3, +4 respectively), how is 'TEST' coded?",
        "options": ["UGVX", "UFVX", "UGWY", "UHVX"],
        "correct_option_index": 0,
        "explanation": "T+1=U, E+2=G, S+3=V, and T+4=X, yielding UGVX.",
    },
    {
        "topic": "Coding and Direction Reasoning",
        "difficulty": 3,
        "time_limit_seconds": 80,
        "prompt": "A rover starts facing North. It turns 90° clockwise and moves 4 m, turns 180° and moves 10 m, then turns 90° clockwise and moves 8 m. How far is it from the start?",
        "options": ["6 m", "8 m", "10 m", "14 m"],
        "correct_option_index": 2,
        "explanation": "Net movement is 4 - 10 = -6 m East (6 m West) and 8 m North; distance = sqrt(6^2 + 8^2) = 10 m.",
    },
    {
        "topic": "Coding and Direction Reasoning",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "In a code, 'sky is blue' = '482', 'blue sea deep' = '295', and 'deep sky clear' = '541'. Which digit stands for 'clear'?",
        "options": ["1", "4", "5", "9"],
        "correct_option_index": 0,
        "explanation": "'blue' = 2, 'deep' = 5, and 'sky' = 4 from shared phrases, leaving 'clear' = 1.",
    },
    # --- Number and Symbol Patterns (3) ---
    {
        "topic": "Number and Symbol Patterns",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "What is the next number in the sequence: 4, 9, 14, 19, 24, ___?",
        "options": ["27", "28", "29", "31"],
        "correct_option_index": 2,
        "explanation": "The sequence increases by a constant +5 each step: 24 + 5 = 29.",
    },
    {
        "topic": "Number and Symbol Patterns",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Find the next term in the sequence: 2, 6, 12, 20, 30, ___?",
        "options": ["38", "40", "42", "44"],
        "correct_option_index": 2,
        "explanation": "Differences grow by +2 each step (+4, +6, +8, +10, +12), so 30 + 12 = 42.",
    },
    {
        "topic": "Number and Symbol Patterns",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Find the next term in the alternating sequence: 3, 20, 6, 17, 12, 14, 24, ___?",
        "options": ["10", "11", "12", "48"],
        "correct_option_index": 1,
        "explanation": "Odd positions double (3, 6, 12, 24) while even positions subtract 3 (20, 17, 14, 11).",
    },
    # --- Visual and Spatial Patterns (6) ---
    {
        "topic": "Visual and Spatial Patterns",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "An arrow starts pointing Up at Step 1 and rotates 90° clockwise each step (Up, Right, Down, Left...). Which way does it point at Step 6?",
        "options": ["Up", "Right", "Down", "Left"],
        "correct_option_index": 1,
        "explanation": "The 4-step cycle repeats at Step 5 (Up), so Step 6 points Right.",
    },
    {
        "topic": "Visual and Spatial Patterns",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "How many flat faces does a standard cube have?",
        "options": ["4", "6", "8", "12"],
        "correct_option_index": 1,
        "explanation": "A cube has 6 square faces, 12 edges, and 8 vertices.",
    },
    {
        "topic": "Visual and Spatial Patterns",
        "difficulty": 2,
        "time_limit_seconds": 55,
        "prompt": "On a standard die, opposite faces sum to 7. If 2 is on top and 3 faces you, which number is on the bottom?",
        "options": ["1", "4", "5", "6"],
        "correct_option_index": 2,
        "explanation": "Opposite faces add to 7, so 7 - 2 = 5 is on the bottom.",
    },
    {
        "topic": "Visual and Spatial Patterns",
        "difficulty": 2,
        "time_limit_seconds": 55,
        "prompt": "Which capital letter looks identical when reflected left-to-right across a vertical mirror line?",
        "options": ["A", "B", "F", "R"],
        "correct_option_index": 0,
        "explanation": "The letter 'A' has vertical bilateral symmetry, whereas B, F, and R reverse horizontally.",
    },
    {
        "topic": "Visual and Spatial Patterns",
        "difficulty": 3,
        "time_limit_seconds": 80,
        "prompt": "A 3x3x3 solid cube is painted red on all outer faces and cut into 27 unit cubes. How many unit cubes have paint on EXACTLY two faces?",
        "options": ["6", "8", "12", "18"],
        "correct_option_index": 2,
        "explanation": "Only the center cube of each of the 12 edges has exactly two painted faces: 12 x 1 = 12.",
    },
    {
        "topic": "Visual and Spatial Patterns",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "A square sheet of paper is folded in half vertically, then in half horizontally. One hole is punched through the center of the folded square. How many holes appear when unfolded?",
        "options": ["1", "2", "4", "8"],
        "correct_option_index": 2,
        "explanation": "Two folds create 4 overlapping quadrants, so a single center punch creates 4 symmetric holes.",
    },
    # --- Matrix and Sequence Completion (3) ---
    {
        "topic": "Matrix and Sequence Completion",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "In a 3x3 grid, each row follows the same rule: Row 1 = [3, 5, 8], Row 2 = [6, 4, 10], Row 3 = [7, 9, ?]. Find '?'.",
        "options": ["14", "15", "16", "18"],
        "correct_option_index": 2,
        "explanation": "The third entry equals the sum of the first two: 7 + 9 = 16.",
    },
    {
        "topic": "Matrix and Sequence Completion",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Find the missing middle number: Row 1 = [4, 20, 5], Row 2 = [3, 21, 7], Row 3 = [6, ?, 8].",
        "options": ["42", "46", "48", "54"],
        "correct_option_index": 2,
        "explanation": "In each row, the middle value is the product of the outer two: 6 x 8 = 48.",
    },
    {
        "topic": "Matrix and Sequence Completion",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Find the missing value in the matrix: Row 1 = [2, 3, 13], Row 2 = [3, 4, 25], Row 3 = [5, 12, ?].",
        "options": ["60", "119", "144", "169"],
        "correct_option_index": 3,
        "explanation": "Each row follows a^2 + b^2 = c: 5^2 + 12^2 = 25 + 144 = 169.",
    },
    # --- Abstract Reasoning (4) ---
    {
        "topic": "Abstract Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A polygon series adds one side per step: Triangle (3), Square (4), Pentagon (5), ___. What comes next?",
        "options": ["Circle", "Hexagon", "Octagon", "Rectangle"],
        "correct_option_index": 1,
        "explanation": "Adding one side to a 5-sided pentagon gives a 6-sided hexagon.",
    },
    {
        "topic": "Abstract Reasoning",
        "difficulty": 1,
        "time_limit_seconds": 50,
        "prompt": "Which number triple breaks the pattern shared by the other three?",
        "options": ["(2, 4, 6)", "(10, 12, 14)", "(7, 9, 11)", "(3, 6, 12)"],
        "correct_option_index": 3,
        "explanation": "The first three triples increase by +2 each step, while (3, 6, 12) doubles each step.",
    },
    {
        "topic": "Abstract Reasoning",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "A rule toggles fill and adds 1 side: [Filled Triangle -> Hollow Square], [Hollow Square -> Filled Pentagon]. What does [Filled Pentagon] become?",
        "options": [
            "Filled Hexagon",
            "Hollow Hexagon",
            "Hollow Square",
            "Filled Heptagon",
        ],
        "correct_option_index": 1,
        "explanation": "Toggling Filled to Hollow and adding 1 side to a pentagon gives a Hollow Hexagon.",
    },
    {
        "topic": "Abstract Reasoning",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Suppose a custom operator is defined as a # b = (a x b) - (a + b). What is 5 # 4?",
        "options": ["9", "11", "15", "20"],
        "correct_option_index": 1,
        "explanation": "(5 x 4) - (5 + 4) = 20 - 9 = 11.",
    },
    # --- Number Systems (5) ---
    {
        "topic": "Number Systems",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Which of the following numbers is prime?",
        "options": ["21", "27", "29", "33"],
        "correct_option_index": 2,
        "explanation": "29 has no positive divisors other than 1 and itself; 21, 27, and 33 are divisible by 3.",
    },
    {
        "topic": "Number Systems",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "What is the greatest common divisor (GCD) of 24 and 36?",
        "options": ["6", "8", "12", "18"],
        "correct_option_index": 2,
        "explanation": "12 is the largest integer that divides both 24 (2x12) and 36 (3x12).",
    },
    {
        "topic": "Number Systems",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "What is the remainder when 2^5 is divided by 7?",
        "options": ["1", "2", "4", "6"],
        "correct_option_index": 2,
        "explanation": "2^5 = 32, and 32 = 4 x 7 + 4, leaving a remainder of 4.",
    },
    {
        "topic": "Number Systems",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "What is the least common multiple (LCM) of 12, 15, and 20?",
        "options": ["30", "45", "60", "120"],
        "correct_option_index": 2,
        "explanation": "Prime factors give 2^2 x 3 x 5 = 60, the smallest common multiple of 12, 15, and 20.",
    },
    {
        "topic": "Number Systems",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "What is the units (last) digit of 7^22?",
        "options": ["1", "3", "7", "9"],
        "correct_option_index": 3,
        "explanation": "Units digits of powers of 7 cycle every 4 terms (7, 9, 3, 1); 22 mod 4 = 2, giving 9.",
    },
    # --- Arithmetic (3) ---
    {
        "topic": "Arithmetic",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A notebook originally costs Rs. 200 and is discounted by 15%. What is the sale price?",
        "options": ["Rs. 165", "Rs. 170", "Rs. 175", "Rs. 185"],
        "correct_option_index": 1,
        "explanation": "15% of 200 is 30, so the discounted price is 200 - 30 = Rs. 170.",
    },
    {
        "topic": "Arithmetic",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "A train covers 180 km in 2.5 hours. What is its average speed?",
        "options": ["60 km/h", "68 km/h", "72 km/h", "75 km/h"],
        "correct_option_index": 2,
        "explanation": "Speed = distance / time = 180 / 2.5 = 72 km/h.",
    },
    {
        "topic": "Arithmetic",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Pipe A fills a tank in 6 hours and Pipe B fills it in 12 hours. Working together, how many hours do they take?",
        "options": ["3 hours", "4 hours", "4.5 hours", "9 hours"],
        "correct_option_index": 1,
        "explanation": "Combined rate is 1/6 + 1/12 = 3/12 = 1/4 tank per hour, so it fills in 4 hours.",
    },
    # --- Algebra and Equations (4) ---
    {
        "topic": "Algebra and Equations",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "Solve for x: 3x - 7 = 14.",
        "options": ["5", "6", "7", "8"],
        "correct_option_index": 2,
        "explanation": "Adding 7 gives 3x = 21, so x = 7.",
    },
    {
        "topic": "Algebra and Equations",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "If f(x) = 2x + 5, what is the value of f(4)?",
        "options": ["11", "13", "14", "18"],
        "correct_option_index": 1,
        "explanation": "Substitute x = 4: f(4) = 2(4) + 5 = 13.",
    },
    {
        "topic": "Algebra and Equations",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "If x + y = 12 and x - y = 4, what is the value of x * y?",
        "options": ["24", "28", "32", "36"],
        "correct_option_index": 2,
        "explanation": "Adding the equations gives 2x = 16 (x = 8) and y = 4, so x * y = 32.",
    },
    {
        "topic": "Algebra and Equations",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "What is the sum of the roots of the quadratic equation x^2 - 7x + 10 = 0?",
        "options": ["-7", "5", "7", "10"],
        "correct_option_index": 2,
        "explanation": "By Vieta's formula (-b/a) or factoring (x - 2)(x - 5) = 0, the roots 2 and 5 sum to 7.",
    },
    # --- Data Interpretation (5) ---
    {
        "topic": "Data Interpretation",
        "difficulty": 1,
        "time_limit_seconds": 45,
        "prompt": "A store sold 40, 55, 45, and 60 units across four weeks. What was the average weekly sales?",
        "options": ["45", "48", "50", "52"],
        "correct_option_index": 2,
        "explanation": "(40 + 55 + 45 + 60) / 4 = 200 / 4 = 50 units.",
    },
    {
        "topic": "Data Interpretation",
        "difficulty": 1,
        "time_limit_seconds": 50,
        "prompt": "In a class of 50 students, 18 chose AI, 20 chose Web Dev, and the rest chose Cybersecurity. What percentage chose Cybersecurity?",
        "options": ["12%", "20%", "24%", "28%"],
        "correct_option_index": 2,
        "explanation": "50 - (18 + 20) = 12 students; 12 / 50 = 24%.",
    },
    {
        "topic": "Data Interpretation",
        "difficulty": 2,
        "time_limit_seconds": 60,
        "prompt": "Monthly revenue rose from Rs. 80,000 in January to Rs. 100,000 in February. What was the percentage increase?",
        "options": ["20%", "22.5%", "25%", "30%"],
        "correct_option_index": 2,
        "explanation": "Increase of 20,000 over base 80,000 is 20,000 / 80,000 = 25%.",
    },
    {
        "topic": "Data Interpretation",
        "difficulty": 2,
        "time_limit_seconds": 65,
        "prompt": "A budget of Rs. 400,000 is split: Operations 45%, R&D 30%, Marketing 15%, Admin 10%. How much more goes to Operations than Marketing?",
        "options": ["Rs. 60,000", "Rs. 100,000", "Rs. 120,000", "Rs. 180,000"],
        "correct_option_index": 2,
        "explanation": "45% - 15% = 30% of Rs. 400,000 = Rs. 120,000.",
    },
    {
        "topic": "Data Interpretation",
        "difficulty": 3,
        "time_limit_seconds": 75,
        "prompt": "Team A averages 70 across 6 quizzes, and Team B averages 82 across 4 quizzes. What is the combined average across all 10 quizzes?",
        "options": ["74.8", "75.0", "76.0", "76.8"],
        "correct_option_index": 0,
        "explanation": "Total score = (70 x 6) + (82 x 4) = 420 + 328 = 748; 748 / 10 = 74.8.",
    },
]


def main() -> None:
    db = SessionLocal()
    try:
        topics_by_name = {
            t.name: t for t in db.query(Topic).filter(Topic.is_active.is_(True)).all()
        }
        existing_prompts = {
            row[0] for row in db.query(Question.prompt).all()
        }

        inserted = 0
        skipped = 0
        missing_topics = set()

        for item in TOPIC_QUESTIONS:
            topic = topics_by_name.get(item["topic"])
            if topic is None:
                missing_topics.add(item["topic"])
                continue
            if item["prompt"] in existing_prompts:
                skipped += 1
                continue

            db.add(
                Question(
                    domain_id=topic.domain_id,
                    topic_id=topic.id,
                    prompt=item["prompt"],
                    options=item["options"],
                    correct_option_index=item["correct_option_index"],
                    difficulty=item["difficulty"],
                    time_limit_seconds=item["time_limit_seconds"],
                    explanation=item["explanation"],
                    is_active=True,
                )
            )
            existing_prompts.add(item["prompt"])
            inserted += 1

        db.commit()

        print(f"Inserted: {inserted} | Skipped (already present): {skipped}")
        if missing_topics:
            print("Missing topics:", sorted(missing_topics))

        total_active = (
            db.query(func.count(Question.id))
            .filter(Question.is_active.is_(True))
            .scalar()
        )
        diffs = (
            db.query(Question.difficulty, func.count(Question.id))
            .filter(Question.is_active.is_(True))
            .group_by(Question.difficulty)
            .order_by(Question.difficulty)
            .all()
        )
        print(f"Total active questions: {total_active} | By difficulty: {diffs}")

        per_topic = (
            db.query(Topic.name, func.count(Question.id))
            .outerjoin(
                Question,
                (Question.topic_id == Topic.id) & (Question.is_active.is_(True)),
            )
            .group_by(Topic.id, Topic.name)
            .order_by(Topic.name.asc())
            .all()
        )
        for name, cnt in per_topic:
            print(f"  {name}: {cnt} active questions")
    finally:
        db.close()


if __name__ == "__main__":
    main()