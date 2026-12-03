# Campus Cabling Planner

Finds the cheapest set of cables that connects every building on campus, using
**Kruskal's algorithm** with a **Union-Find** structure. Prim's algorithm is
included so the two can be compared.

This is project 1, "Campus Cabling Planner", from the Kruskal/Prim slide of the
lecture (Beginner level). Input: buildings and cable costs. Output: the cables
to lay and the total cost.

## Run it

```bash
python main.py            # plan with the full greedy trace
python main.py --quiet    # just the result
python main.py --prim     # also run Prim and compare
```

## Sample run

```
$ python main.py --prim

Campus Cabling Planner (Kruskal + Union-Find)

Buildings (6): Library, Engineering, Admin, Science Labs, Cafeteria, Dorms

Possible cable routes (9), cheapest first:
  1. Library - Engineering            1 unit
  2. Engineering - Admin              2 units
  3. Admin - Cafeteria                3 units
  4. Cafeteria - Dorms                3 units
  5. Library - Admin                  4 units
  6. Engineering - Science Labs       6 units
  7. Admin - Science Labs             7 units
  8. Science Labs - Cafeteria         7 units
  9. Science Labs - Dorms             8 units

Greedy walk through the cables:
  take   Library - Engineering          (1 unit)
  take   Engineering - Admin            (2 units)
  take   Admin - Cafeteria              (3 units)
  take   Cafeteria - Dorms              (3 units)
  skip   Library - Admin                (4 units, would close a loop)
  take   Engineering - Science Labs     (6 units)
  done   all 6 buildings connected with 5 cables

Cables to lay (5), total 15 units (about 150 m):
  1. Library - Engineering            1 unit
  2. Engineering - Admin              2 units
  3. Admin - Cafeteria                3 units
  4. Cafeteria - Dorms                3 units
  5. Engineering - Science Labs       6 units

Buildings connected: 6 of 6
Prim check: 15 units with 5 cables (same plan)

Costs are sample data: 1 unit = 10 m of cable.
```

## Files

| File | What it does |
| --- | --- |
| `main.py` | command line: prints the candidate cables, the trace and the plan |
| `campus_data.py` | 6 buildings and 9 possible cable routes with costs |
| `union_find.py` | Union-Find with path compression and union by size |
| `kruskal.py` | Kruskal's algorithm, returns the chosen cables and total |
| `prim.py` | Prim's algorithm with a min-heap, for comparison |
| `tests/test_mst.py` | 13 tests |
| `sample_run.txt` | saved output |

## How it works

**The problem.** Connect all buildings with cable while spending as little as
possible. Any plan that connects everything without a loop is a spanning tree,
and the cheapest one is the minimum spanning tree (MST).

**Kruskal's greedy choice.** Sort every candidate cable by cost, then walk the
list from cheapest up. Take a cable if it joins two buildings that are not
connected yet. Skip it if it would close a loop, because both ends are already
on the same network.

```python
for first, second, cost in sorted(cables, key=lambda cable: cable[2]):
    if forest.union(first, second):   # False means already connected
        chosen.append((first, second, cost))
        total += cost
```

**Why Union-Find.** The only question Kruskal asks is "are these two buildings
already connected?". A naive answer would walk the chosen cables every time.
Union-Find answers it in almost constant time: each building points to a
parent, `find` walks up to the group's representative and flattens the path on
the way, and `union` merges two groups, attaching the smaller one under the
larger.

**Why greedy is correct here.** The cut property: the cheapest cable that
leaves any group of buildings can always be part of some cheapest plan. Kruskal
takes exactly those cables, so it cannot go wrong.

**Prim, for comparison.** Same result, different greedy choice: start at one
building and repeatedly add the cheapest cable that leaves the connected tree.
It uses a min-heap instead of sorting all edges. Both give 15 units here, and
the plan is identical because this sample has a unique MST.

**Complexity.** Kruskal is O(E log E) for the sort plus O(E · α(V)) for the
Union-Find work. Prim with a heap is O(E log E) as written.

## The data

6 buildings and 9 candidate routes. Costs are in cable units, where 1 unit is
about 10 m of cable, so the total of 15 is roughly 150 m. The numbers are made
up for the assignment and chosen so the answer matches the lecture example.

## Tests

```bash
python -m unittest discover -v
```

They cover: Union-Find basics (separate groups, joins, a second union returns
False, find stays stable), Kruskal gives 5 cables and total 15, the exact
expected cables, every building ends up connected, the loop edge is skipped,
the trace marks takes and skips, a disconnected campus raises an error, a
single building needs no cable, and Prim agrees with Kruskal.

## Known limits

- One cable type: real cabling has different costs for trenching, duct size
  and building entry.
- No redundancy: an MST has no spare path, so one cut cable splits the campus.
  A real design often pays extra for a loop.
- Costs are static sample data.

## بالعربي (شرح سريع)

المشكلة: عايزين نوصل كل مباني الكامبس بكابل بأقل تكلفة. الحل شجرة ممتدة صغرى
(MST). Kruskal بيشتغل جشع: بيرتب كل الكابلات المرشحة من الأرخص للأغلى، وبياخد
الكابل لو بيوصل مبنيين لسه مش متوصلين، ويسيبه لو هيعمل دايرة. عشان نعرف بسرعة
إذا كانوا متوصلين ولا لأ بنستخدم Union-Find: كل مبنى بيشاور على أبوه، وfind
بيطلع ممثل المجموعة وبيقصّر الطريق، وunion بيضم مجموعتين. التعقيد O(E log E)
لأن الترتيب هو الغالي، وعمليات Union-Find شبه ثابتة. Prim بيعمل نفس الشغل
بطريقة تانية: يبدأ من مبنى واحد ويضيف أرخص كابل خارج الشجرة، وبيطلع نفس
الإجابة (15 وحدة و5 كابلات).
