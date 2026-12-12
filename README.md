# Galton Board

An interactive Galton board simulation, written in Python, that runs entirely in the web browser. Balls fall through rows of pegs, bounce left or right at random, and pile up into a bell curve. The page compares what happens to what probability theory predicts, and it connects the same coin-flip idea to how stock prices are modeled.

**Live site:** https://rushenislaw.github.io/galton-board/

**Source code:** https://github.com/RUSHENISLAW/galton-board

## What is a Galton board?

A Galton board (also called a bean machine) was invented by Sir Francis Galton in the 1870s. Balls are dropped onto a triangle of pegs. At every peg a ball bounces either left or right, like a coin flip. After the last row the balls collect in bins.

Each ball's final bin depends only on how many times it went right. Very few paths lead to the far edges (a ball has to go the same way every time), while many different paths lead to the middle. So the middle bins fill up and the edges stay nearly empty, and the pile takes the shape of a bell curve.

For example, with 12 rows there is exactly 1 path into the far-right bin (right 12 times) but 924 different paths into the center bin (any 6 rights and 6 lefts).

## Features

### The board
- **Animated balls** fall from a funnel, hop from peg to peg, and stack up in bins.
- **Start, Pause and Reset** buttons control the animation.
- **Drop 1,000 instantly** runs 1,000 balls through the same coin-flip rules without animating them, so the histogram fills in at once. It can be clicked repeatedly.
- **Highlighted ball:** one ball at a time is drawn larger in purple and leaves a purple trail showing its exact left and right bounces. When it lands, its full path stays visible for about a second before the next ball is highlighted.
- **Bin counts** appear above each bar (shortened to "1.2k" style when the bins are narrow).
- **Gradient bars** shade from pale to deep color by height, so the shape of the curve stands out.

### Settings
| Control | Range | What it does |
|---|---|---|
| Rows | 5–20 | Number of peg rows. More rows means more bins and a smoother curve. Changing it resets the board. |
| Speed | 1–10 | How fast balls fall and how often new ones drop. |
| Bias | 10%–90% | The chance a ball bounces right at each peg. 50% gives a centered curve, while higher or lower values make it lean. Applies to newly dropped balls. |

### Comparing simulation to theory
- **Theoretical curve:** a dark line with dots over the histogram shows how many balls theory predicts for each bin. It updates with the Rows and Bias settings.
- **Live stats panel** above the board shows:
  - **Balls dropped**, with how many have landed and how many are still in the air
  - **Average bin**, next to its theoretical value
  - **Standard deviation**, next to its theoretical value

### Random walk panel: from pegs to prices
Below the board, a second chart treats each ball's bounces as a stock price moving over time.
- 20 sample price paths start at $100. Each bounce right multiplies the price by 1.04 (a tick up) and each bounce left divides it by 1.04 (a tick down).
- Shaded bands show where theory says paths should fall (within 1 and 2 standard deviations), and a dark center line shows the typical path.
- The Rows setting controls the number of steps, and the Bias setting acts like drift: above 50%, prices tend to rise.
- **New paths** draws a fresh set of 20.
- A short explanation connects this to the binomial option-pricing model and Black–Scholes, with a caveat about where real markets differ.

Because up-then-down returns to the same price as down-then-up, every path moves along the same diamond-shaped lattice. That lattice is the "binomial tree" used in option pricing, and the price where a path ends lines up with the bin a ball would land in.

### Sound and appearance
- **Peg sounds:** balls make a soft click on pegs (at slightly varied pitches) and a low thunk when they land. Clicks are capped at about 20 per second so many balls at once don't become a buzz. A **Sound: On / Off** button mutes it. Sound starts when Start is pressed, because browsers only allow audio after a click.
- **Dark mode:** a button in the top-right switches the page and both charts to a dark color scheme. The choice is saved in the browser. On a first visit, the page follows the computer's light or dark setting.

## The math

Let **n** be the number of rows and **p** the chance of bouncing right at each peg (the Bias setting). A ball's bin number **k** is how many times it went right, from 0 (far left) to n (far right).

**Bin probabilities (binomial distribution):**

P(bin k) = C(n, k) · p^k · (1 − p)^(n − k)

where C(n, k) is the number of ways to choose which k of the n bounces go right. The theory curve is this probability multiplied by the number of balls that have landed.

**Average bin and spread:**

