using System.Collections.Generic;
using Horizonte.Simulation;
using UnityEngine;

namespace Horizonte.Presentation
{
    /// <summary>
    /// The lumberjacks. The player marks whole tiles of forest; the city has one lumberjack at first and more as it grows,
    /// and each takes one marked tile at a time from a logging camp in reach. He walks to every tree of the tile in turn,
    /// chops until that very tree falls (leaving its stump), and when the tile is clear carries a log back, which is when
    /// the wood counts. Sawmills send their crew to the trees the simulation picked; those fall when it says so.
    /// Marked tiles show an orange frame on the ground and a flag.
    /// </summary>
    public sealed class Lumber : MonoBehaviour
    {
        const float Speed = 2f, ChopTime = 2.2f, WatchTime = 1.2f;

        enum State { Out, Chop, Watch, Back }

        sealed class Worker
        {
            public GameObject Go;
            public int Station, Tile, Tree;
            public bool Manual;
            public State State;
            public float Timer, Phase;
            public Vector3 Home, Target;
            /// <summary>Tile centres to pass through before heading for the target: the way round buildings.</summary>
            public readonly Queue<Vector3> Way = new Queue<Vector3>();
            public List<CityView.TreeSpot> Trees;
        }

        City city;
        CityView view;
        Traffic traffic;
        readonly List<Worker> workers = new List<Worker>();
        readonly Dictionary<int, GameObject> marks = new Dictionary<int, GameObject>();
        readonly List<int> stations = new List<int>();
        readonly HashSet<int> crewTiles = new HashSet<int>();
        float rescan;
        static Mesh markMesh;

        public void Init(City c, CityView v, Traffic t)
        {
            city = c;
            view = v;
            traffic = t;
            foreach (Transform child in transform) Destroy(child.gameObject);
            workers.Clear();
            marks.Clear();
            stations.Clear();
            crewTiles.Clear();
            orphanSince.Clear();
            rescan = 0;
        }

        public void Tick(float speedFactor)
        {
            if (city == null) return;
            float dt = Time.deltaTime * speedFactor;
            rescan -= Time.deltaTime;
            if (rescan <= 0)
            {
                rescan = .5f;
                stations.Clear();
                stations.AddRange(city.Stations());
                ReleaseOrphans();
            }

            // Free lumberjacks take the next marked tile in reach of a camp.
            if (dt > 0)
            {
                int busy = 0;
                foreach (var w in workers) if (w.Manual) busy++;
                foreach (int s in stations)
                {
                    while (busy < city.Lumberjacks)
                    {
                        int tile = city.TakeMarked(s);
                        if (tile < 0) break;
                        Send(s, tile, true);
                        busy++;
                    }
                }
            }
            // Sawmill crews go to the trees the simulation picked.
            foreach (var job in city.SawmillJobs)
                if (crewTiles.Add(job.Tile)) Send(job.Station, job.Tile, false);

            for (int k = workers.Count - 1; k >= 0; k--)
                if (!Step(workers[k], dt))
                {
                    crewTiles.Remove(workers[k].Tile);
                    Destroy(workers[k].Go);
                    workers.RemoveAt(k);
                }
            UpdateMarks();
        }

        readonly Dictionary<int, float> orphanSince = new Dictionary<int, float>();

        /// <summary>
        /// A tile left "being felled" with no lumberjack on it (he was lost on the way) goes back on the list after a
        /// few seconds, so the felling tool never stays blocked.
        /// </summary>
        void ReleaseOrphans()
        {
            for (int k = city.Felling.Count - 1; k >= 0; k--)
            {
                int tile = city.Felling[k];
                bool worked = false;
                foreach (var w in workers)
                    if (w.Manual && w.Tile == tile && w.State != State.Back) worked = true;
                if (worked)
                {
                    orphanSince.Remove(tile);
                    continue;
                }
                if (!orphanSince.TryGetValue(tile, out float since)) orphanSince[tile] = since = Time.time;
                if (Time.time - since < 5) continue;
                orphanSince.Remove(tile);
                city.StopFelling(tile);
                view.EndFelling(tile);
                if (city.Terrain[tile] == Simulation.Terrain.Forest) city.Marked.Add(tile);
            }
        }

