
from app.database import SessionLocal
from app.models import CognitiveDomain, Topic, Lesson


LEARNING_CONTENT = {
    "logical_reasoning": {
        "Logical Deduction": [
            (
                "Understanding Logical Statements",
                12,
                """
## Learning objectives
- Understand premises and conclusions.
- Distinguish facts from assumptions.
- Evaluate whether a conclusion logically follows.

## Concept
A logical argument consists of premises and a conclusion. A conclusion is valid only when it necessarily follows from the given premises.

Example:
- All engineers are graduates.
- Ravi is an engineer.
- Therefore, Ravi is a graduate.

The conclusion follows from both premises.

## Worked example
Premise 1: All roses are flowers.
Premise 2: Some flowers fade quickly.

Can we conclude that some roses fade quickly?

No. The second premise does not establish that roses belong to the group of flowers that fade quickly.

## Practice
1. All cats are mammals. Tom is a cat. What follows?
2. All laptops are electronic devices. Some electronic devices are expensive. Can we conclude that some laptops are expensive?

## Common mistakes
- Assuming the reverse of a statement is automatically true.
- Adding information that is not present in the premises.
"""
            ),
            (
                "Syllogisms and Venn Diagrams",
                15,
                """
## Learning objectives
- Interpret universal and particular statements.
- Solve syllogisms using Venn diagrams.
- Identify valid conclusions.

## Concept
Syllogisms use categorical statements such as:
- All A are B.
- No A are B.
- Some A are B.
- Some A are not B.

Venn diagrams represent these relationships visually.

## Worked example
Statements:
1. All doctors are educated.
2. Some educated people are writers.

Conclusion: Some doctors are writers.

This conclusion does not necessarily follow. The writers and doctors may be different groups within educated people.

## Practice
1. All apples are fruits. All fruits are foods. Does every apple belong to the food group?
2. No birds are mammals. All sparrows are birds. Can a sparrow be a mammal?

## Common mistakes
- Treating overlapping groups as identical groups.
- Confusing "all" with "some".
"""
            ),
            (
                "Assumptions and Inferences",
                15,
                """
## Learning objectives
- Identify implicit assumptions.
- Separate an inference from an assumption.
- Evaluate conclusions using supplied evidence.

## Concept
An assumption is an unstated idea required for an argument to work. An inference is a conclusion drawn from available information.

Example:
Statement: The college introduced online classes to improve attendance.

Possible assumption: Students can access the internet.

The assumption is necessary for the proposed approach to work, but it is not explicitly stated.

## Worked example
Statement: The library extended its opening hours because students requested more study time.

Inference: Students wanted additional opportunities to use the library.

This is supported by the statement.

## Practice
1. A company introduces flexible working hours to improve employee satisfaction. Identify a reasonable assumption.
2. A school installs more computers to support digital learning. What can be inferred?

## Common mistakes
- Treating personal opinions as evidence.
- Making conclusions stronger than the given information.
"""
            )
        ],
        "Analytical Reasoning": [
            (
                "Linear Arrangement Problems",
                15,
                """
## Learning objectives
- Arrange people or objects in a line.
- Interpret positional clues.
- Solve ordering constraints systematically.

## Concept
Linear arrangement questions provide clues about the relative positions of people or objects.

Start by fixing definite positions, then use relative clues to place the remaining elements.

## Worked example
Four students A, B, C and D stand in a row.
- A is to the left of B.
- C is to the right of B.
- D is to the left of A.

One valid arrangement is D, A, B, C.

## Practice
1. P is left of Q. R is right of Q. Write one possible order.
2. Five people stand in a row. A is in the middle, B is immediately left of A. What position does B occupy?

## Common mistakes
- Ignoring the direction specified in a clue.
- Assuming a unique arrangement when multiple arrangements are possible.
"""
            ),
            (
                "Circular Arrangements",
                15,
                """
## Learning objectives
- Understand circular seating arrangements.
- Interpret left and right positions.
- Solve arrangements with multiple constraints.

## Concept
In a circular arrangement, people sit around a circle. Fix one person at a reference position to avoid equivalent rotations.

Be careful: left and right depend on whether people face the centre or face outward.

## Worked example
A, B, C and D sit around a table facing the centre.
- B sits immediately clockwise from A.
- C sits immediately clockwise from B.

Their clockwise order begins A, B, C, followed by D.

## Practice
1. Four people sit around a circular table. Fix one person as the reference and list the remaining possible positions.
2. Why does fixing one person reduce unnecessary cases?

## Common mistakes
- Mixing clockwise and anticlockwise directions.
- Forgetting the facing direction.
"""
            ),
            (
                "Grouping and Selection",
                15,
                """
## Learning objectives
- Apply grouping constraints.
- Identify valid and invalid selections.
- Organise combinations systematically.

## Concept
Grouping problems involve selecting people or objects subject to conditions.

Translate each condition into a clear rule before generating possible groups.

## Worked example
A team must contain exactly two people from A, B and C.
- A and B cannot both be selected.
- C must be selected.

The valid selections are A and C, or B and C.

## Practice
1. A group needs two students from P, Q and R. P and Q cannot be together. List valid groups.
2. A team must contain at least one of A or B. Is a team containing neither valid?

## Common mistakes
- Forgetting conditions while listing combinations.
- Counting the same group in different orders.
"""
            )
        ],
        "Critical Reasoning": [
            (
                "Strengthening and Weakening Arguments",
                15,
                """
## Learning objectives
- Identify an argument's central claim.
- Find evidence that strengthens an argument.
- Find evidence that weakens an argument.

## Concept
An argument contains a claim supported by reasons or evidence.

A strengthening statement provides additional support. A weakening statement challenges the evidence, exposes an alternative explanation or identifies a limitation.

## Worked example
Claim: Installing bicycle stands will increase cycling to college.

Strengthening evidence: Many students currently avoid cycling because there is no secure place to park bicycles.

Weakening evidence: Most students live too far away to cycle to college.

## Practice
1. A college claims that recorded lectures improve learning. Give one supporting piece of evidence.
2. Give one piece of evidence that could weaken the claim.

## Common mistakes
- Choosing information that is interesting but unrelated.
- Confusing correlation with proof of causation.
"""
            ),
            (
                "Cause and Effect Reasoning",
                15,
                """
## Learning objectives
- Distinguish causes from effects.
- Recognise alternative explanations.
- Evaluate causal claims.

## Concept
A cause contributes to an outcome, while an effect is the resulting event.

Two events occurring together do not automatically prove that one caused the other.

## Worked example
Observation: Ice cream sales and swimming incidents both increase during summer.

It would be incorrect to conclude that ice cream sales cause swimming incidents. Hot weather may influence both.

## Practice
1. Students who sleep well often perform better in examinations. Does this prove sleep is the only cause?
2. A company increases advertising and sales increase. Identify another possible factor.

## Common mistakes
- Assuming that sequence proves causation.
- Ignoring confounding factors.
"""
            ),
            (
                "Evaluating Conclusions",
                12,
                """
## Learning objectives
- Identify supported conclusions.
- Recognise unsupported generalisations.
- Evaluate evidence carefully.

## Concept
A conclusion should be limited to what the available evidence supports.

A conclusion may be:
- Supported: follows from the evidence.
- Contradicted: conflicts with the evidence.
- Uncertain: cannot be established from the evidence.

## Worked example
Evidence: In a survey of 100 students, 70 prefer online notes.

Conclusion: Most surveyed students prefer online notes.

This is supported.

Conclusion: All college students prefer online notes.

This is not supported.

## Practice
1. A survey of 50 students finds that 30 use public transport. What can be concluded?
2. Can the survey establish the transport preferences of every student in the country?

## Common mistakes
- Generalising from a small sample.
- Treating uncertain conclusions as facts.
"""
            )
        ],
        "Coding and Direction Reasoning": [
            (
                "Letter and Number Coding",
                12,
                """
## Learning objectives
- Recognise alphabet position patterns.
- Decode simple letter-number transformations.
- Identify consistent coding rules.

## Concept
Letters can be represented by their alphabet positions:
A = 1, B = 2, ..., Z = 26.

A coding rule may shift letters, reverse sequences or use numerical positions.

## Worked example
If CAT is coded by moving every letter forward by one position:
C → D, A → B, T → U.

Therefore, CAT becomes DBU.

## Practice
1. Encode DOG by moving each letter forward by one.
2. Decode IFMMP using a backward shift of one.
3. What is the alphabet position of M?

## Common mistakes
- Applying different shifts to different letters without evidence.
- Forgetting the alphabet wraparound from Z to A.
"""
            ),
            (
                "Symbol Substitution",
                12,
                """
## Learning objectives
- Interpret symbol-based operations.
- Apply substitution rules consistently.
- Evaluate expressions after decoding.

## Concept
A question may assign a special meaning to ordinary symbols. Always replace the symbols according to the given definitions before calculating.

## Worked example
Suppose:
- @ means addition.
- # means multiplication.

Then 4 @ 3 # 2 becomes 4 + 3 × 2.

Using multiplication before addition, the answer is 10.

## Practice
1. If @ means subtraction, calculate 12 @ 5.
2. If # means addition and @ means multiplication, evaluate 3 @ 4 # 2.

## Common mistakes
- Using the normal meaning of a symbol instead of its assigned meaning.
- Ignoring mathematical precedence.
"""
            ),
            (
                "Direction and Distance",
                15,
                """
## Learning objectives
- Track movement in four directions.
- Calculate displacement.
- Distinguish distance travelled from shortest distance.

## Concept
North, South, East and West are perpendicular directions.

Distance is the total path travelled. Displacement is the shortest straight-line distance between the starting and ending points.

## Worked example
A person walks 3 km east and then 4 km north.

The shortest distance from the starting point is:

√(3² + 4²) = 5 km.

## Practice
1. Walk 6 km north and 8 km east. Find the displacement.
2. Walk 5 km east and 5 km west. Find total distance and displacement.

## Common mistakes
- Reporting total distance as displacement.
- Reversing directions when interpreting a return journey.
"""
            )
        ]
    },

    "quantitative_aptitude": {
        "Number Systems": [
            (
                "Types of Numbers",
                12,
                """
## Learning objectives
- Identify natural, whole and integer numbers.
- Understand rational and irrational numbers.
- Classify real numbers.

## Concept
Natural numbers are counting numbers. Whole numbers include zero. Integers include negative numbers, zero and positive numbers.

Rational numbers can be expressed as p/q, where q is not zero. Irrational numbers cannot be expressed as a ratio of integers.

## Worked example
- 5: natural, whole, integer and rational.
- -3: integer and rational.
- 0.5: rational.
- √2: irrational.

## Practice
1. Classify -8.
2. Is 0 a whole number?
3. Is 0.333... rational?

## Common mistakes
- Assuming every decimal is irrational.
- Forgetting that integers are also rational numbers.
"""
            ),
            (
                "Divisibility and Factors",
                15,
                """
## Learning objectives
- Apply divisibility rules.
- Find factors and multiples.
- Understand prime and composite numbers.

## Concept
A factor divides a number exactly. A multiple is obtained by multiplying a number by an integer.

Useful divisibility rules:
- 2: last digit is even.
- 3: sum of digits is divisible by 3.
- 5: last digit is 0 or 5.
- 9: sum of digits is divisible by 9.
- 10: last digit is 0.

## Worked example
Is 378 divisible by 9?

3 + 7 + 8 = 18. Since 18 is divisible by 9, 378 is divisible by 9.

## Practice
1. Check whether 456 is divisible by 3.
2. List all positive factors of 12.
3. Is 29 prime or composite?

## Common mistakes
- Checking only the last digit for divisibility by 3 or 9.
"""
            ),
            (
                "HCF and LCM",
                15,
                """
## Learning objectives
- Calculate highest common factor.
- Calculate least common multiple.
- Apply HCF and LCM to word problems.

## Concept
HCF is the largest number that divides each given number exactly.

LCM is the smallest positive number that is a multiple of all the given numbers.

## Worked example
For 12 and 18:
- Factors of 12: 1, 2, 3, 4, 6, 12.
- Factors of 18: 1, 2, 3, 6, 9, 18.
- HCF = 6.
- LCM = 36.

## Practice
1. Find the HCF of 20 and 30.
2. Find the LCM of 8 and 12.
3. Two events repeat every 6 and 8 days. After how many days will they coincide?

## Common mistakes
- Confusing the largest common factor with the smallest common multiple.
"""
            )
        ],
        "Arithmetic": [
            (
                "Percentages",
                15,
                """
## Learning objectives
- Convert fractions and decimals into percentages.
- Calculate percentage increase and decrease.
- Solve practical percentage problems.

## Concept
Percentage means per hundred.

Percentage = (Part / Whole) × 100.

Percentage change = (Change / Original value) × 100.

## Worked example
A product costs ₹800 and receives a 10% discount.

Discount = 800 × 10/100 = ₹80.

Final price = ₹720.

## Practice
1. Find 15% of 600.
2. A value increases from 200 to 250. Find the percentage increase.
3. Find 20% of 450.

## Common mistakes
- Using the new value instead of the original value as the percentage-change base.
"""
            ),
            (
                "Ratio and Proportion",
                12,
                """
## Learning objectives
- Simplify ratios.
- Divide quantities in a given ratio.
- Solve direct proportion problems.

## Concept
A ratio compares quantities using division.

A proportion states that two ratios are equal.

## Worked example
Divide ₹600 in the ratio 2:3.

Total parts = 5.

First share = 600 × 2/5 = ₹240.

Second share = 600 × 3/5 = ₹360.

## Practice
1. Simplify 24:36.
2. Divide 900 in the ratio 4:5.
3. If 3 notebooks cost ₹60, find the cost of 5 notebooks at the same rate.

## Common mistakes
- Dividing by one part instead of the total number of parts.
"""
            ),
            (
                "Profit, Loss and Discount",
                15,
                """
## Learning objectives
- Calculate cost price and selling price relationships.
- Find profit and loss percentages.
- Calculate discounts.

## Concept
Profit = Selling Price − Cost Price.

Loss = Cost Price − Selling Price.

Profit percentage = Profit / Cost Price × 100.

Discount = Marked Price − Selling Price.

## Worked example
An item costs ₹500 and sells for ₹600.

Profit = ₹100.

Profit percentage = 100/500 × 100 = 20%.

## Practice
1. An item bought for ₹800 sells for ₹720. Find the loss percentage.
2. A marked price of ₹1,000 receives a 15% discount. Find the selling price.

## Common mistakes
- Calculating profit percentage using selling price instead of cost price.
"""
            )
        ],
        "Algebra and Equations": [
            (
                "Linear Equations",
                15,
                """
## Learning objectives
- Form linear equations.
- Solve equations with one variable.
- Verify solutions.

## Concept
A linear equation in one variable has the general form ax + b = c, where a is not zero.

Perform the same operation on both sides to maintain equality.

## Worked example
3x + 5 = 20.

3x = 15.

x = 5.

Verification: 3(5) + 5 = 20.

## Practice
1. Solve 2x + 7 = 19.
2. Solve 5x − 10 = 15.
3. A number increased by 8 equals 21. Find the number.

## Common mistakes
- Changing a sign incorrectly when moving terms.
- Performing an operation on only one side.
"""
            ),
            (
                "Quadratic Equations",
                18,
                """
## Learning objectives
- Recognise quadratic equations.
- Factorise simple quadratic expressions.
- Understand the discriminant.

## Concept
A quadratic equation has the form ax² + bx + c = 0, where a is not zero.

The quadratic formula is:

x = (-b ± √(b² - 4ac)) / 2a.

The discriminant is b² - 4ac.

## Worked example
x² - 5x + 6 = 0.

Factorising:

(x - 2)(x - 3) = 0.

Therefore, x = 2 or x = 3.

## Practice
1. Solve x² - 7x + 12 = 0.
2. Identify a, b and c in 2x² + 3x - 5 = 0.

## Common mistakes
- Forgetting both roots.
- Incorrectly applying signs in the quadratic formula.
"""
            ),
            (
                "Sequences and Series",
                15,
                """
## Learning objectives
- Identify arithmetic progressions.
- Identify geometric progressions.
- Calculate terms and sums.

## Concept
In an arithmetic progression (AP), the difference between consecutive terms is constant.

Nth AP term: a + (n - 1)d.

In a geometric progression (GP), consecutive terms have a constant ratio.

Nth GP term: ar^(n - 1).

## Worked example
Sequence: 3, 7, 11, 15...

First term a = 3, common difference d = 4.

The fifth term is 3 + 4(4) = 19.

## Practice
1. Find the 10th term of 2, 5, 8, 11...
2. Identify the common ratio of 3, 6, 12, 24...
3. Find the next term of 5, 10, 15, 20...

## Common mistakes
- Confusing the common difference with the common ratio.
"""
            )
        ],
        "Data Interpretation": [
            (
                "Tables and Data Comparison",
                12,
                """
## Learning objectives
- Read tabular data.
- Compare values across categories.
- Calculate totals and percentage differences.

## Concept
Tables organise data into rows and columns. Read the row and column headings before performing calculations.

## Worked example
A shop sells:
- Monday: 20 items.
- Tuesday: 30 items.
- Wednesday: 25 items.

Total = 75 items.

Tuesday sales exceed Monday by 10 items.

Percentage increase = 10/20 × 100 = 50%.

## Practice
1. Find the total of 15, 25 and 40.
2. Compare 60 with 45 using percentage increase.
3. Which is the largest value: 28, 35 or 31?

## Common mistakes
- Comparing values from different categories accidentally.
"""
            ),
            (
                "Bar and Pie Charts",
                15,
                """
## Learning objectives
- Interpret bar charts.
- Understand pie-chart sectors.
- Convert chart values into percentages.

## Concept
A bar chart compares categories using bar lengths or heights.

A pie chart represents a whole using sectors. The total angle is 360 degrees.

Sector angle = Category value / Total value × 360.

## Worked example
A category represents 25% of a pie chart.

Its angle is 0.25 × 360 = 90 degrees.

## Practice
1. Find the angle representing 20% of a pie chart.
2. A bar chart shows 40 units in one category and 60 in another. Find their total.
3. What percentage of 200 is 50?

## Common mistakes
- Forgetting that pie-chart angles must total 360 degrees.
"""
            ),
            (
                "Averages and Weighted Mean",
                15,
                """
## Learning objectives
- Calculate arithmetic mean.
- Understand weighted averages.
- Apply averages to practical data.

## Concept
Mean = Sum of observations / Number of observations.

A weighted mean accounts for different importance or frequency values.

Weighted mean = Sum of (value × weight) / Sum of weights.

## Worked example
Scores are 60, 70 and 80.

Mean = (60 + 70 + 80)/3 = 70.

## Practice
1. Find the mean of 10, 20, 30 and 40.
2. Find the weighted mean of scores 60 and 80 with weights 1 and 3.
3. If five students have an average score of 50, find their total score.

## Common mistakes
- Dividing by the wrong number of observations.
- Ignoring weights when calculating a weighted mean.
"""
            )
        ]
    },

    "verbal_comprehension": {
        "Reading Comprehension": [
            (
                "Identifying Main Ideas",
                12,
                """
## Learning objectives
- Identify the central idea of a passage.
- Distinguish main ideas from supporting details.
- Summarise a paragraph accurately.

## Concept
The main idea explains what a passage is primarily about. Supporting details provide examples, reasons or evidence.

Read the entire passage before choosing a main-idea answer.

## Worked example
Passage: Regular exercise supports physical fitness. It can improve cardiovascular health, strengthen muscles and support general wellbeing.

Main idea: Regular exercise benefits physical health.

The individual benefits are supporting details.

## Practice
Read the passage: "Libraries provide access to books, research materials and quiet study spaces. They also help students develop independent learning habits."

1. Identify its main idea.
2. Name one supporting detail.

## Common mistakes
- Selecting a minor example instead of the central point.
"""
            ),
            (
                "Finding Supporting Details",
                12,
                """
## Learning objectives
- Locate explicit information.
- Distinguish evidence from personal opinion.
- Match questions with relevant passage details.

## Concept
Supporting details explain or prove the main idea. They may include facts, examples, statistics or explanations.

## Worked example
Passage: Solar energy is renewable. Solar panels convert sunlight into electricity and can reduce dependence on fossil fuels.

Question: What do solar panels convert?

Answer: Sunlight into electricity.

This information is explicitly stated.

## Practice
Passage: "Online learning allows students to access lessons remotely. It can offer flexible schedules, but it requires self-discipline."

1. What is one benefit of online learning?
2. What challenge does the passage mention?

## Common mistakes
- Answering from personal knowledge instead of the passage.
"""
            ),
            (
                "Inference from Passages",
                15,
                """
## Learning objectives
- Draw reasonable conclusions.
- Identify implied information.
- Avoid unsupported assumptions.

## Concept
An inference is a conclusion supported by clues in a passage, even when it is not stated directly.

## Worked example
Passage: Meena carried an umbrella and wore a raincoat before leaving home. The sky was dark.

Reasonable inference: Meena expected rain.

The passage does not explicitly say that it was raining.

## Practice
Passage: "The roads were covered with fallen leaves, and the trees had turned yellow and orange."

1. Which season might be suggested?
2. Is it certain that the passage describes autumn?

## Common mistakes
- Treating a possible inference as an unquestionable fact.
"""
            )
        ],
        "Vocabulary": [
            (
                "Synonyms and Antonyms",
                12,
                """
## Learning objectives
- Identify words with similar meanings.
- Identify words with opposite meanings.
- Use context to select appropriate vocabulary.

## Concept
A synonym has a similar meaning to another word. An antonym has an opposite meaning.

Examples:
- Rapid: Fast (synonym).
- Ancient: Modern (antonym).
- Generous: Giving (synonym).
- Expand: Contract (antonym).

## Worked example
Choose the synonym of "brief":
A. Short
B. Heavy
C. Difficult
D. Empty

Answer: A. Short.

## Practice
1. Give an antonym for "optimistic".
2. Give a synonym for "accurate".
3. Choose the antonym of "increase".

## Common mistakes
- Choosing a word with a similar sound rather than similar meaning.
"""
            ),
            (
                "Contextual Vocabulary",
                15,
                """
## Learning objectives
- Infer word meanings from context.
- Recognise contextual clues.
- Understand multiple meanings of words.

## Concept
A word may have several meanings. The surrounding sentence helps determine which meaning is intended.

## Worked example
Sentence: "The manager addressed the issue immediately."

Here, "addressed" means dealt with or responded to, not the location of a person.

## Practice
1. In "The glass was fragile, so handle it carefully", what does fragile mean?
2. In "She delivered a compelling argument", what does compelling suggest?
3. Explain the meaning of "bright" in "a bright student".

## Common mistakes
- Using only the first dictionary meaning.
"""
            ),
            (
                "Word Usage and Idioms",
                12,
                """
## Learning objectives
- Understand common idioms.
- Select words appropriate to a sentence.
- Recognise figurative language.

## Concept
An idiom is an expression whose meaning is different from the literal meanings of its individual words.

Examples:
- Break the ice: Begin a conversation in a comfortable way.
- Once in a blue moon: Very rarely.
- Hit the nail on the head: Identify something exactly.

## Worked example
"He visits his hometown once in a blue moon."

Meaning: He visits very rarely.

## Practice
1. Explain "piece of cake".
2. What does "under the weather" mean?
3. Use "break the ice" in a sentence.

## Common mistakes
- Interpreting idioms literally.
"""
            )
        ],
        "Grammar and Sentence Structure": [
            (
                "Parts of Speech",
                12,
                """
## Learning objectives
- Identify nouns, verbs and adjectives.
- Recognise adverbs and prepositions.
- Understand how words function in sentences.

## Concept
Common parts of speech:
- Noun: names a person, place, thing or idea.
- Verb: expresses an action or state.
- Adjective: describes a noun.
- Adverb: modifies a verb, adjective or another adverb.
- Preposition: expresses relationships such as place or time.

## Worked example
"The intelligent student answered quickly."

Intelligent: adjective.
Student: noun.
Answered: verb.
Quickly: adverb.

## Practice
Identify the parts of speech:
1. The bird sings beautifully.
2. She walked into the room.
3. The tall building is new.

## Common mistakes
- Identifying a word without considering its role in the sentence.
"""
            ),
            (
                "Subject-Verb Agreement",
                15,
                """
## Learning objectives
- Match verbs with their subjects.
- Identify singular and plural subjects.
- Recognise common agreement errors.

## Concept
A singular subject generally takes a singular verb, while a plural subject takes a plural verb.

## Worked example
Incorrect: She go to college.

Correct: She goes to college.

Incorrect: The students is ready.

Correct: The students are ready.

## Practice
Choose the correct verb:
1. He (play/plays) football.
2. The children (is/are) outside.
3. Each student (has/have) a notebook.

## Common mistakes
- Letting a nearby noun distract from the actual subject.
"""
            ),
            (
                "Tenses and Sentence Correction",
                15,
                """
## Learning objectives
- Recognise present, past and future tenses.
- Maintain consistent tense.
- Correct common sentence errors.

## Concept
Tense indicates when an action happens.

Examples:
- Present: She studies.
- Past: She studied.
- Future: She will study.

## Worked example
Incorrect: Yesterday, I go to the library.

Correct: Yesterday, I went to the library.

The time marker "yesterday" requires past tense.

## Practice
1. Correct: He eat breakfast every morning.
2. Correct: They was playing football.
3. Change "She writes a letter" into past tense.

## Common mistakes
- Mixing tenses without a reason.
- Using an incorrect past-tense form.
"""
            )
        ],
        "Verbal Logic": [
            (
                "Sentence Ordering",
                15,
                """
## Learning objectives
- Arrange sentences into a coherent paragraph.
- Identify introductory and concluding statements.
- Recognise linking words and references.

## Concept
A coherent paragraph follows a logical sequence. Look for introductions, chronological clues, pronouns and cause-effect relationships.

## Worked example
A. Finally, the cake was served.
B. First, the ingredients were mixed.
C. The mixture was then baked.

Correct order: B, C, A.

## Practice
Arrange:
A. The plants began to grow.
B. Seeds were placed in the soil.
C. Water was added regularly.

## Common mistakes
- Starting with a sentence that depends on information not yet introduced.
"""
            ),
            (
                "Para Jumbles and Connectors",
                15,
                """
## Learning objectives
- Identify relationships between sentences.
- Use connectors appropriately.
- Arrange paragraphs logically.

## Concept
Connectors express relationships:
- However: contrast.
- Therefore: result.
- Furthermore: additional information.
- For example: illustration.
- Although: concession.

## Worked example
"Ravi prepared thoroughly. Therefore, he performed well."

Therefore indicates a result.

## Practice
Choose suitable connectors:
1. It was raining. ___, the match continued.
2. She studied consistently. ___, her performance improved.
3. He is hardworking. ___, he needs more practice.

## Common mistakes
- Using a result connector when the sentence expresses contrast.
"""
            ),
            (
                "Analogies and Verbal Relationships",
                15,
                """
## Learning objectives
- Identify relationships between word pairs.
- Apply the same relationship to another pair.
- Recognise category, function and opposite relationships.

## Concept
An analogy compares two pairs using the same relationship.

Examples:
- Bird : Fly :: Fish : Swim.
- Pen : Write :: Knife : Cut.
- Hot : Cold :: Light : Dark.

## Worked example
Doctor : Hospital :: Teacher : ?

A teacher commonly works in a school.

Answer: School.

## Practice
1. Book : Read :: Food : ?
2. Puppy : Dog :: Kitten : ?
3. Day : Night :: Summer : ?

## Common mistakes
- Choosing an answer related to only one word rather than matching the relationship.
"""
            )
        ]
    },

    "pattern_recognition": {
        "Number and Symbol Patterns": [
            (
                "Arithmetic Number Patterns",
                12,
                """
## Learning objectives
- Identify constant differences.
- Recognise increasing and decreasing sequences.
- Predict subsequent terms.

## Concept
An arithmetic sequence has a constant difference between consecutive terms.

## Worked example
4, 7, 10, 13, ...

The difference is +3.

Next term = 16.

## Practice
1. Find the next term: 5, 10, 15, 20, ...
2. Find the next term: 30, 25, 20, 15, ...
3. Identify the common difference: 8, 12, 16, 20.

## Common mistakes
- Checking only one pair of consecutive numbers.
"""
            ),
            (
                "Geometric and Multiplicative Patterns",
                15,
                """
## Learning objectives
- Recognise multiplication patterns.
- Identify common ratios.
- Calculate subsequent terms.

## Concept
In a geometric sequence, each term is obtained by multiplying the previous term by a constant ratio.

## Worked example
2, 6, 18, 54, ...

Each term is multiplied by 3.

Next term = 162.

## Practice
1. Find the next term: 3, 9, 27, 81, ...
2. Find the common ratio: 5, 10, 20, 40.
3. Find the next term: 100, 50, 25, ...

## Common mistakes
- Assuming addition when the sequence uses multiplication.
"""
            ),
            (
                "Mixed and Alternating Sequences",
                15,
                """
## Learning objectives
- Recognise alternating patterns.
- Separate interleaved sequences.
- Identify sequences with changing operations.

## Concept
Some sequences contain two patterns arranged alternately. Separate odd-positioned and even-positioned terms to analyse them.

## Worked example
2, 10, 4, 20, 6, 30, ...

Odd positions: 2, 4, 6.

Even positions: 10, 20, 30.

Next term = 8.

## Practice
1. Find the next term: 1, 5, 2, 10, 3, 15, ...
2. Analyse: 3, 8, 6, 16, 9, 24, ...
3. Identify two alternating sequences in a sequence of your choice.

## Common mistakes
- Applying one rule to every term without checking alternating positions.
"""
            )
        ],
        "Visual and Spatial Patterns": [
            (
                "Shape Classification",
                12,
                """
## Learning objectives
- Identify common shape properties.
- Classify shapes by sides and angles.
- Recognise visual similarities and differences.

## Concept
Shapes can be classified by properties such as:
- Number of sides.
- Number of vertices.
- Symmetry.
- Angle types.

## Worked example
A triangle has three sides and three vertices. A quadrilateral has four sides and four vertices.

## Practice
1. How many sides does a pentagon have?
2. Which shape has no straight sides?
3. How many vertices does a hexagon have?

## Common mistakes
- Classifying shapes by orientation rather than their properties.
"""
            ),
            (
                "Rotation and Reflection",
                15,
                """
## Learning objectives
- Understand rotation.
- Identify mirror reflection.
- Track orientation changes.

## Concept
Rotation turns a shape around a fixed point. Reflection produces a mirror image across a line.

A rotation may change orientation without changing the shape's dimensions.

## Worked example
A square rotated by 90 degrees remains a square. Its orientation changes, but its side lengths remain the same.

## Practice
1. What is the result of rotating a square by 180 degrees?
2. Does reflection change the size of a shape?
3. What is the difference between rotation and reflection?

## Common mistakes
- Confusing a mirror image with a rotated image.
"""
            ),
            (
                "Spatial Arrangement",
                15,
                """
## Learning objectives
- Understand relative positions in space.
- Identify object orientations.
- Interpret simple spatial transformations.

## Concept
Spatial reasoning involves understanding how objects are positioned relative to each other.

Use reference directions and fixed points to track changes.

## Worked example
If an arrow points north and rotates clockwise by 90 degrees, it points east.

A second clockwise rotation of 90 degrees makes it point south.

## Practice
1. Rotate a west-facing arrow clockwise by 90 degrees.
2. What direction does a south-facing arrow point after a 180-degree rotation?
3. Explain how a mirror image differs from a rotation.

## Common mistakes
- Reversing clockwise and anticlockwise directions.
"""
            )
        ],
        "Matrix and Sequence Completion": [
            (
                "Two-Dimensional Number Matrices",
                15,
                """
## Learning objectives
- Analyse row and column relationships.
- Identify missing matrix values.
- Test consistent arithmetic rules.

## Concept
A number matrix may follow a rule across rows, columns or both.

Check whether the same operation is applied consistently.

## Worked example
Consider:

2  4  6
3  6  9
4  8  ?

Each row follows multiplication by 1, 2 and 3.

The missing number is 12.

## Practice
1. Complete: 1, 2, 3 / 2, 4, 6 / 3, 6, ?
2. Identify a possible rule for a 3 × 3 matrix where each row increases by 2.

## Common mistakes
- Finding a rule that works for only one row.
"""
            ),
            (
                "Missing Figure Patterns",
                15,
                """
## Learning objectives
- Identify repeated visual rules.
- Recognise changes in shape and orientation.
- Predict a missing figure.

## Concept
Visual sequences may change through:
- Rotation.
- Reflection.
- Increasing or decreasing elements.
- Alternating shapes.
- Changes in shading or position.

## Worked example
Imagine a sequence of arrows:
Up, Right, Down, Left.

Each arrow rotates clockwise by 90 degrees.

The next arrow returns to Up.

## Practice
1. A shape gains one dot in each successive figure. How many dots will the fifth figure have if the first has one?
2. A triangle rotates clockwise by 90 degrees each step. Describe its fourth orientation.
3. Identify two properties you would inspect in a missing-figure question.

## Common mistakes
- Looking only at the overall appearance instead of individual changing features.
"""
            ),
            (
                "Rule-Based Pattern Completion",
                15,
                """
## Learning objectives
- Discover rules across multiple attributes.
- Identify repeating cycles.
- Complete patterns using consistent transformations.

## Concept
A pattern may combine several attributes, such as shape, size, colour and orientation.

Analyse each attribute independently before combining the rules.

## Worked example
Sequence:
Small circle, Large circle, Small square, Large square.

The size alternates, while the shape changes after every two figures.

The next figure would be Small triangle if the shape cycle continues with triangle.

## Practice
1. A pattern alternates red and blue while increasing the number of dots. Identify its two rules.
2. How would you test whether a visual sequence repeats every three figures?
3. Create a four-step pattern using rotation and alternating shapes.

## Common mistakes
- Assuming a single transformation explains every attribute.
"""
            )
        ],
        "Abstract Reasoning": [
            (
                "Odd One Out",
                12,
                """
## Learning objectives
- Identify shared properties.
- Find an item that violates a common rule.
- Explain classification choices.

## Concept
Odd-one-out questions contain a group of items sharing a property and one item that differs.

Compare categories, properties, functions and numerical relationships.

## Worked example
Apple, Mango, Banana, Carrot.

Carrot is the odd one out because it is commonly classified as a vegetable, while the others are fruits.

## Practice
1. 2, 4, 6, 9, 8. Identify the odd one out based on evenness.
2. Square, Triangle, Circle, Rectangle. Identify a possible odd one out and explain your rule.
3. Red, Blue, Green, Seven.

## Common mistakes
- Choosing an item without stating a consistent distinguishing property.
"""
            ),
            (
                "Classification and Grouping",
                12,
                """
## Learning objectives
- Group objects by shared properties.
- Recognise multiple classification rules.
- Apply category relationships.

## Concept
Classification groups items based on shared characteristics.

Possible properties include shape, size, function, material or category.

## Worked example
Rose, Lotus, Jasmine and Carrot.

Rose, Lotus and Jasmine are flowers. Carrot is a vegetable.

## Practice
1. Group circle, square, triangle and cube into suitable categories.
2. Which item does not belong: chair, table, sofa, mango?
3. Give two different classification rules for a group of numbers.

## Common mistakes
- Using inconsistent grouping criteria.
"""
            ),
            (
                "Abstract Relationship Patterns",
                15,
                """
## Learning objectives
- Identify relationships between abstract objects.
- Recognise changes in multiple attributes.
- Apply transformation rules.

## Concept
Abstract reasoning may involve shapes, symbols or arrangements without requiring language or advanced calculations.

Look for changes in:
- Number of elements.
- Position.
- Orientation.
- Size.
- Shading.
- Repetition.

## Worked example
A sequence contains one triangle, then two triangles, then three triangles.

The number of shapes increases by one each step.

The next figure should contain four triangles.

## Practice
1. A sequence rotates a square by 45 degrees each step. Describe the next orientation.
2. A pattern adds two dots at each step. If the first figure has one dot, how many dots are in the fourth?
3. List three attributes to inspect when solving an abstract pattern.

## Common mistakes
- Ignoring one changing attribute.
- Selecting a rule that does not explain the complete sequence.
"""
            )
        ]
    }
}


