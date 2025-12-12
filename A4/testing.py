# Ben Barinotto
# 12/3/25

# This one won't be as detailed with the record keeping and will just keep track of what I do as I go through the testing process.

# Testing webapp.py with the current code ChatGPT gave me to get an idea of what it looks like without any other data in any of the toher folders
# Ok just tried running the code and nothing popped up on the page. Just shows the path of 127...etc.

# ChatGPT confirmed that bc there was no data in my templates folder (index.html, base, etc) nothing was sent and rececived.
# So I went ahead and let Copilot give me a draft of its own to verify and sure enough it worked just fine with the basic html files it created.

# Now that I've created login page, I wasn't able to logout or know if I was really logged in.
#I also could still see the same stats if I was logged out or not.
# I created a sign up page but it still shows the show stats regardless of the account that I'm signed in on.
# Now I've made it wehere you can only take the quiz, log progress, and view stats if you're logged in.

# I tested that logs don't appear globally and will only show you your personal stats.
# I have some issues on my stats.html where is says it's expecting a css property value but the page still loads fine for the visual graph
# Will need to look into that later.
