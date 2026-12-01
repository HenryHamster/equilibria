"""Check a strategy profile with OpenSpiel's own best response.

  python verify.py <solution.json[.gz]> [--cpp]

The file gives, for every information state of the game, the probability of each legal action. This script
loads the game in OpenSpiel, checks that the file covers every information state with a valid distribution,
and prints each player's gain from switching to a best response (OpenSpiel's nash_conv player improvements)
and each player's expected value. A Nash equilibrium has every gain equal to 0. Needs only open_spiel and numpy.
--cpp uses OpenSpiel's C++ best response (faster on the larger games).
"""
import sys, json, time, gzip
import numpy as np
import pyspiel
from open_spiel.python import policy as policy_lib
from open_spiel.python.algorithms import exploitability, expected_game_score

doc = json.load(gzip.open(sys.argv[1], "rt") if sys.argv[1].endswith(".gz") else open(sys.argv[1]))
name = doc["game"]
game = pyspiel.load_game_as_turn_based(name) if doc["load_as_turn_based"] else pyspiel.load_game(name)
pol = policy_lib.TabularPolicy(game)
arr = pol.action_probability_array
arr[:] = 0.0
missing = set(pol.state_lookup) - set(doc["policy"])
extra = set(doc["policy"]) - set(pol.state_lookup)
assert not missing and not extra, "file and game disagree: %d information states missing, %d unknown" % (len(missing), len(extra))
for key, row in doc["policy"].items():
    i = pol.state_lookup[key]
    for a, p in row:
        arr[i, a] = p
mask = pol.legal_actions_mask
assert (arr >= 0).all(), "negative probability"
assert (arr[mask == 0] == 0).all(), "probability on an illegal action"
row_err = float(np.abs(arr.sum(1) - 1.0).max())
assert row_err < 1e-12, "a row does not sum to 1 (largest error %.1e)" % row_err
t0 = time.time()
nc = exploitability.nash_conv(game, pol, return_only_nash_conv=False, use_cpp_br="--cpp" in sys.argv)
gains = [float(x) for x in nc.player_improvements]
values = [float(x) for x in expected_game_score.policy_value(game.new_initial_state(), [pol] * game.num_players())]
print(json.dumps({"game": name, "information_states": len(doc["policy"]), "largest_row_sum_error": row_err,
                  "gain_per_player": gains, "largest_gain": max(gains), "value_per_player": values,
                  "best_response_seconds": round(time.time() - t0, 1)}))
