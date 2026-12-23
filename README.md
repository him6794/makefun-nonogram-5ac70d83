# Nonogram Blitz: Fastest Exact Solver Wins

My entry for make.fun's
[Nonogram Blitz: Fastest Exact Solver Wins](https://make.fun/bounty/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83)
($21.90 pool, top 5).

[![make.fun · u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83](https://make.fun/badge/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83.svg)](https://make.fun/bounty/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83)
[![rank](https://make.fun/badge/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83/him6794/makefun-nonogram-5ac70d83/rank.svg)](https://make.fun/bounty/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83)
[![reward](https://make.fun/badge/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83/him6794/makefun-nonogram-5ac70d83/reward.svg)](https://make.fun/bounty/u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-nonogram-blitz-fastest-exact-solver-wins-5ac70d83)

## Approach

`main.py` enumerates every legal placement of each row and
column clue as a bitmask, then propagates: any cell filled
(or empty) in every remaining placement of a line is fixed,
and fixing cells prunes the other direction's placements
until nothing changes. If a line still has several
placements, it branches on the line with the fewest and
recurses. It reads each `/input/<id>.in` and writes
`/output/<id>.out`, honouring `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR`. Verified against all 10 public
examples; the search-heavy practice file solves in ~140 ms.
License: MIT — see `LICENSE`.
