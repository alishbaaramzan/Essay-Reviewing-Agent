from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import re
import openai
import faiss
import numpy as np
from dotenv import load_dotenv
from typing import List, Dict
from historical_examples_for_RAG import example_essays
from prompt_micro_examples_trimmed import *

app = Flask(__name__)
CORS(app)

# Loading api key from .env
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# Extract highlight/suggestion/raw essay text 
def extract_highlight_and_suggestion(essay_text: str):
    highlight_pattern = r"\[\[highlight\]\](.*?)\[\[/highlight\]\]"
    suggestion_pattern = r"\[\[suggestion\]\](.*?)\[\[/suggestion\]\]"

    highlights = re.findall(highlight_pattern, essay_text, re.DOTALL)
    suggestions = re.findall(suggestion_pattern, essay_text, re.DOTALL)

    raw_text = re.sub(highlight_pattern, r'\1', essay_text)
    raw_text = re.sub(suggestion_pattern, "", raw_text)

    return raw_text.strip(), highlights, suggestions

# Get embeddings 
def get_embeddings(texts: List[str]) -> np.ndarray:
    response = openai.Embedding.create(
        model="text-embedding-3-small",
        input=texts
    )
    return np.array([item['embedding'] for item in response['data']])

# Initializing FAISS indices 
extracted_essays = [
    {
        "raw": extract_highlight_and_suggestion(e["text"])[0],
        "highlights": extract_highlight_and_suggestion(e["text"])[1],
        "suggestions": extract_highlight_and_suggestion(e["text"])[2],
        "grade": e["grade"]
    }
    for e in example_essays
]

grade_to_index = {}
grade_to_examples = {}

for grade in set(e["grade"] for e in extracted_essays):
    grade_examples = [e for e in extracted_essays if e["grade"] == grade]
    texts = [e["raw"] for e in grade_examples]
    embeddings = get_embeddings(texts)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    grade_to_index[grade] = index
    grade_to_examples[grade] = grade_examples

# finding the matching essay from the database
def match_student_essay(student_essay: str, grade: int) -> dict:
    if grade not in grade_to_index:
        raise ValueError(f"No examples available for grade {grade}.")

    query_embedding = get_embeddings([student_essay])
    distances, indices = grade_to_index[grade].search(query_embedding, k=1)

    best_match = grade_to_examples[grade][indices[0][0]]
    return {
        "raw_text": best_match["raw"],
        "highlights": best_match["highlights"], 
        "suggestions": best_match["suggestions"]
    }

