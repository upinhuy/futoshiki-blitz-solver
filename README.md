# Futoshiki Blitz: Fastest Inequality Grid Solver

[![Futoshiki Blitz](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![Rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/upinhuy/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![Reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/upinhuy/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [Futoshiki Blitz bounty](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) on make.fun — solve batches of Futoshiki inequality grids as fast as possible.

Referral: https://make.fun/r/hv9zk8y5

## How it works

`main.py` (Python 3.13, standard library only) reads a batch of puzzles
from `/input/<id>.in` and writes the solved grids to `/output/<id>.out`
(or stdin/stdout when run by hand for a local check).

- **Bitmask domains**: every cell's possible values are one integer mask.
- **Queue-driven propagation**: a singleton value leaves its row and
  column; every inequality tightens the other cell's bound
  (`a < b` trims `b` above `min(a)` and `a` below `max(b)`).
- **Hidden singles**: a value possible in exactly one cell of a row or
  column is assigned.
- **MRV search**: depth-first branching on the cell with the fewest
  remaining values, smallest value first, with full backtracking.

## Local check

```sh
python3 main.py < sample.txt
```

## License

MIT — see [LICENSE](LICENSE).