        Vector3 Centre(int anchor)
        {
            var (w, h) = city.Size(anchor);
            return new Vector3((anchor % city.Width + w * .5f) * CityView.TileSize, 0, (anchor / city.Width + h * .5f) * CityView.TileSize);
        }

        void Send(int station, int tile, bool manual)
        {
            var home = Centre(station);
            var go = Figures.Create(transform, (uint)(tile * 7 + station), Figures.Role.Lumberjack);
            go.transform.position = home;
            var w = new Worker { Go = go, Station = station, Tile = tile, Manual = manual, Home = home };
            if (manual)
            {
                // The trees of the tile, nearest to the camp first.
                w.Trees = view.BeginFelling(tile);
                w.Trees.Sort((a, b) => (a.At - home).sqrMagnitude.CompareTo((b.At - home).sqrMagnitude));
                w.Tree = 0;
                w.Target = Beside(w.Trees[0].At, home);
            }
            else w.Target = Beside(CityView.TileCentre(tile % city.Width, tile / city.Width), home);
            Plan(w, home, w.Target, true);
            workers.Add(w);
        }

        readonly List<Vector3> sidewalk = new List<Vector3>();
        readonly List<Vector3> offRoad = new List<Vector3>(), byZebra = new List<Vector3>(), across = new List<Vector3>();

        /// <summary>How far a walk is: from the start through every point to the end.</summary>
        static float Length(Vector3 from, List<Vector3> points, Vector3 to)
        {
            float sum = 0;
            var at = from;
            foreach (var p in points)
            {
                sum += Vector3.Distance(new Vector3(at.x, 0, at.z), new Vector3(p.x, 0, p.z));
                at = p;
            }
            return sum + Vector3.Distance(new Vector3(at.x, 0, at.z), new Vector3(to.x, 0, to.z));
        }

        /// <summary>
        /// How a lumberjack gets between his camp and the trees. Three ways are weighed: across open ground without
        /// touching a street, like everyone else in town along the sidewalks and over the street on a zebra, and straight
        /// over the street where there is no zebra. Open ground wins unless it is a long way round (a lake, a block);
        /// the zebra wins unless it means a long detour; otherwise he simply crosses.
        /// </summary>
        void Plan(Worker w, Vector3 from, Vector3 to, bool outbound)
        {
            bool hasOff = FindWay(w, from, to, false, offRoad);
            bool hasZebra = ByZebra(w, from, to, outbound, byZebra);
            bool hasAcross = FindWay(w, from, to, true, across);
            float off = hasOff ? Length(from, offRoad, to) : float.MaxValue;
            float zebra = hasZebra ? Length(from, byZebra, to) : float.MaxValue;
            float straight = hasAcross ? Length(from, across, to) : float.MaxValue;
            float best = Mathf.Min(off, Mathf.Min(zebra, straight));
            List<Vector3> chosen = null;
            if (hasOff && off <= best * 1.3f + 15) chosen = offRoad;
            else if (hasZebra && zebra <= straight * 1.3f + 40) chosen = byZebra;
            else if (hasAcross) chosen = across;
            else if (hasZebra) chosen = byZebra;
            w.Way.Clear();
            if (chosen != null) foreach (var p in chosen) w.Way.Enqueue(p);
        }