DOMAIN_CODES = {
    "logical_reasoning": "Logical & Deductive Reasoning",
    "quantitative_aptitude": "Quantitative Reasoning",
    "verbal_comprehension": "Analytical Verbal Reasoning",
    "pattern_recognition": "Pattern & Sequence Recognition",
}


def get_or_create_topic(db, domain_id, topic_name, description, order):
    topic = (
        db.query(Topic)
        .filter(
            Topic.domain_id == domain_id,
            Topic.name == topic_name
        )
        .first()
    )

    if topic is None:
        topic = Topic(
            domain_id=domain_id,
            name=topic_name,
            description=description,
            display_order=order,
            is_active=True
        )
        db.add(topic)
        db.flush()
    else:
        topic.description = description
        topic.display_order = order
        topic.is_active = True

    return topic


def get_or_create_lesson(db, topic_id, title, content, minutes, order):
    lesson = (
        db.query(Lesson)
        .filter(
            Lesson.topic_id == topic_id,
            Lesson.title == title
        )
        .first()
    )

    if lesson is None:
        lesson = Lesson(
            topic_id=topic_id,
            title=title,
            content=content,
            estimated_minutes=minutes,
            display_order=order,
            is_published=True
        )
        db.add(lesson)
    else:
        lesson.content = content
        lesson.estimated_minutes = minutes
        lesson.display_order = order
        lesson.is_published = True


