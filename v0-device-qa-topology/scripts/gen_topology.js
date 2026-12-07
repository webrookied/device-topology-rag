// 确定性生成模拟变电站/配网拓扑（可复现，不依赖 Python）
// 输出：../data/graph/topology.json
// 结构：母线-断路器-隔离开关-出线（部分馈线末端带负荷），主变三卷互联，母联断路器
const fs = require('fs');
const path = require('path');

const nodes = [];
const edges = [];
const counters = {};
const MP = '【模拟】';

function seq(key, width = 3) {
  counters[key] = (counters[key] || 0) + 1;
  return String(counters[key]).padStart(width, '0');
}
function addNode(id, type, name, vl, attrs) {
  nodes.push({ id, type, name, voltageLevel: vl, attrs });
  return id;
}

// 电压等级配置：buses=段数, baysPerBus=每段间隔数, feedWithLoad=每段前 N 个馈线带末端负荷
const config = [
  { v: '110kV', buses: 2, baysPerBus: [3, 3], feedWithLoad: 0 },
  { v: '35kV',  buses: 2, baysPerBus: [9, 9], feedWithLoad: 0 },
  { v: '10kV',  buses: 2, baysPerBus: [19, 19], feedWithLoad: 10 },
];
const kvOf = (v) => v.replace('kV', '');
const busByLevel = {};

// 1) 母线（I/II 段）
config.forEach((lv) => {
  busByLevel[lv.v] = [];
  for (let b = 1; b <= lv.buses; b++) {
    const id = `BUS-${kvOf(lv.v)}-${String(b).padStart(2, '0')}`;
    addNode(id, 'BusbarSection', `${lv.v} ${b === 1 ? 'I' : 'II'}段母线`, lv.v, {
      ratedVoltage: `${MP}${lv.v === '110kV' ? '126' : '110'}kV`,
      model: `${MP}GN-${kvOf(lv.v)}`,
    });
    busByLevel[lv.v].push(id);
  }
});

// 2) 主变压器（三卷：连 110kV I / 35kV I / 10kV I 段）
for (let t = 1; t <= 3; t++) {
  const id = `T-110-${String(t).padStart(2, '0')}`;
  addNode(id, 'PowerTransformer', `${t}号主变压器`, '110kV', {
    capacity: `${MP}50MVA`,
    ratio: `${MP}110/35/10kV`,
  });
  edges.push({ source: id, target: busByLevel['110kV'][0], type: 'Connectivity' });
  edges.push({ source: id, target: busByLevel['35kV'][0], type: 'Connectivity' });
  edges.push({ source: id, target: busByLevel['10kV'][0], type: 'Connectivity' });
}

// 3) 母联断路器（每电压等级 I/II 段互联）
config.forEach((lv) => {
  if (lv.buses >= 2) {
    const id = `BC-${kvOf(lv.v)}-01`;
    addNode(id, 'Breaker', `${lv.v}母联断路器`, lv.v, {
      ratedCurrent: `${MP}1250A`,
      model: `${MP}LW36-${kvOf(lv.v)}`,
    });
    edges.push({ source: busByLevel[lv.v][0], target: id, type: 'Connectivity' });
    edges.push({ source: id, target: busByLevel[lv.v][1], type: 'Connectivity' });
  }
});

// 4) 出线间隔：母线 -> 断路器 -> 隔离开关 -> 出线（部分带末端负荷）
config.forEach((lv) => {
  const kv = kvOf(lv.v);
  let bayIdx = 0;
  lv.baysPerBus.forEach((n, bi) => {
    const busId = busByLevel[lv.v][bi];
    for (let i = 1; i <= n; i++) {
      bayIdx += 1;
      const cbId = `CB-${kv}-${seq('CB-' + kv)}`;
      const dsId = `DS-${kv}-${seq('DS-' + kv)}`;
      const lineId = `LINE-${kv}-${seq('LINE-' + kv)}`;
      addNode(cbId, 'Breaker', `${lv.v}第${bayIdx}间隔断路器`, lv.v, {
        ratedCurrent: `${MP}1250A`,
        model: `${MP}LW36-${kv}`,
      });
      addNode(dsId, 'Disconnector', `${lv.v}第${bayIdx}间隔隔离开关`, lv.v, {
        model: `${MP}GW4-${kv}`,
      });
      addNode(lineId, 'ACLineSegment', `${lv.v}第${bayIdx}号出线`, lv.v, {
        length: `${MP}${(3 + (bayIdx % 9)).toFixed(1)}km`,
      });
      edges.push({ source: busId, target: cbId, type: 'Connectivity' });
      edges.push({ source: cbId, target: dsId, type: 'Connectivity' });
      edges.push({ source: dsId, target: lineId, type: 'Connectivity' });
      // 部分馈线末端带负荷
      if (lv.feedWithLoad > 0 && i <= lv.feedWithLoad) {
        const lpId = `LP-${kv}-${seq('LP-' + kv)}`;
        addNode(lpId, 'LoadPoint', `${lv.v}第${bayIdx}号负荷`, lv.v, {
          capacity: `${MP}${(1 + (bayIdx % 4))}MW`,
        });
        edges.push({ source: lineId, target: lpId, type: 'Connectivity' });
      }
    }
  });
});

// 5) 写文件 + 统计
const typeCount = {};
nodes.forEach((n) => { typeCount[n.type] = (typeCount[n.type] || 0) + 1; });
const outPath = path.join(__dirname, '..', 'data', 'graph', 'topology.json');
fs.writeFileSync(outPath, JSON.stringify({ nodes, edges }, null, 2), 'utf8');
console.log('topology.json written ->', outPath);
console.log('nodes:', nodes.length, 'edges:', edges.length);
console.log('type distribution:', JSON.stringify(typeCount, null, 0));
