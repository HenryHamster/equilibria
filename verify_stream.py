"""Check a solution file with a streaming best response (open_spiel + numpy only), for games too large for
OpenSpiel's nash_conv, which keeps every history in memory.

  python verify_stream.py <solution.json[.gz]>

One depth-first walk of the OpenSpiel game tree, keeping only the current path.  For every player i and every
(information state, action) of i, it adds up chance * (the other players' probabilities) * payoff of i over the end
states where that pair is i's last decision.  A backward pass over i's information states then takes the best action
at each one; the result minus i's value under the profile is i's gain from switching to a best response, as in
nash_conv.  Memory grows with the number of information states, not with the size of the tree.
"""
import sys, json, time, gzip
import numpy as np
import pyspiel

t0 = time.time()
d = json.load(gzip.open(sys.argv[1], "rt") if sys.argv[1].endswith(".gz") else open(sys.argv[1]))
game = pyspiel.load_game_as_turn_based(d["game"]) if d.get("load_as_turn_based") else pyspiel.load_game(d["game"])
P = game.num_players()
pol = {k: dict((int(a), float(p)) for a, p in v) for k, v in d["policy"].items()}

ent = [dict() for _ in range(P)]      # (info state, action) -> entry index, per player
info = [dict() for _ in range(P)]     # info state -> (parent entry or -1, own depth, [(action, entry)])
q = [[] for _ in range(P)]            # per entry: sum of reach of the others * payoff, end states where it is last
top = [0.0] * P                       # end states where the player never moved
value = [0.0] * P
seen = 0
row_err = 0.0

stack = [(game.new_initial_state(), 1.0, (1.0,) * P, (-1,) * P, (0,) * P)]
while stack:
    s, c, pi, last, dep = stack.pop()
    if s.is_terminal():
        seen += 1
        u = s.returns()
        for i in range(P):
            r = c
            for j in range(P):
                if j != i:
                    r *= pi[j]
            if r == 0.0:
                continue
            if last[i] < 0:
                top[i] += r * u[i]
            else:
                q[i][last[i]] += r * u[i]
            value[i] += r * pi[i] * u[i]
        continue
    if s.is_chance_node():
        for a, pa in s.chance_outcomes():
            if pa > 0:
                stack.append((s.child(a), c * pa, pi, last, dep))
        continue
    p = s.current_player()
    k = s.information_state_string(p)
    la = s.legal_actions()
    row = info[p].get(k)
    if row is None:
        if k not in pol:
            raise SystemExit("information state missing from the solution: %r" % k)
        acts = []
        for a in la:
            ent[p][(k, a)] = len(q[p]); q[p].append(0.0); acts.append((a, ent[p][(k, a)]))
        row = (last[p], dep[p], acts); info[p][k] = row
        pr = pol[k]
        if set(pr) - set(la) or min(pr.values()) < 0:
            raise SystemExit("probability on an illegal action or negative at %r" % k)
        row_err = max(row_err, abs(sum(pr.values()) - 1.0))
    elif row[0] != last[p]:
        raise SystemExit("no perfect recall at %r" % k)
    pr = pol[k]
    for a, e in row[2]:
        pi2 = pi[:p] + (pi[p] * pr.get(a, 0.0),) + pi[p + 1:]
        stack.append((s.child(a), c, pi2, last[:p] + (e,) + last[p + 1:], dep[:p] + (dep[p] + 1,) + dep[p + 1:]))

gain = []
for i in range(P):
    qq = np.array(q[i])
    child = np.zeros(len(qq))                         # best-response value of the info states after each entry
    best = top[i]
    for k, (parent, dd, acts) in sorted(info[i].items(), key=lambda x: -x[1][1]):
        m = max(qq[e] + child[e] for a, e in acts)
        if parent < 0:
            best += m
        else:
            child[parent] += m
    gain.append(best - value[i])

if len(pol) != sum(len(x) for x in info):
    raise SystemExit("solution has %d information states, the game reaches %d" % (len(pol), sum(len(x) for x in info)))
print(json.dumps({"game": d["game"], "information_states": len(pol), "largest_row_sum_error": row_err,
                  "gain_per_player": gain, "largest_gain": max(gain), "value_per_player": value,
                  "end_states": seen, "seconds": round(time.time() - t0, 1), "check": "streaming best response"}))
