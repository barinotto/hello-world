from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import json
import random
from datetime import timedelta
import time

app = Flask(__name__)
app.secret_key = '1234' 
app.permanent_session_lifetime = timedelta(minutes=30)

def load_questions():
    with open('data/questions.json', 'r') as file:
        return json.load(file)

@app.route('/')
def index():
    questions = load_questions()
    categories = list(questions.keys())
    return render_template('category.html', categories=categories)

@app.before_request
def make_session_permanent():
    session.permanent = True
    app.permanent_session_lifetime = timedelta(minutes=30)

def initialize_session():
    """Initialize all required session variables"""
    session['question_order'] = []
    session['current_question'] = 0
    session['score'] = 0
    session['bonus_points'] = 0
    session['correct_answers'] = []
    session['total_time'] = 0
    session['start_time'] = time.time()

@app.route('/start_quiz', methods=['POST'])
def start_quiz():
    try:
        category = request.form.get('category')
        questions = load_questions()
        
        if category not in questions:
            flash('Invalid category selected. Please try again.')
            return redirect('/')
            
        session.clear()
        initialize_session()

        category_questions = questions[category]
        question_items = list(category_questions.items())
        random.shuffle(question_items)

        # Store only the shuffled order (question keys) and the category in session
        session['question_order'] = [q[0] for q in question_items]
        session['category'] = category

        return render_template('quiz.html')
        
    except Exception as e:
        print(f"Error starting quiz: {e}")
        flash('Error starting quiz. Please try again.')
        return redirect('/')

@app.route('/get_question')
def get_question():
    if 'question_order' not in session or not session['question_order']:
        return jsonify({'error': 'No quiz in progress', 'completed': True}), 400

    current = session.get('current_question', 0)
    if current >= len(session['question_order']):
        return jsonify({'completed': True})
    # Load question data from storage using the saved order + category
    questions = load_questions()
    category = session.get('category')
    qkey = session['question_order'][current]
    qdata = questions[category][qkey]

    options = random.sample(qdata['options'], len(qdata['options']))

    return jsonify({
        'question': qkey,
        'options': options,
        'question_number': current + 1,
        'total_questions': len(session['question_order'])
    })

@app.route('/submit_answer', methods=['POST'])
def submit_answer():
    data = request.json
    current = session['current_question']
    # retrieve the canonical question from the data file
    questions = load_questions()
    category = session.get('category')
    qkey = session['question_order'][current]
    question = {
        'question': qkey,
        'options': questions[category][qkey]['options'],
        'correct': questions[category][qkey]['correct'],
        'explanation': questions[category][qkey].get('explanation', '')
    }
    
    time_taken = time.time() - session['start_time']
    session['total_time'] += time_taken
    session['start_time'] = time.time()
    
    is_correct = data['answer'] == question['correct']
    
    if is_correct:
        session['score'] = session.get('score', 0) + 1
        session['correct_answers'].append(question['question'])
        
        if time_taken < 15:
            bonus = int((15 - time_taken) / 3)
            session['bonus_points'] = session.get('bonus_points', 0) + bonus
    
    session['current_question'] += 1
    
    return jsonify({
        'correct': is_correct,
        'correct_answer': question['correct'],
        'explanation': question['explanation'],
        'time_taken': round(time_taken, 2),
        'score': session['score'],
        'bonus_points': session['bonus_points']
    })

@app.route('/results')
def results():
    try:
        if 'question_order' not in session or not session['question_order']:
            flash('Quiz session expired. Please start a new quiz.')
            return redirect('/')
        
        return render_template('results.html',
                     score=session.get('score', 0),
                     bonus_points=session.get('bonus_points', 0),
                     total_score=session.get('score', 0) + session.get('bonus_points', 0),
                     total_questions=len(session.get('question_order', [])),
                     total_time=round(session.get('total_time', 0), 2),
                     correct_answers=session.get('correct_answers', []))
                             
    except Exception as e:
        print(f"Error in results route: {e}")
        flash('Something went wrong. Please try again.')
        return redirect('/')

@app.route('/reset')
def reset():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
#TESTING: I tested the code by running it and then going to the website and starting the quiz. I answered the questions and then went to the results page. I also went to the review page to see the questions I got wrong. I also tested the reset button to see if it would clear the session. For a while it kept not opening the review page but I had a friend test it from their end by running the code on a seperate laptop and it worked for them.