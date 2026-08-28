"""Paper §4.4.1 fixed-round DE: mutate A + F(B-C), crossover, bound, select."""
import random

def solve(objective, bounds, rounds, population_size, mutation=0.8, crossover=0.7, seed=20260315):
    rng = random.Random(seed)
    pop = [[rng.uniform(low, high) for low, high in bounds] for _ in range(population_size)]
    scores = [objective(x) for x in pop]
    for _ in range(rounds):
        for i, target in enumerate(pop):
            a, b, c = rng.sample([x for j, x in enumerate(pop) if j != i], 3)
            trial = [min(high, max(low, (a[d] + mutation*(b[d]-c[d])) if rng.random() < crossover else target[d])) for d, (low, high) in enumerate(bounds)]
            score = objective(trial)
            if score < scores[i]: pop[i], scores[i] = trial, score
    best = min(range(len(pop)), key=lambda i: scores[i])
    return pop[best], scores[best]
