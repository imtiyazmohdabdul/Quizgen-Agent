from flask import Flask, render_template, request, session, redirect, url_for
from quiz_crew import generate_quiz_questions
import json
import re

app = Flask(__name__)
app.secret_key = 'quiz_generator_secret_key'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        topic = request.form.get('topic')
        if topic:
            try:
                # Call Agent
                print(f"Generating quiz for {topic}...")
                raw_result = generate_quiz_questions(topic)
                
                # Improved JSON extraction
                text_result = str(raw_result)
                match = re.search(r'```json\s*(.*?)\s*```', text_result, re.DOTALL)
                if match:
                    json_str = match.group(1)
                else:
                    # Try to find array brackets if no code blocks
                    match = re.search(r'\[.*\]', text_result, re.DOTALL)
                    json_str = match.group(0) if match else text_result

                questions = json.loads(json_str)
                session['questions'] = questions
                session['topic'] = topic
                return redirect(url_for('quiz'))
            except Exception as e:
                print(f"Error: {e}")
                return render_template('index.html', error="Failed to generate quiz. Please try again.")
    return render_template('index.html')

@app.route('/quiz')
def quiz():
    questions = session.get('questions')
    topic = session.get('topic')
    if not questions:
        return redirect(url_for('index'))
    return render_template('quiz.html', questions=questions, topic=topic)

@app.route('/submit', methods=['POST'])
def submit():
    questions = session.get('questions')
    if not questions:
        return redirect(url_for('index'))
    
    score = 0
    feedback = []
    
    for q in questions:
        qid = str(q.get('id', questions.index(q))) # Fallback if ID missing
        user_ans = request.form.get(f'q_{qid}')
        correct = q.get('correct_option')
        
        is_correct = (user_ans == correct)
        if is_correct:
            score += 1
            
        feedback.append({
            'question': q['question'],
            'options': q['options'],
            'user_answer': user_ans,
            'correct_answer': correct,
            'is_correct': is_correct
        })
        
    return render_template('result.html', score=score, total=len(questions), feedback=feedback)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