def seed_learning():
    db = SessionLocal()

    try:
        domains = {
            domain.code: domain
            for domain in db.query(CognitiveDomain).all()
        }

        missing = [
            code for code in DOMAIN_CODES
            if code not in domains
        ]

        if missing:
            raise ValueError(
                f"Required cognitive domains not found: {missing}"
            )

        topic_count = 0
        lesson_count = 0

        for domain_code, topic_data in LEARNING_CONTENT.items():
            domain = domains[domain_code]

            for topic_order, (topic_name, lessons) in enumerate(
                topic_data.items(), start=1
            ):
                description = (
                    f"Develop your understanding and practical skills "
                    f"in {topic_name.lower()}."
                )

                topic = get_or_create_topic(
                    db,
                    domain.id,
                    topic_name,
                    description,
                    topic_order
                )

                topic_count += 1

                for lesson_order, lesson_data in enumerate(
                    lessons, start=1
                ):
                    title, minutes, content = lesson_data

                    get_or_create_lesson(
                        db,
                        topic.id,
                        title,
                        content.strip(),
                        minutes,
                        lesson_order
                    )

                    lesson_count += 1

        db.commit()

        print("Learning content seeded successfully.")
        print(f"Topics processed: {topic_count}")
        print(f"Lessons processed: {lesson_count}")

        actual_topics = db.query(Topic).count()
        actual_lessons = db.query(Lesson).count()

        print(f"Total topics in database: {actual_topics}")
        print(f"Total lessons in database: {actual_lessons}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_learning()
