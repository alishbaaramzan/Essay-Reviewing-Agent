def punctuation_issues():
    return """
**Punctuation Issues:**
- "I like pizza it is tasty" → "I like pizza. It is tasty" (ADD: period to separate clauses)
- "She went to store but forgot bag" → "She went to the store, but forgot her bag" (ADD: comma before 'but')
- "John was late, he missed bus" → "John was late; he missed the bus" (REWRITE: use semicolon for related clauses)
"""

def tense_consistency():
    return """
**Tense Consistency:**
- "Yesterday I go to park" → "Yesterday I went to the park" (REWRITE: use past tense for past actions)
- "She is walking to school and saw dog" → "She was walking to school and saw a dog" (REWRITE: maintain consistent tense)
- Stories must be narrated in past tense
"""

def spelling_mistakes():
    return """
**Spelling Mistakes:**
- "I dont know answer" → "I don't know the answer" (REWRITE: correct contraction spelling)
- "She fell a sleep" → "She fell asleep" (REWRITE: correct spelling)
"""

def capitalization_errors():
    return """
**Capitalization Errors:**
- "i went to store" → "I went to the store" (REWRITE: capitalize first letter and 'I')
- "john went to park" → "John went to the park" (REWRITE: capitalize proper nouns)
"""

def grammar_and_mechanics():
    return """
**Grammar and Mechanics:**
- "He goed to store" → "He went to the store" (REWRITE: correct past tense)
- "She don't like pizza" → "She doesn't like pizza" (REWRITE: subject-verb agreement)
- "Me and my friend are going" → "My friend and I are going" (REWRITE: correct pronoun case)
- "The books is on table" → "The book is on the table" (REWRITE: subject-verb agreement)
- Use "an" before vowel sounds, "a" before consonant sounds
"""

def unclear_sentences():
    return """
**Unclear Sentences (Ask: Who? What? When? Where? Why? How?):**
- "The thing happened fast" → "The accident occurred suddenly" (REWRITE: 'thing' is vague, be specific)
- "She did it well" → "She performed the piano piece flawlessly" (ADD: What did she do?)
- "They made us feel happy" → "My cats made us feel happy" (ADD: Who is 'they'?)
- "It was important" → "This experience was important because it taught me perseverance" (ADD: What was important? Why?)
"""

def repetition_issues():
    return """
**Repetition Issues:**
- "I love school. I love school because" → "I love school because" (DELETE: repetitive opening)
- "He likes basketball, he likes soccer" → "He enjoys both basketball and soccer" (REWRITE: avoid repeating 'he likes')
- "I went to park to play, I went to park to enjoy view" → "I went to the park to play and enjoy the view" (REWRITE: combine repeated phrases)
"""

def vocabulary_usage():
    return """
**Vocabulary Usage (ALWAYS required):**
- "good meal" → "delicious meal" (REWRITE: too basic, use descriptive adjective)
- "big dog" → "enormous dog" (REWRITE: use stronger, grade-appropriate vocabulary)  
- "nice weather" → "pleasant weather" (REWRITE: vague word, be more specific)
- Flag vague words: "thing", "good", "stuff", "it", unclear pronouns
"""

def does_not_sound_right():
    return """
**Awkward/Unnatural Phrasing (Does not sound right!):**
- "Firstly, I always celebrate" → "I always celebrate" (DELETE: 'Firstly' is awkward here)
- "Basically, she was tired" → "She was tired" (DELETE: 'Basically' adds no value)
- "And even more..." → "Additionally," (REWRITE: don't start with 'And', use proper transition)
- "The dog also needs attention, so you will need to play with it" → "Dogs also need attention, so owners must play with their pets" (REWRITE: sounds more natural)
"""

def off_topic_content():
    return """
**Off-Topic Content:**
- Check that all sentences support the paragraph's main idea
- Move sentences that belong in different paragraphs
- Delete content that doesn't relate to the prompt/topic
"""

def genre_misalignment():
    return """
**Genre Misalignment:**
- Narrative essays should tell a story with events and characters
- Expository essays should inform or explain topics
- Persuasive essays should use arguments to support a viewpoint
"""