# Exact Nash equilibria for 3-player Leduc poker and more

Writeup: [Perfect solutions for 3-p Leduc Poker (and more)](https://henryhamster.github.io/writing/solver)

Nash equilibria of sixteen 3- to 7-player games, each with a largest best-response gain of at most 1e-9, checked
against a best response on the original OpenSpiel game.

| File | Game | Info states | Largest gain |
| :--- | :--- | ---: | ---: |
| `kuhn_3p.json` | Kuhn, 3 players | 48 | 8.0e-10 |
| `kuhn_4p.json` | Kuhn, 4 players | 160 | 4.0e-10 |
| `kuhn_5p.json` | Kuhn, 5 players | 480 | 3.3e-10 |
| `kuhn_6p.json` | Kuhn, 6 players | 1,344 | 3.4e-11 |
| `kuhn_7p.json` | Kuhn, 7 players | 3,584 | 4.3e-10 * |
| `leduc_3p.json` | Leduc, 3 players | 25,800 | 3.9e-10 |
| `leduc_3p_5ranks.json` | Leduc, 3 players, 5 ranks | 41,370 | 2.8e-10 |
| `leduc_3p_6ranks.json` | Leduc, 3 players, 6 ranks | 60,588 | 3.6e-10 |
| `goofspiel_3p_4cards.json` | Goofspiel, 3 players, 4 cards | 414 | 6.3e-10 |
| `goofspiel_3p_5cards.json` | Goofspiel, 3 players, 5 cards | 7,506 | 9.6e-10 |
| `goofspiel_4p_4cards.json` | Goofspiel, 4 players, 4 cards | 812 | 8.8e-10 |
| `sealed_auction_3p.json` | First-price sealed-bid auction, 3 players | 30 | 7.0e-11 |
| `sealed_auction_4p.json` | First-price sealed-bid auction, 4 players | 40 | 6.8e-10 |
| `oh_hell_3p_2suits_3cards.json` | Oh Hell, 3 players, 2 suits of 3 cards | 8,280 | 3.8e-11 |
| `colored_trails_3p.json.gz` | Colored Trails, 3 players | 417,611 | 7.3e-10 * |
| `goofspiel_4p_5cards.json` | Goofspiel, 4 players, 5 cards | 18,152 | 9.99e-10 * |

\* Checked with `verify_stream.py`: OpenSpiel's `nash_conv` keeps every history in memory and does not fit for
these. On the smaller games the two checks agree to about 1e-12.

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
python verify_stream.py solutions/colored_trails_3p.json.gz
```

Each prints each player's gain and value. Both read `.json` or `.json.gz`.

## License

Data (`solutions/`, `results.jsonl`): CC BY 4.0, see `LICENSE-DATA`. Code (`verify.py`, `verify_stream.py`): MIT, see `LICENSE`.
