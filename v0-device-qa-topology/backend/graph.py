# graph.py - 拓扑加载、设备上下文查询、一跳邻接计算（§3 / §6.2）
import json

from config import GRAPH_PATH

_graph_cache = None
_nodes_cache = None
_adj_cache = None


def load_graph():
    global _graph_cache
    if _graph_cache is None:
        with open(GRAPH_PATH, "r", encoding="utf-8") as f:
            _graph_cache = json.load(f)
    return _graph_cache


def _index():
    global _nodes_cache, _adj_cache
    if _nodes_cache is None:
        g = load_graph()
        _nodes_cache = {n["id"]: n for n in g["nodes"]}
        _adj_cache = {}
        for e in g["edges"]:
            _adj_cache.setdefault(e["source"], []).append(e["target"])
            _adj_cache.setdefault(e["target"], []).append(e["source"])
    return _nodes_cache, _adj_cache


def get_graph():
    """GET /api/graph 返回完整拓扑。"""
    return load_graph()


def get_node(device_id):
    nodes, _ = _index()
    return nodes.get(device_id)


def get_neighbors(device_id, hops=1):
    """返回 device_id 的 k 跳内相邻节点（不含自身）。"""
    nodes, adj = _index()
    seen = set()
    frontier = [device_id]
    for _ in range(hops):
        nxt = []
        for u in frontier:
            for v in adj.get(u, []):
                if v not in seen:
                    seen.add(v)
                    nxt.append(v)
        frontier = nxt
    return [nodes[v] for v in seen if v in nodes]


def build_device_context(device_id):
    """§6.2 设备上下文装配：节点属性 + 一跳邻居名单。"""
    node = get_node(device_id)
    if not node:
        return ""
    neighbors = get_neighbors(device_id, 1)
    lines = [
        f"设备：{node['name']}（{node['id']}），类型 {node['type']}，"
        f"电压等级 {node.get('voltageLevel', '')}"
    ]
    if node.get("attrs"):
        lines.append("参数：" + "；".join(f"{k}={v}" for k, v in node["attrs"].items()))
    if neighbors:
        lines.append(
            "一跳相邻设备："
            + "，".join(f"{n['name']}({n['id']},{n['type']})" for n in neighbors)
        )
    return "\n".join(lines)
