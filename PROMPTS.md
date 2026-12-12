# Prompts Given to the AI

AI tool: Claude

Every message I sent the AI for this project is listed below in order, word for word. Each project prompt is followed by a short note on what changed.

## Planning (before any code)

1. *[Pasted the assignment instructions]*
2. *[Pasted the assignment instructions again, together with the project ideas spreadsheet]*

## Project prompts

### Prompt 1: Initial build

> use python and begin

Change made: Built the first version. It is a single-page "Galton Board" website where balls drop through 12 rows of pegs, bounce left or right with a 50% chance at each peg, and collect in bins at the bottom to form a histogram, with Start, Pause and Reset buttons. It is written in Python and runs in the browser with PyScript, so it can be hosted on GitHub Pages.

### Prompt 2: Rows and speed sliders

> ok lets do that and will you record it says for step 11 for all the prompts that were fed to the AI and the markdown file? I want to make sure we get all 10 steps odne

Change made: Added a Rows slider (5–20), which rebuilds the board with that many rows of pegs, and a Speed slider (1–10), which controls how fast balls fall and how often new ones drop. Pegs and balls now resize to fit the number of rows.

### Prompt 3: Bias slider

> add a bias slider that changes the left/right probability so the curve can lean to one side

Change made: Added a Bias slider (10%–90%) that sets the chance a ball bounces right at each peg. At 50% the bell curve is centered. Higher values shift it right and lower values shift it left. The change applies to newly dropped balls, so pressing Reset shows a clean leaning curve.

### Prompt 4: Theoretical binomial curve

> draw the theoretical binomial curve on top of the bins so i can compare the simulation to theory\

Change made: Added a dark line over the histogram showing how many balls theory predicts for each bin. It uses the binomial formula C(n, k) · p^k · (1 − p)^(n − k), multiplied by the number of balls that have landed, so it updates with the Rows and Bias sliders. Added a legend labeling the simulation bars and the theory line.

### Prompt 5: Live stats

> add live stats: balls dropped, the average bin, and the SD, each shown next to its theoretical value

Change made: Added a stats panel above the board that updates as balls land. It shows the number of balls dropped (with how many have landed and how many are still in the air), the average bin next to its theoretical value n·p, and the standard deviation next to its theoretical value √(n·p·(1 − p)). The theory values update when the Rows or Bias slider moves.

### Checking the curve (no code change)

> wait can you check if the theorical binomial curve is there im not sure if it is

Result: The theory curve code was in the project and already pushed. GitHub Pages takes a minute or two to update and the browser was showing a cached copy, so a hard refresh (Ctrl+Shift+R) shows it.

### Checking the stats (no code change)

> can you check dont think it worked the previous one

Result: The stats change had been committed and pushed. The site was showing a cached copy, so a hard refresh (Ctrl+Shift+R) after a couple of minutes shows it.

### Prompt 6: Drop 1,000 instantly

> add a 'drop 1000 instantly' button that skips the animation

Change made: Added a "Drop 1,000 instantly" button. It runs 1,000 balls through the same coin-flip rules without animating them, so the histogram, theory curve and stats update immediately. It works while the animation is running or paused, and can be clicked repeatedly.

### Prompt 7: Highlighted ball with a trail

> highlight one ball's path in a different color, leaving a trail.

Change made: One ball at a time is now drawn larger in purple and leaves a purple trail showing each left or right bounce on its way down. When it lands, its full path stays on screen for about a second, then the next new ball becomes the highlighted one. Added it to the legend. Reset and changing the number of rows clear the trail.

### Prompt 8: Random walk fan chart

> Add a Random Walk panel that treats each left/right step as a down/up price move. Plot 20 sample price paths as a fan chart, with a short explanation of how this relates to stock price models.

Change made: Added a "Random Walk: From Pegs to Prices" panel under the board. Each of 20 sample paths is one pretend ball: a bounce right multiplies the price by 1.04 and a bounce left divides it by 1.04, starting at $100. Shaded bands show where theory says paths should fall (within 1 and 2 standard deviations), and a dark line shows the center path. The chart follows the Rows and Bias sliders (bias acts like drift), and a "New paths" button draws a fresh set. A short explanation connects it to the binomial option-pricing model and Black–Scholes, with a caveat about where real prices differ.

### Prompt 9: Bin counts and gradient colors

> Show the count above each bin and color the bins on a gradient by height

Change made: Each bin now shows how many balls it holds just above its bar (shortened to "1.2k" style when bins are narrow). Bars are colored on a gradient from pale blue for the shortest to deep navy for the tallest, so the shape of the curve stands out. The legend swatch shows the gradient.

### Prompt 10: Peg click sounds

> i dont want to do that lets do another thing

The AI then offered four options (dark mode, PNG/CSV export, a prediction game, peg sounds), and I picked:

> Peg click sounds

Change made: Balls now make a soft click when they hit pegs, at slightly varied pitches, and a low thunk when they land in a bin. Clicks are capped at about 20 per second so many balls at once still sound pleasant rather than like a buzz. Sound starts when Start is pressed, since browsers only allow audio after a click. A "Sound: On / Off" button mutes and unmutes it.

### Prompt 11: Dark mode toggle

> dark mode toggle

Change made: Added a "Dark mode / Light mode" button in the top-right corner. It switches the page and both canvases (the board and the random walk chart) to a dark color scheme, with brighter bars, pegs and lines so everything stays readable. The choice is saved in the browser and remembered on the next visit. On a first visit, the page follows the computer's own light or dark setting.

### Prompt 12: README

> Write a README.md that fully describes the project.

Change made: Added README.md. It covers what a Galton board is, every feature and control, the math behind the theory curve, stats and random-walk bands (with caveats), the technology (Python running in the browser with PyScript), what each file does, how to run it locally, and how the project was built with AI prompts.

## Setup help (no code changes)

These messages were about creating the GitHub repo, unzipping the project and pushing with Git Bash. They did not change the code.

- > can you look at my google chrome i tried creating empty pubic repo
- > taje a screenshot and look for me please
- > how to To push the first version, unzip `galton-board.zip`, then open Git Bash inside the folder that contains `index.html` and `main.py`, and run:
- > i dont see a galton-board.zip
- > can you look at my galton board zip and find git bash
- > authentication succeeded
- > do i need to for the project am i done? Should I email professor?
