/* Shortest safe walking route on the real-road graph (Dijkstra).
   A road piece can be used only if it is still dry when the walker reaches its far end. */
(function (root) {
  const STRIDE = 6; // u, v, metres, class, bridge, first flood hour (-1 = stays dry)

  function buildGraph(data) {
    const count = data.nodes.length / 2;
    const e = data.edges, total = e.length / STRIDE;
    const start = new Int32Array(count + 1);
    for (let i = 0; i < total; i++) { start[e[i * STRIDE] + 1]++; start[e[i * STRIDE + 1] + 1]++; }
    for (let i = 0; i < count; i++) start[i + 1] += start[i];
    const fillAt = start.slice(), list = new Int32Array(total * 2);
    for (let i = 0; i < total; i++) { list[fillAt[e[i * STRIDE]]++] = i; list[fillAt[e[i * STRIDE + 1]]++] = i; }
    return { data, count, start, list };
  }

  function findRoute(graph, home, hour) {
    const { data, count, start, list } = graph, e = data.edges;
    const perMetre = 1 / (data.walkKmh * 1000);
    const dry = (flood, metres) => flood < 0 || flood > hour + metres * perMetre;
    if (!dry(home.linkFlood, home.link)) return null;
    const goals = new Map(data.shelters.map(s => [s.node, s]));
    const dist = new Float64Array(count).fill(Infinity), via = new Int32Array(count).fill(-1);
    const heap = [[home.link, home.node]];
    dist[home.node] = home.link;
    while (heap.length) {
      const [d, node] = heap[0], last = heap.pop();
      if (heap.length) {
        let i = 0;
        for (;;) {
          let c = 2 * i + 1;
          if (c >= heap.length) break;
          if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++;
          if (heap[c][0] >= last[0]) break;
          heap[i] = heap[c]; i = c;
        }
        heap[i] = last;
      }
      if (d > dist[node]) continue;
      if (goals.has(node)) {
        const path = [node], pieces = [];
        let closes = home.linkFlood < 0 ? Infinity : home.linkFlood;
        for (let n = node; via[n] >= 0;) {
          const k = via[n] * STRIDE;
          if (e[k + 5] >= 0) closes = Math.min(closes, e[k + 5]);
          pieces.push(via[n]);
          n = e[k] === n ? e[k + 1] : e[k];
          path.push(n);
        }
        return { shelter: goals.get(node), metres: d, path: path.reverse(), pieces: pieces.reverse(),
                 closes: closes === Infinity ? null : closes };
      }
      for (let i = start[node]; i < start[node + 1]; i++) {
        const k = list[i] * STRIDE, next = e[k] === node ? e[k + 1] : e[k], nd = d + e[k + 2];
        if (nd >= dist[next] || !dry(e[k + 5], nd)) continue;
        dist[next] = nd; via[next] = list[i];
        let c = heap.push(null) - 1;
        while (c > 0) { const p = (c - 1) >> 1; if (heap[p][0] <= nd) break; heap[c] = heap[p]; c = p; }
        heap[c] = [nd, next];
      }
    }
    return null;
  }

  /* The route for every hour, so the slider only has to look one up. */
  function routePlan(graph, home) {
    const hours = graph.data.levels.map((_, h) => findRoute(graph, home, h));
    const changes = [];
    for (let h = 1; h < hours.length; h++) {
      const a = hours[h - 1], b = hours[h];
      if (!a !== !b || (a && a.pieces.join() !== b.pieces.join())) changes.push(h);
    }
    let lastSafe = -1;
    hours.forEach((r, h) => { if (r) lastSafe = h; });
    return { hours, changes, lastSafe };
  }

  const api = { STRIDE, buildGraph, findRoute, routePlan };
  if (typeof module !== 'undefined') module.exports = api; else root.FloodRoutes = api;
})(this);
