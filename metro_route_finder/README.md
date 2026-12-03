# Cairo Metro Route Finder

Finds the best route between two Cairo Metro stations using **Dijkstra's
algorithm** with a min-heap (`heapq`).

This is project 4, "Cairo Metro Route Finder", from the Dijkstra slide of the
lecture (Beginner level). Input: stations and travel times. Output: best route.

## Run it

```bash
python main.py                          # asks for the two stations
python main.py Dokki "Ain Shams"        # fastest route
python main.py "Adly Mansour" "Cairo University" --mode fewest
python main.py --list                   # print all lines and stations
```

Station names are matched loosely: case, dashes and a leading "El"/"Al" are
ignored, and common nicknames work ("Tahrir" for Sadat, "Ramses" for
Al-Shohadaa, "Ataba" for Attaba). If the name is not recognised, the program
suggests the closest names instead of guessing.

## Sample run

```
$ python main.py Dokki "Ain Shams"

From : Dokki
To   : Ain Shams
Mode : fastest (least travel time)

Line 2: Dokki -> Al-Shohadaa  (5 stops, ~12 min)
  Dokki -> Opera -> Sadat -> Mohamed Naguib -> Attaba -> Al-Shohadaa
  Transfer at Al-Shohadaa to Line 1

Line 1: Al-Shohadaa -> Ain Shams  (10 stops, ~21 min)
  Al-Shohadaa -> Ghamra -> El-Demerdash -> Manshiet El-Sadr -> Kobri El-Qobba -> Hammamat El-Qobba -> Saray El-Qobba -> Hadayeq El-Zaitoun -> Helmeyet El-Zaitoun -> El-Matareyya -> Ain Shams

Total: 15 stops, 1 transfer, ~37 min
Path: 16 stations from Dokki to Ain Shams

Times are approximate sample data, not an official timetable.
```

## Files

| File | What it does |
| --- | --- |
| `main.py` | command line: reads the two stations, prints the route |
| `metro_data.py` | station lists for Lines 1, 2 and 3, travel times, name aliases |
| `graph.py` | turns the lines into a graph of nodes and edges |
| `dijkstra.py` | Dijkstra with `heapq`, plus the route formatting data |
| `tests/test_dijkstra.py` | 13 tests |
| `sample_run.txt` | saved output of a few runs |

## How it works

**1. The graph.** A node is a `(station, line)` pair, not just a station. So
"Sadat on Line 1" and "Sadat on Line 2" are two nodes joined by a transfer
edge that costs 4 minutes. Without that, the search would change lines for
free and give unrealistic routes.

Ride edges connect neighbouring stations on the same line, in both directions.

**2. The greedy choice.** Dijkstra keeps a set of stations whose best route is
already known. At each step it picks the unfinished station with the smallest
known cost and settles it. That is the greedy part. It is safe because every
edge cost is positive: once a station is the cheapest one left, no route
through a more expensive station can beat it.

```python
cost, node = heapq.heappop(heap)     # cheapest unfinished station
for edge in graph[node]:             # relax its neighbours
    if new_cost < best[edge.target]:
        best[edge.target] = new_cost
        came_from[edge.target] = node
        heapq.heappush(heap, (new_cost, edge.target))
```

**3. Two modes.** The cost of an edge is a tuple `(stops, minutes)`:

- `fastest` puts 0 in the stops slot, so only time counts.
- `fewest` puts 1 for each ride and 0 for a transfer, so stops dominate and
  time only breaks ties.

Dijkstra compares tuples element by element, so one search routine covers both
modes. A tie is possible: from Dokki to Ain Shams both "transfer at Sadat" and
"transfer at Al-Shohadaa" cost 37 minutes, and either is a correct answer.

**4. Complexity.** O((V + E) log V) with a binary heap, where V is the number
of (station, line) nodes and E the number of edges. Each edge is relaxed at
most once, and each heap push or pop is O(log V).

## The data

- Line 1: Helwan to New El-Marg, 35 stations.
- Line 2: Shubra El-Kheima to El-Mounib, 20 stations.
- Line 3: Adly Mansour to Rod El Farag Corridor / Cairo University, 34
  stations, with a branch at Kit Kat. Both branches are modelled.
- Interchanges: Sadat, Al-Shohadaa, Nasser, Attaba and Cairo University.

Travel times are approximate: 2 minutes per hop by default, with 3 to 4
minutes on the longer suburban stretches and the Nile crossings. This is
sample data for the assignment, not an official timetable.

## Tests

```bash
python -m unittest discover -v
```

They cover: every station exists in the graph, every interchange has a
transfer edge, all stations are reachable from Helwan, adjacent stations are
one stop, same station is zero, cross-line routes change line at a real
interchange, the Line 3 branch works, unknown stations and bad modes raise
errors, every segment is a real run on its line, fewest-stops is never more
stops than fastest, and the totals add up.

## Known limits

- Times are estimates, no live delays, no waiting time at the platform.
- No fares, no first/last train times.
- The graph is static: it does not know about closed stations or Ramadan hours.

## بالعربي (شرح سريع)

المشروع بيبني الشبكة كـ graph: كل محطة على خط معيّن بتبقى node، والتنقل بين
محطتين متجاورتين بتبقى edge بتكلفة بالدقايق، وتغيير الخط في محطة تحويل بيكلف
4 دقايق زيادة. بعدين بنستخدم Dijkstra: كل خطوة بنختار أقرب محطة لسه ما اتحددش
أقصر طريق ليها، وبنثبتها. الاختيار الجشع (greedy) آمن لأن كل التكاليف موجبة،
فمستحيل يطلع طريق أرخص لمحطة اتثبتت بعد كده. بنستخدم min-heap (heapq) عشان
نجيب أقل تكلفة بسرعة، فالوقت الكلي O((V + E) log V) حيث V عدد الـ nodes و E عدد
الـ edges. في وضع "أقل عدد محطات" بنخلي تكلفة الرحلة 1 وتكلفة التحويل 0، فالجشع
بيقلل عدد المحطات الأول والوقت بيكسر التعادل.
