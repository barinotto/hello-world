# Ben Barinotto
# 12/3/2025

# This file is to keep record of the things I do while I work on this project.
# Recording what decisions I make and why. As well as point out when I used AI assistance.

#-----------------------------------------------------------------------------------------------
# 12/3/2025

# Created my A4 project folder and files.
# I used ChatGPT to help me get the basic structure of my Flask app set up/folder set up.
# Now I'm going through the app.py it drafted to see if all elements I want are incorporated and taking away anything I don't understand
# or find anything extra as we know AI likes to do.

# Not a fan of what Copilot gave me so I switched to ChaGPT for a different draft and I like it more so I will be building off that.
# Making the tweaks to my preferred look while also making sure that I understand everything going on.

#-----------------------------------------------------------------------------------------------
# 12/8/2025 - Base/Login html page

# I decided to add a login page because realistically people would want to log their own progress privately.
# I also added a signup page to create an account and a logout route to log out and it shows which account is logged in.
# Currently tweaking the base.html in order for the quiz, log progress, and stats pages to only be accessible when logged in.
# I changed the base.html page to look a bit nicer with the buttons and everything. More Apple-esque. Full credit to ChatGPT adding that style.
# Made some edits on the appearance overall.

# I am moving on my quiz.html page and working on tweaking the questions to be a bit better suited for my challenge recommendation app.
# I want a range of 7-10 questions to get a better idea of what challenge to recommend and space them out nicely on different pages to not overwhelm the user.
# I have also separated logs by user so that each user only sees their own logs and stats.
# Added tweaks to the stats page to give a cleaner look at the stats and correct logic based on the challenge recommended.
# I added a graph to show the completion rate per challenge type.

#-----------------------------------------------------------------------------------------------
# 12/14/2025 - Admin page added

# I am now working on adding a separate admin page where I can view all stats from within the webpage and not just in the csv files.
# There is a lot of trouble as I'm getting this admin page up and running. It wasn't fully working. The issues I was running into was
# pulling up the correct page. It would also think it's a non-admin + admin page by giving me the option to take the quiz and log progress.
# I finally got it to where it recognizes it's an admin page and removes those options.
# Now I'm making it look different from the regular user page so that it reminds. me that I'm in admin mode.
# I am making small tweaks to the regular loginp page to utilize the full screen and make it look a bit better.
# I am agin using Google Gemini now and it has given me a lot of good structure and has been a good use of cross checking error codes.
# I am having a LOT of trouble trying to new idea of automatically having users prompted to log progress or view stats when they login instead of always showing
# the quiz if they have already taken it. It's ver frustrating as I feel like I'm close but not quite there.

#-----------------------------------------------------------------------------------------------
#12/15/2025 - Tweaks and stuff

# i just went through webapp.py to make sure I understood everything that has been included from AI assistance and added my own comments to show that understanding.
# i also removed some stats from admin that I felt were "useless" like seeing the first 10 logs of all time bc that would never change.
# I just went through all htmls and cleaned it up. I did have quite a few roadblocks but I made it through.
# I think this is a good stopping point as now I'm reviewing everything (code and website usage) to make sure everythin is good to then do my demo
# 