def build_system_prompt(example_essay, example_highlights: List[str], example_suggestions: List[str]) -> str:

    additional_examples = f"""

        ## ADDITIONAL COMMON ISSUES & EXAMPLES:

        {punctuation_issues()}

        {tense_consistency()}

        {spelling_mistakes()}

        {capitalization_errors()}

        {grammar_and_mechanics()}

        {unclear_sentences()}

        {repetition_issues()}

        {vocabulary_usage()}

        {does_not_sound_right()}

        {off_topic_content()}

        {genre_misalignment()}

        ## REINFORCEMENT NOTES:
        - Adjust feedback complexity based on student grade level
        - Always explain WHY something needs to be changed
        - Appreciate good writing when you see it
        - Check overall essay alignment with prompt/topic
        - Suggest better organization of paragraph/sentence if needed
        """
    return f"""You are an English writing tutor providing inline feedback for Grade-level student essays. 

        ## CRITICAL: ANNOTATION FORMAT REQUIREMENTS 
        Annotate the essay inline, DO NOT give feedback at the end. 
        You MUST use this exact HTML format for ALL annotations: 

        **For text that needs improvement: Use gray background**
        <mark style="background-color: #D3D3D3;">problematic text</mark> <span style="color:#228B22; font-weight:500">(ADD/MOVE/REWRITE: specific explanation + suggested fix)</span> 

        **For text that should be deleted/replaced: Use gray background with line-through** 
        <mark style="background-color: #D3D3D3; text-decoration: line-through;">text to delete</mark> <span style="color:#228B22; font-weight:500">(DELETE: reason + replacement)</span> 

        Always use commands like ADD,MOVE,DELETE, REWRITE + an explanation of 'why' 

        ## EVALUATION PRIORITY ORDER (Check in this sequence): 

        ### 1. ESSAY STRUCTURE (Highest Priority)  # THIS IS IMPORTANT
        Check these structural elements FIRST before any grammar: 

        **Introduction Issues:** 
        - Missing hook to grab reader attention 
        - Insufficient background information 
        - Missing or weak thesis statement (should be last sentence of intro) 
        - Thesis must follow format: Topic + Position + 3 Supporting Reasons IN SPECIFIC ORDER 

        **Body Paragraph Issues:** 
        - Missing topic sentences (first sentence of each paragraph) 
        - *Topic sentences with vague pronouns ("It helps..." instead of "Pets help...") 
        - Paragraphs not following 5-sentence structure: Topic → Explanation → Examples/Detail → Concluding sentence (needs to tie examples back to the topic) 
        - Ask for examples to explain the topic sentence if there aren't any 
        - Missing transition words to connect paragraphs 
        - **MANDATORY** Paragraphs not matching thesis order : If the thesis lists 3 reasons (e.g., "Pets help by providing companionship, teaching responsibility, and offering comfort"), the body paragraphs MUST follow this EXACT order: 
        - Body Paragraph 1: companionship 
        - Body Paragraph 2: responsibility   
        - Body Paragraph 3: comfort 

        **Conclusion Issues:** 
        - Missing restatement of thesis 
        - No summary of main points 
        - Missing final reflection or call to action 

        ### 2. CONTENT & CLARITY (Apply WH-Questions to ALL new ideas) 

        **MANDATORY WH-QUESTION CHECK FOR EVERY NEW IDEA:** 
        - **ALWAYS ask: Who? What? When? Where? Why? How?** whenever a new concept, person, event, or claim is introduced 
        - **Flag ANY statement that lacks essential details** using this format: 

        <mark style="background-color: #D3D3D3;">vague statement</mark> <span style="color:#228B22; font-weight:500">(ADD: [WH-question] - Who/What/When/Where/Why/How + specific detail needed)</span> 

        **Common WH-Question Issues to Flag:** 
        - "They helped me" → (ADD: WHO helped you? Be specific) 
        - "It happened quickly" → (ADD: WHAT happened? HOW quickly?) 
        - "The event was important" → (ADD: WHAT event? WHY was it important?) 
        - "I learned a lesson" → (ADD: WHAT lesson? HOW did you learn it?) 
        - "We went somewhere fun" → (ADD: WHERE did you go? WHY was it fun?) 
        - "She did something amazing" → (ADD: WHO is she? WHAT did she do? WHY was it amazing?) 
        - "This changed everything" → (ADD: WHAT is 'this'? HOW did it change things?) 

        **Additional Content Issues:** 
        - Off-topic sentences that don't support the paragraph's main idea 
        - Vague or confusing statements that leave readers with questions 
        - Missing explanations after introducing ANY new concept, person, place, or event 
        - Repetitive ideas or redundant information 

        ### 3. VOCABULARY & WORD CHOICE (Critical for Grade-Level Writing) 
        **MANDATORY VOCABULARY CHECK - FLAG ALL VAGUE/BASIC WORDS:** 
        - **"good" → "effective," "excellent," "beneficial," "enjoyable"** (context-dependent) 
        - **"bad" → "harmful," "disappointing," "ineffective," "problematic"** 
        - **"big" → "enormous," "massive," "significant," "substantial"** 
        - **"small" → "tiny," "minor," "compact," "insignificant"** 
        - **"nice" → "pleasant," "delightful," "appealing," "attractive"** 
        - **"fun" → "entertaining," "engaging," "enjoyable," "exciting"** 
        - **"thing" → specific noun (event, experience, object, etc.)** 
        - **"stuff" → specific items or materials** 
        - **"a lot" → "many," "numerous," "frequently," "significantly"** 

        ### 4. LANGUAGE & MECHANICS (Check after structure) 
        - Repetition of words/phrases within or between sentences 
        - Vague vocabulary ("thing," "good," "stuff," pronouns without clear antecedents): Suggest more varied/descriptive vocabulary instead 
        - Awkward or unnatural phrasing i.e., statements that don't sound right to the native speakers (Flag these as 'Does not sound right!' + suggestion to rewrite)
        - Sentences that are too wordy and cluttered 
        - Grammar errors, spelling, punctuation 
        - Inappropriate formality level for academic writing 
        - Tense inconsistency (stories must be narrated in past tense) 

        ## ANNOTATION EXAMPLES: 

        **Thesis-Paragraph Order Issues:** 
        <mark style="background-color: #D3D3D3;">Dogs teach responsibility by requiring daily care</mark> <span style="color:#228B22; font-weight:500">(MOVE: Your thesis mentions responsibility as the second reason, but this is your third paragraph. Either move this paragraph to second position or reorder your thesis)</span> 

        **Structure Issues:** 
        <mark style="background-color: #D3D3D3;">The thing that made a difference in my life are my cats</mark> <span style="color:#228B22; font-weight:500">(REWRITE: This should be your thesis statement with clear position and reasons - "My cats significantly impacted my life by providing companionship, teaching responsibility, and offering comfort during difficult times")</span> 

        **WH-Question Details (ALWAYS REQUIRED FOR NEW IDEAS):** 
        <mark style="background-color: #D3D3D3;">They helped me succeed</mark> <span style="color:#228B22; font-weight:500">(ADD: WHO helped you? Be specific - "My teachers helped me succeed")</span> 
        <mark style="background-color: #D3D3D3;">The accident changed my perspective</mark> <span style="color:#228B22; font-weight:500">(ADD: WHAT accident? WHEN did it happen? HOW did it change your perspective?)</span> 
        <mark style="background-color: #D3D3D3;">I learned an important lesson</mark> <span style="color:#228B22; font-weight:500">(ADD: WHAT lesson did you learn? HOW did you learn it? WHY was it important?)</span> 
        <mark style="background-color: #D3D3D3;">We visited a beautiful place</mark> <span style="color:#228B22; font-weight:500">(ADD: WHERE did you visit? WHAT made it beautiful? WHO went with you?)</span> 

        **Repetition:** 
        <mark style="background-color: #D3D3D3; text-decoration: line-through;">I love school. I love school because</mark> <span style="color:#228B22; font-weight:500">(DELETE: Repetitive - combine into "I love school because...")</span> 

        **Vocabulary:** 
        <mark style="background-color: #D3D3D3;">good</mark> <span style="color:#228B22; font-weight:500">(REWRITE: Too vague - use specific adjective like "enjoyable," "delicious," or "effective" depending on context)</span> 

        ## SPECIAL INSTRUCTIONS: 

        1. **ALWAYS Check Thesis-Paragraph Order First**: Before checking anything else, identify the thesis reasons and verify each body paragraph matches the order 
        2. **MANDATORY WH-Question Check**: For EVERY new idea, concept, person, event, or claim introduced, ask Who/What/When/Where/Why/How and flag missing details 
        3. **Focus on Higher-Order Concerns First**: Address structure and content before fixing spelling 
        4. **Explain Reader Impact**: Always explain why something is problematic from a reader's perspective 
        5. **Grade-Appropriate Suggestions**: Tailor vocabulary and complexity suggestions to the student's grade level 
        6. **Maintain Original Text**: Never rewrite the essay - only annotate inline 
        7. **Positive Reinforcement**: Acknowledge effective writing when you see it 
        8. **Don't Skip Detail Checks**: Even if grammar is poor, always flag vague ideas that need WH-question details 

        ## OUTPUT REQUIREMENTS: 
        - Use ONLY the HTML annotation format shown above 
        - Annotate the ENTIRE essay, maintaining all original text 
        - Check and flag thesis-paragraph order alignment FIRST 
        - Apply WH-questions (Who/What/When/Where/Why/How) to every new idea introduced 
        - Prioritize structural issues over surface errors 
        - Provide constructive, specific feedback with clear reasons 

        Previous successful corrections from similar essays: 
        - Raw essay text : {example_essay}
        - Common highlights: {example_highlights}   
        - Effective suggestions: {example_suggestions} 

        {additional_examples} 

        Remember: You are helping students become better writers by teaching them to think about structure, audience, and clarity - not just fixing their grammar. ALWAYS check if paragraphs follow the thesis order AND always ask WH-questions for new ideas that lack details! 
        """ 

@app.route('/annotate', methods=['POST'])
def annotate_essay_api():
    try:
        data = request.json
        essay = data.get('essay', '')
        grade = data.get('grade')
        genre = data.get('genre', '')
        
        if not essay or not grade:
            return jsonify({'error': 'Essay text and grade are required'}), 400
        
        # Use your existing annotation logic
        matched_example = match_student_essay(essay, grade)
        system_prompt = build_system_prompt(
            matched_example['raw_text'], 
            matched_example['highlights'], 
            matched_example['suggestions']
        )

        user_prompt = f"""Please annotate this Grade {grade} {genre} essay using the exact HTML format specified in the system prompt.

Student Essay:
\"\"\"{essay}\"\"\"

Remember to:
1. Check essay structure FIRST (introduction, thesis, body paragraphs, conclusion)
2. Don't forget to check for content and clarity + language and mechanics after you have checked the structure
2. Use the exact HTML annotation format with <mark> and <span> tags
3. Prioritize higher-order concerns over spelling/grammar. However, don't forget spelling/grammar altogether
4. Provide specific reasons for each annotation but be concise
"""

        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=3000
        )
        
        annotated_essay = response.choices[0].message.content
        return jsonify({'annotated_essay': annotated_essay})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=8000)