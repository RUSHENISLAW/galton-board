import math
import random


class Ball:
    def __init__(self, rows, p_right, rng):
        self.choices = [1 if rng.random() < p_right else 0 for _ in range(rows)]
        self.phase = -1
        self.t = 0.0

    @property
    def bin(self):
        return sum(self.choices)

    def column(self, phase):
        return sum(self.choices[:max(phase, 0)])


class GaltonBoard:
    def __init__(self, rows=12, p_right=0.5, seed=None):
        self.rows = rows
        self.p_right = p_right
        self.rng = random.Random(seed)
        self.reset()

    def reset(self):
        self.bins = [0] * (self.rows + 1)
        self.balls = []
        self.dropped = 0
        self.peg_hits = 0

    @property
    def landed(self):
        return sum(self.bins)

    def binomial_probabilities(self):
        n, p = self.rows, self.p_right
        return [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]

    def expected_counts(self):
        total = self.landed
        return [total * prob for prob in self.binomial_probabilities()]

    def sample_mean(self):
        if self.landed == 0:
            return None
        return sum(k * c for k, c in enumerate(self.bins)) / self.landed

    def sample_sd(self):
        mean = self.sample_mean()
        if mean is None:
            return None
        return math.sqrt(sum((k - mean) ** 2 * c for k, c in enumerate(self.bins)) / self.landed)

    def theory_mean(self):
        return self.rows * self.p_right

    def theory_sd(self):
        return math.sqrt(self.rows * self.p_right * (1 - self.p_right))

    def walk_paths(self, count, start=100.0, up=1.04):
        paths = []
        for _ in range(count):
            price = start
            path = [price]
            for _ in range(self.rows):
                price = price * up if self.rng.random() < self.p_right else price / up
                path.append(price)
            paths.append(path)
        return paths

    def walk_band(self, t, z, start=100.0, up=1.04):
        log_up = math.log(up)
        p = self.p_right
        center = t * (2 * p - 1) * log_up
        spread = 2 * log_up * math.sqrt(t * p * (1 - p))
        return start * math.exp(center + z * spread)

    def drop_instantly(self, count):
        for _ in range(count):
            k = sum(1 for _ in range(self.rows) if self.rng.random() < self.p_right)
            self.bins[k] += 1
        self.dropped += count

    def spawn(self):
        ball = Ball(self.rows, self.p_right, self.rng)
        self.balls.append(ball)
        self.dropped += 1
        return ball

    def update(self, dt):
        finished = []
        for ball in self.balls:
            ball.t += dt
            while ball.t >= 1.0 and ball.phase <= self.rows:
                ball.t -= 1.0
                ball.phase += 1
                if ball.phase < self.rows:
                    self.peg_hits += 1
            if ball.phase > self.rows:
                finished.append(ball)
        for ball in finished:
            self.balls.remove(ball)
            self.bins[ball.bin] += 1
        return finished
