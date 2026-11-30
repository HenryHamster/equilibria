# Exact Nash equilibria for multiplayer OpenSpiel games

Nash equilibria of ten 3- to 6-player games, each with a largest best-response gain of at most 1e-9, checked with
OpenSpiel's own best response.

| File | Game | Info states | Largest gain |
| :--- | :--- | ---: | ---: |
| `kuhn_3p.json` | Kuhn, 3 players | 48 | 8.0e-10 |
| `kuhn_4p.json` | Kuhn, 4 players | 160 | 4.0e-10 |
| `kuhn_5p.json` | Kuhn, 5 players | 480 | 3.3e-10 |
| `kuhn_6p.json` | Kuhn, 6 players | 1,344 | 3.4e-11 |
| `leduc_3p.json` | Leduc, 3 players | 25,800 | 3.9e-10 |
| `leduc_3p_5ranks.json` | Leduc, 3 players, 5 ranks | 41,370 | 2.8e-10 |
| `leduc_3p_6ranks.json` | Leduc, 3 players, 6 ranks | 60,588 | 3.6e-10 |
| `goofspiel_3p_4cards.json` | Goofspiel, 3 players, 4 cards | 414 | 6.3e-10 |
| `goofspiel_3p_5cards.json` | Goofspiel, 3 players, 5 cards | 7,506 | 9.6e-10 |
| `goofspiel_4p_4cards.json` | Goofspiel, 4 players, 4 cards | 812 | 8.8e-10 |

Each file stores its exact OpenSpiel game string. Per-player gains and values are in `results.jsonl`.

## Format

```json
{"game": "leduc_poker(players=3)", "load_as_turn_based": false,
 "policy": {"<information-state string>": [[action, probability], ...]}}
```

Every information state is included. Probabilities are full double precision; rounding them raises the gain.

## Verify

```sh
pip install open_spiel numpy
python verify.py solutions/leduc_3p.json [--cpp]
```

Prints each player's gain and value.

## License

Data (`solutions/`, `results.jsonl`): CC BY 4.0, see `LICENSE-DATA`. Code (`verify.py`): MIT, see `LICENSE`.
