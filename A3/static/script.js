// Had to get AI to get this started for me
// The results page would endlessly loop so I had to ask a friend to help me fix it by adding the quiz container.
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('quiz-container')) {
        loadQuestion();
    }
});

async function loadQuestion() {
    try {
        const response = await fetch('/get_question');
        const data = await response.json();
        
        if (data.completed) {
            window.location.href = '/results';
            return;
        }
        
        // update textual progress and visual fill
        const progressText = document.getElementById('progress-text');
        if (progressText) {
            progressText.textContent = `Question ${data.question_number} of ${data.total_questions}`;
        }

        // compute percent complete and update progress-fill
        const total = data.total_questions || 1;
        const num = data.question_number || 0;
        const percent = Math.round((num / total) * 100);
        const progressFill = document.getElementById('progress-fill');
        const progressBar = document.querySelector('.progress-bar');
        if (progressFill) progressFill.style.width = percent + '%';
        if (progressBar) progressBar.setAttribute('aria-valuenow', percent);
        
        document.getElementById('question').textContent = data.question;
        
        const optionsContainer = document.getElementById('options');
        optionsContainer.innerHTML = '';
        
        data.options.forEach(option => {
            const button = document.createElement('button');
            button.className = 'option';
            button.textContent = option;
            button.onclick = () => submitAnswer(option);
            optionsContainer.appendChild(button);
        });
        
        
        const feedback = document.getElementById('feedback');
        feedback.className = 'hidden';
        feedback.innerHTML = '';
    } catch (error) {
        console.error('Error loading question:', error);
    }
}

async function submitAnswer(answer) {
    try {
        const response = await fetch('/submit_answer', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ answer: answer })
        });
        
        const data = await response.json();
        const feedback = document.getElementById('feedback');
        
        
        feedback.innerHTML = `
            <div class="feedback-result ${data.correct ? 'correct' : 'incorrect'}">
                ${data.correct ? '✅ Correct!' : `❌ Incorrect. The correct answer was: ${data.correct_answer}`}
            </div>
            <div class="explanation">
                <h4>📝 Explanation:</h4>
                <p>${data.explanation}</p>
            </div>
            <div class="time-taken">
                ⏱️ Time taken: ${data.time_taken.toFixed(2)} seconds
            </div>
        `;
        
        feedback.className = 'feedback-container';
        
        
        document.querySelectorAll('.option').forEach(button => {
            button.disabled = true;
        });
        
        
        setTimeout(loadQuestion, 3500); 
    } catch (error) {
        console.error('Error submitting answer:', error);
    }
}