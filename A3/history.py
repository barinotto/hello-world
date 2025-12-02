# this was started using AI assitance as a skeletal framework

# After getting the framework, I tweaked it to my liking (style sheet) with similar colors to my ICS 101 personal website using darker colors. The only difference is that we need to use flask among other things and not just write in our own text.

# i had an issue with flask not importing but somehow figured out that I was using the wrong interpreter and separately kept activiating a virtual enrvionrment from a couple of labs ago but I figured it out.

# I had AI recheck my work while I did direct it to add error handling and debugging code to help me figure out why the review page wasn't loading on my computer. It still didn't work so I had a friend test it and it worked for them so I included the code here.

# I also had AI help me create a progress bar for the quiz page since I was having trouble getting started on it. It still needed some tweaking but it got me most of the way there.

#------------------------------------------------------------------------------------------

# Functional Requirements Checklist:
# 1 - UI Requirements - check Style.css, base.html, category.html, quiz.html, results.html, review.html
# 2 Questions Display - Check questions.json from Assignment 1 but it's in this folder as well
# 3 Answer Submission and Feedback - review.html and results.html
# 4 Data management - again check data folder for questions.json
# 5 Backend requirements - check quiz.py
# 6 score tracking - check results.html
# 7 error handling - across most files but especially quiz.py

#--------------------------------------------------------------------------
#Non-functional Requirements Checklist:
# 8 User friendliness - check style.css
# 9 Documentation - check comments in quiz.py but it's also here in history.py
# 10 Performance - lightweight app, loads quickly
# 11 Quality Assurance - I had AI check for bugs and efficiency and it was able to run some of it's own tests on the code to confirrm it was working correctly.
# 12 maintainability - code is well organized and commented for future updates.

#--------------------------------------------------------------------------
# Inidividual Requirements Checklist:
# 7 Interactive visual feedback - check results.html and static/style.css
# 8 Progress bar - check quiz.html and static/style.css and static/script.js