        /// <summary>
        /// Out of the door, along the sidewalks, over the street on a zebra, and off the street at the edge nearest the
        /// trees, then over open ground to them. False when no street near the trees leads to the camp.
        /// </summary>
        bool ByZebra(Worker w, Vector3 from, Vector3 to, bool outbound, List<Vector3> points)
        {
            points.Clear();
            int W = city.Width;
            int Tile(Vector3 p) => city.Index(Mathf.Clamp(Mathf.FloorToInt(p.x / CityView.TileSize), 0, W - 1), Mathf.Clamp(Mathf.FloorToInt(p.z / CityView.TileSize), 0, city.Height - 1));
            // Open ground spreading out from the forest end, until it touches a street the camp can walk to.
            int forest = Tile(outbound ? to : from);
            var toward = new Dictionary<int, int> { [forest] = -1 };
            var open = new Queue<int>();
            open.Enqueue(forest);
            int tries = 0;
            while (open.Count > 0 && tries < 8)
            {
                int i = open.Dequeue(), x = i % W, y = i / W;
                for (int d = 0; d < 4; d++)
                {
                    int nx = x + City.DX[d], ny = y + City.DY[d];
                    if (!city.InBounds(nx, ny)) continue;
                    int j = city.Index(nx, ny);
                    if (city.IsRoad(nx, ny))
                    {
                        // A street beside this tile: the walk ends on its sidewalk facing the tile.
                        tries++;
                        if (!traffic.SidewalkWay(w.Station, j, d, sidewalk)) continue;
                        var ground = new List<Vector3>();
                        for (int k = i; k >= 0; k = toward[k]) ground.Add(CityView.TileCentre(k % W, k / W));
                        if (outbound)
                        {
                            points.AddRange(sidewalk);
                            for (int k = 0; k < ground.Count - 1; k++) points.Add(ground[k]);
                        }
                        else
                        {
                            for (int k = ground.Count - 2; k >= 0; k--) points.Add(ground[k]);
                            for (int k = sidewalk.Count - 1; k >= 0; k--) points.Add(sidewalk[k]);
                        }
                        return true;
                    }
                    if (toward.ContainsKey(j)) continue;
                    var terrain = city.Terrain[j];
                    if (terrain == Simulation.Terrain.Water || terrain == Simulation.Terrain.Mountain || city.Building[j] != Catalog.None) continue;
                    toward[j] = i;
                    open.Enqueue(j);
                }
            }
            return false;
        }

        /// <summary>
        /// The way from one point to another across the grid, never through a building nor water or mountain, and over
        /// streets only when allowed, as tile centres to pass. Diagonal steps only where both neighbouring tiles are open.
        /// </summary>
        bool FindWay(Worker w, Vector3 from, Vector3 to, bool streets, List<Vector3> points)
        {
            points.Clear();
            int W = city.Width;
            int Tile(Vector3 p) => city.Index(Mathf.Clamp(Mathf.FloorToInt(p.x / CityView.TileSize), 0, W - 1), Mathf.Clamp(Mathf.FloorToInt(p.z / CityView.TileSize), 0, city.Height - 1));
            int start = Tile(from), goal = Tile(to);
            if (start == goal) return true;
            bool Open(int x, int y)
            {
                if (!city.InBounds(x, y)) return false;
                int i = city.Index(x, y);
                if (i == start || i == goal) return true;
                var terrain = city.Terrain[i];
                if (terrain == Simulation.Terrain.Water || terrain == Simulation.Terrain.Mountain) return false;
                if (city.IsRoad(x, y)) return streets;
                return city.Building[i] == Catalog.None || city.Anchor[i] == w.Station;
            }
            // Cheapest way: a step costs its length, and a street tile a lot more, so he crosses streets the short way
            // (square to the kerb, never diagonally) instead of walking along them.
            var previous = new Dictionary<int, int> { [start] = -1 };
            var cost = new Dictionary<int, int> { [start] = 0 };
            var open = new Heap();
            open.Push(0, start);
            while (open.Count > 0)
            {
                var (c, i) = open.Pop();
                if (i == goal) break;
                if (c > cost[i]) continue;
                int x = i % W, y = i / W;
                bool onRoad = city.IsRoad(x, y) && i != start;
                for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    if (dx == 0 && dy == 0 || !Open(x + dx, y + dy)) continue;
                    bool toRoad = city.IsRoad(x + dx, y + dy) && city.Index(x + dx, y + dy) != goal;
                    if (dx != 0 && dy != 0 && (onRoad || toRoad || !Open(x + dx, y) || !Open(x, y + dy) || city.IsRoad(x + dx, y) || city.IsRoad(x, y + dy))) continue;
                    int j = city.Index(x + dx, y + dy);
                    int n = c + (dx != 0 && dy != 0 ? 14 : 10) + (toRoad ? 40 : 0);
                    if (cost.TryGetValue(j, out int old) && old <= n) continue;
                    cost[j] = n;
                    previous[j] = i;
                    open.Push(n, j);
                }
            }
            if (!previous.ContainsKey(goal)) return false;
            var path = new List<int>();
            for (int k = previous[goal]; k >= 0 && k != start; k = previous[k]) path.Add(k);
            path.Reverse();
            foreach (int k in path) points.Add(CityView.TileCentre(k % W, k / W));
            return true;
        }