- Theoretical average bin = n · p
- Theoretical standard deviation = √(n · p · (1 − p))

With 12 rows at 50%, the average is 6 (the middle bin) and the standard deviation is about 1.73 bins.

**Why a bell curve?** Each ball's bin is a sum of many small, independent left-or-right steps. The central limit theorem says sums like this tend toward a normal (bell-shaped) distribution as the number of steps grows. That is why the curve looks smoother with 20 rows than with 5.

**Random walk bands:** after t steps, a path's price is $100 × 1.04^(ups − downs). On a log scale the center is t · (2p − 1) · ln(1.04) and the spread is 2 · ln(1.04) · √(t · p · (1 − p)). The bands are that center plus or minus 1 and 2 spreads, converted back to dollars.

### Caveats
- With only a few dozen balls, bars bounce noticeably above and below the theory line. That is ordinary randomness, and it shrinks as more balls land.
- The theory values assume every landed ball used the current Rows and Bias. After changing Bias mid-run, press Reset for a fair comparison.
- The random-walk bands are labeled by standard deviation rather than "68% / 95%". With only 12 discrete steps those textbook percentages are only approximate (in testing, about 61% of paths ended inside the inner band).
- Real stock prices are not fair coin flips: they jump on news, volatile periods cluster together, and extreme moves happen more often than this model predicts.

## How it works (technology)

- **Python in the browser:** the simulation and all drawing are written in Python and run in the visitor's browser using [PyScript](https://pyscript.net/) (version 2025.10.3), which loads a full Python interpreter (Pyodide) into the page. There is no server; the site is a set of static files.
- **HTML canvas:** Python draws the board, balls, histogram, theory curve and random-walk chart on two `<canvas>` elements through the browser's canvas API. The display is scaled for sharp rendering on high-resolution screens.
- **Animation:** Python schedules each frame with the browser's `requestAnimationFrame`, so the animation runs at the screen's refresh rate.
- **Sound:** short tones are generated on the fly with the browser's Web Audio API. No audio files are used.
- **Styling:** plain CSS with color variables for the light and dark themes.
- **Hosting:** GitHub Pages serves the files straight from the `main` branch.

The first visit takes a few seconds while Python loads (the page shows "Loading Python…"). After that it runs smoothly.

## Project structure

| File | Purpose |
|---|---|
| `index.html` | Page layout: header, buttons, sliders, stats panel, the two canvases and the explanation text. Loads PyScript and runs `main.py`. |
| `main.py` | Browser side: drawing on the canvases, the animation loop, button and slider handlers, stats, sound, themes and the random-walk chart. |
| `galton.py` | The simulation itself in plain Python: the `Ball` and `GaltonBoard` classes, ball movement, binomial probabilities, theoretical mean and standard deviation, instant drops and random-walk paths. It has no browser code, so it can be run and tested with ordinary Python. |
| `pyscript.toml` | PyScript settings. Tells PyScript to load `galton.py` alongside `main.py`. |
| `style.css` | Page styling for both light and dark themes. |
| `PROMPTS.md` | Every prompt given to the AI while building the project, in order, with a note of what each one changed. |
| `README.md` | This file. |

## Running it locally

PyScript has to load `galton.py` from the same site, and browsers block that when a page is opened directly from disk. So run a small local web server instead of double-clicking `index.html`:

```
git clone https://github.com/RUSHENISLAW/galton-board.git
cd galton-board
python -m http.server 8000
```

Then open http://localhost:8000 in a browser. An internet connection is needed the first time, to download PyScript.

To try the simulation logic without a browser:

```
python -c "from galton import GaltonBoard; b = GaltonBoard(rows=12); b.drop_instantly(10000); print(b.bins, b.sample_mean(), b.theory_mean())"
```

## How this project was built

This was a "vibe coding" class project: the code was written by an AI assistant (Claude) from plain-English prompts, with each change saved as its own git commit and pushed to GitHub.

1. An initial prompt built the first working board.
2. Ten follow-up prompts each added one feature: the Rows and Speed sliders, the Bias slider, the theory curve, live stats, instant drops, the highlighted ball trail, the random walk panel, bin counts with gradient colors, peg sounds and dark mode.
3. A final prompt wrote this README.

The full list of prompts is in [`PROMPTS.md`](PROMPTS.md), and the commit history on GitHub shows each version.
