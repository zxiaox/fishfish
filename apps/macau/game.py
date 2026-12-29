"""Macau desktop rules. A round costs the chosen stake only on a loss."""
from random import SystemRandom

flip = SystemRandom().getrandbits


def streak_stats(rows):
    """Return the trailing run length and the record for each coin face."""
    longest = [0, 0]
    previous = None
    current = 0
    for face, _ in rows:
        current = current + 1 if face == previous else 1
        longest[face] = max(longest[face], current)
        previous = face
    return current, longest


def play(state, count, stake, side, draw=flip):
    if stake < 1 or count not in (1, 10, 100):
        raise ValueError
    before = state['balance']
    done = 0
    while done < count and state['balance'] >= stake:
        face = draw(1)
        delta = stake if face == side else -stake
        state['rows'].append([face, delta])
        state['balance'] += delta
        done += 1
    return done, count, state['balance'] - before


def probability(rounds, length, either=False):
    # Adjacent matches are independent fair bits. A run of either face
    # needs length - 1 matches, starting with the second flip.
    if either:
        rounds -= 1
        length -= 1
    if rounds < length:
        return 0
    if not length:
        return 1
    first = 2 ** -length
    cumulative = [0.] * (length + 1)
    cumulative[length] = p = first
    for i in range(length + 1, rounds + 1):
        slot = i % len(cumulative)
        p += (1 - cumulative[slot]) * first / 2
        cumulative[slot] = p
    return min(1., p)


def simulate(rounds, length, target, pick, streak):
    if not 1 <= rounds <= 100000 or not 1 <= length <= 50:
        raise ValueError
    # Independent fair bits, represented as runs in a binary string.
    def sample():
        return format(flip(rounds), f'0{rounds}b')

    pattern = str(target) * length
    if streak:
        total = min(10000, 10000000 // rounds)
        patterns = ('0' * length, '1' * length) if target == 2 else (pattern,)
        hits = sum(any(p in bits for p in patterns) for bits in (sample() for _ in range(total)))
        return hits, total, probability(rounds, length, target == 2)
    bits = sample()
    bets = wins = 0
    for i in range(length, rounds):
        if bits.startswith(pattern, i - length):
            bets += 1
            wins += bits[i] == str(pick)
    return wins, bets, .5