        /// <summary>A small binary min-heap of (cost, tile) for <see cref="FindWay"/>.</summary>
        sealed class Heap
        {
            readonly List<(int cost, int tile)> items = new List<(int, int)>();
            public int Count => items.Count;

            public void Push(int cost, int tile)
            {
                items.Add((cost, tile));
                for (int k = items.Count - 1; k > 0;)
                {
                    int up = (k - 1) / 2;
                    if (items[up].cost <= items[k].cost) break;
                    (items[up], items[k]) = (items[k], items[up]);
                    k = up;
                }
            }

            public (int cost, int tile) Pop()
            {
                var top = items[0];
                items[0] = items[items.Count - 1];
                items.RemoveAt(items.Count - 1);
                for (int k = 0; ;)
                {
                    int l = k * 2 + 1, r = l + 1, m = k;
                    if (l < items.Count && items[l].cost < items[m].cost) m = l;
                    if (r < items.Count && items[r].cost < items[m].cost) m = r;
                    if (m == k) break;
                    (items[m], items[k]) = (items[k], items[m]);
                    k = m;
                }
                return top;
            }
        }

        /// <summary>Where to stand to chop a tree: just beside it, on the side he comes from.</summary>
        static Vector3 Beside(Vector3 tree, Vector3 from)
        {
            var d = from - tree;
            d.y = 0;
            return tree + (d.sqrMagnitude > .01f ? d.normalized : Vector3.back) * 1.1f;
        }

        /// <summary>Moves a lumberjack along; false once he is back home (or his camp is gone).</summary>
        bool Step(Worker w, float dt)
        {
            var def = city.DefAt(w.Station);
            if (def == null || def.LumberReach == 0 || city.Anchor[w.Station] != w.Station)
            {
                // His camp was demolished: the tile goes back to the forest, to be marked again.
                if (w.Manual && w.State != State.Back)
                {
                    city.StopFelling(w.Tile);
                    view.EndFelling(w.Tile);
                }
                return false;
            }
            var t = w.Go.transform;
            switch (w.State)
            {
                case State.Out:
                    if (Walk(w, w.Target, dt))
                    {
                        w.State = State.Chop;
                        w.Timer = 0;
                    }
                    break;
                case State.Chop:
                    // A blow of the axe at the top of every swing.
                    if (Mathf.Floor(w.Timer / .7f) != Mathf.Floor((w.Timer + dt) / .7f)) Sound.At("hacha", t.position, .7f);
                    w.Timer += dt;
                    var aim = (w.Manual ? w.Trees[w.Tree].At : CityView.TileCentre(w.Tile % city.Width, w.Tile / city.Width)) - t.position;
                    aim.y = 0;
                    if (aim.sqrMagnitude > .01f) t.rotation = Quaternion.LookRotation(aim);
                    Figures.Swing(w.Go, w.Timer % .7f / .7f);
                    if (w.Manual)
                    {
                        if (w.Timer < ChopTime) break;
                        view.FellOne(w.Tile, TreeIndex(w), t.position);
                        Figures.Swing(w.Go, 0);
                        w.State = State.Watch;
                        w.Timer = 0;
                    }
                    // A sawmill's tree falls when the simulation says; he gives up if the job was dropped.
                    else if (city.Terrain[w.Tile] != Simulation.Terrain.Forest || w.Timer > 90)
                    {
                        Figures.Swing(w.Go, 0);
                        w.State = State.Watch;
                        w.Timer = 0;
                    }
                    break;
                case State.Watch:
                    w.Timer += dt;
                    if (w.Timer < WatchTime) break;
                    if (w.Manual && ++w.Tree < w.Trees.Count)
                    {
                        w.Target = Beside(w.Trees[w.Tree].At, t.position);
                        w.State = State.Out;
                        break;
                    }
                    if (w.Manual)
                    {
                        // The tile is clear: the map shows its stumps.
                        city.FellTree(w.Tile);
                        view.EndFelling(w.Tile);
                    }
                    w.State = State.Back;
                    Plan(w, t.position, w.Home, false);
                    Figures.Carry(w.Go, true);
                    break;
                case State.Back:
                    if (Walk(w, w.Home, dt))
                    {
                        if (w.Manual) city.DeliverWood(Catalog.WoodPerTree);
                        return false;
                    }
                    break;
            }
            return true;
        }

        /// <summary>Index in the tile's own order of the tree he is on (his list is sorted by distance).</summary>
        int TreeIndex(Worker w)
        {
            var spots = CityView.TreesOn(w.Tile % city.Width, w.Tile / city.Width);
            var at = w.Trees[w.Tree].At;
            for (int k = 0; k < spots.Count; k++)
                if ((spots[k].At - at).sqrMagnitude < .001f) return k;
            return -1;
        }

        bool Walk(Worker w, Vector3 to, float dt)
        {
            var t = w.Go.transform;
            // Round the buildings first, then straight to the target.
            while (w.Way.Count > 0 && (t.position - w.Way.Peek()).sqrMagnitude < .04f) w.Way.Dequeue();
            bool last = w.Way.Count == 0;
            if (!last) to = w.Way.Peek();
            var p = Vector3.MoveTowards(t.position, to, Speed * dt);
            var heading = to - t.position;
            heading.y = 0;
            if (heading.sqrMagnitude > .001f) t.rotation = Quaternion.RotateTowards(t.rotation, Quaternion.LookRotation(heading), 400 * dt);
            t.position = p;
            w.Phase += dt * 8;
            Figures.Bob(w.Go, w.Phase);
            return last && (p - to).sqrMagnitude < .01f;
        }

        /// <summary>An orange frame on the ground and a flag on every tile waiting to be felled or being felled.</summary>
        void UpdateMarks()
        {
            if (markMesh == null)
            {
                var b = new MeshBuilder(2);
                const float T = CityView.TileSize, line = .35f, y = .25f;
                b.Flat(1, .2f, .2f, T - .2f, .2f + line, y);
                b.Flat(1, .2f, T - .2f - line, T - .2f, T - .2f, y);
                b.Flat(1, .2f, .2f + line, .2f + line, T - .2f - line, y);
                b.Flat(1, T - .2f - line, .2f + line, T - .2f, T - .2f - line, y);
                b.Box(0, new Vector3(.6f, 0, .6f), new Vector3(.12f, 8.2f, .12f));
                b.Box(1, new Vector3(1.05f, 7.3f, .6f), new Vector3(.9f, .65f, .05f));
                markMesh = b.ToMesh();
            }
            var wanted = new HashSet<int>(city.Marked);
            foreach (var w in workers) if (w.Manual && w.State != State.Back) wanted.Add(w.Tile);
            var gone = new List<int>();
            foreach (var kv in marks) if (!wanted.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (int i in gone)
            {
                Destroy(marks[i]);
                marks.Remove(i);
            }
            foreach (int i in wanted)
            {
                if (marks.ContainsKey(i)) continue;
                var go = new GameObject("Casilla marcada", typeof(MeshFilter), typeof(MeshRenderer));
                go.transform.SetParent(transform, false);
                go.transform.position = new Vector3(i % city.Width * CityView.TileSize, 0, i / city.Width * CityView.TileSize);
                go.GetComponent<MeshFilter>().sharedMesh = markMesh;
                var mr = go.GetComponent<MeshRenderer>();
                mr.sharedMaterials = new[] { Figures.Colour("#F2EEE2"), Figures.Colour("#FF7A1A", .3f) };
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                marks[i] = go;
            }
        }
    }
}
