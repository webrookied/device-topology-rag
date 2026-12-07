// 批量生成语料（台账 + 缺陷 + 规程），device_ids 与 topology.json 真实设备对齐
// 输出：../data/corpus/*.md
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const topo = JSON.parse(fs.readFileSync(path.join(root, 'data', 'graph', 'topology.json'), 'utf8'));
const byType = {};
topo.nodes.forEach((n) => { (byType[n.type] = byType[n.type] || []).push(n); });
const byVl = (type, vl) => (byType[type] || []).filter((n) => n.voltageLevel === vl)
  .sort((a, b) => a.id.localeCompare(b.id));

const corpusDir = path.join(root, 'data', 'corpus');
fs.mkdirSync(corpusDir, { recursive: true });

const written = { 台账: 0, 缺陷: 0, 规程: 0 };
function writeDoc(doc_id, title, category, device_ids, body) {
  const fm = ['---', `doc_id: ${doc_id}`, `title: ${title}`, `category: ${category}`];
  if (device_ids && device_ids.length) fm.push(`device_ids: [${device_ids.map((d) => `"${d}"`).join(', ')}]`);
  fm.push('---', '');
  const content = fm.join('\n') + body + '\n';
  fs.writeFileSync(path.join(corpusDir, `${doc_id}.md`), content, 'utf8');
  written[category] += 1;
}

// ---- 1) 台账：主变全部 + 每电压级前 3 台断路器 ----
const ledgerDevices = [
  ...byType['PowerTransformer'],
  ...byVl('Breaker', '110kV').slice(0, 3),
  ...byVl('Breaker', '35kV').slice(0, 3),
  ...byVl('Breaker', '10kV').slice(0, 3),
];
ledgerDevices.forEach((d) => {
  const a = d.attrs;
  const body = `## 基本信息
- 设备名称：${d.name}
- 设备编号：${d.id}
- 电压等级：${d.voltageLevel}
- 投运日期：【模拟】${2020 + (d.id.length % 5)}-0${(d.id.length % 9) + 1}-1${d.id.length % 9}

## 额定参数
${Object.entries(a).map(([k, v]) => `- ${k}：${v}`).join('\n')}

## 巡视要点
- 外观无异常，绝缘子清洁无破损
- 接头无过热变色，测温正常
- 操动机构无异响，储能指示正常
- 端子箱密封良好，无凝露`;
  writeDoc(`ledger-${d.id}`, `${d.name}台账`, '台账', [d.id], body);
});

// ---- 2) 缺陷：台账设备 + 每电压级前 2 台隔离开关 ----
const defectDevices = [
  ...ledgerDevices,
  ...byVl('Disconnector', '110kV').slice(0, 2),
  ...byVl('Disconnector', '35kV').slice(0, 2),
  ...byVl('Disconnector', '10kV').slice(0, 2),
];
const defectTypes = [
  ['机构渗漏', '2024-03', '操动机构液压油渗漏，油位下降', '更换密封件并补充液压油，渗漏点复检无异常'],
  ['接头发热', '2024-06', '红外测温发现母线侧接头温度偏高', '紧固螺栓并涂抹导电膏，复测温度恢复正常'],
  ['绝缘老化', '2023-11', '例行试验绝缘电阻下降', '加装除湿装置并安排择期停电检修'],
  ['分合闸异常', '2025-01', '合闸过程中出现合闸不到位', '调整机构连杆并校验行程开关，动作正常'],
];
defectDevices.forEach((d, i) => {
  const [kind, date, symptom, measure] = defectTypes[i % defectTypes.length];
  const body = `## 缺陷概况
- 设备名称：${d.name}
- 设备编号：${d.id}
- 发现时间：【模拟】${date}
- 缺陷类别：${kind}

## 现象描述
${symptom}。运行人员巡检时发现，初步判断为${kind}类隐患，已记入缺陷台账并列入处理计划。

## 处理措施
${measure}。处理后设备恢复正常运行，缺陷闭环。

## 结论
该缺陷已按规程完成消缺，后续加强巡视，未发现复发。`;
  writeDoc(`defect-${d.id}`, `${d.name}缺陷记录`, '缺陷', [d.id], body);
});

// ---- 3) 规程：公开标准条款摘录示例（注明出处，非完整原文）----
const rules = [
  ['断路器运行温度限值', '高压开关设备导电回路长期工作温度不应超过 75℃，接头处温升限值符合 GB/T 11022 要求。', 'GB/T 11022《高压开关设备和控制设备标准的共用技术要求》'],
  ['变压器巡检周期', '油浸式电力变压器日常巡视每周不少于一次，夜间巡视每月不少于一次，恶劣天气后应加强巡视。', 'DL/T 572《电力变压器运行规程》'],
  ['隔离开关接触电阻', '隔离开关主回路电阻测量值不应大于出厂值的 1.2 倍，触头接触应良好无过热。', 'DL/T 596《电力设备预防性试验规程》'],
  ['变压器绕组绝缘电阻', '绝缘电阻换算至同一温度下，其值不低于出厂值的 70%，吸收比不低于 1.3。', 'DL/T 596《电力设备预防性试验规程》'],
  ['断路器机械特性', '真空断路器合闸时间宜为 30~70ms，分闸时间宜为 20~50ms，分合闸同期性满足产品技术要求。', 'DL/T 403《12kV~40.5kV 高压真空断路器》'],
  ['架空线路巡检周期', '架空线路定期巡视每月至少一次，污秽区、易舞动区应缩短巡视周期。', 'DL/T 741《架空输电线路运行规程》'],
  ['设备巡视基本要求', '设备巡视应执行标准化巡视卡，发现异常及时录入缺陷系统并跟踪闭环。', '国家电网设备巡检通用规程（公开摘录示例）'],
  ['绝缘工器具试验', '绝缘杆、验电器等工器具应按规定周期进行工频耐压试验，合格方可使用。', 'DL/T 974《带电作业用工具、装置和设备使用的一般要求》'],
  ['有载分接开关维护', '有载分接开关动作次数达到规定值或运行中异常时，应进行检修与油务处理。', 'DL/T 574《变压器分接开关运行维修导则》'],
  ['SF6 气体湿度', '断路器 SF6 气体微水含量运行中不大于 300μL/L，新充气后不大于 150μL/L。', 'DL/T 596《电力设备预防性试验规程》'],
  ['接地装置电阻', '有效接地系统变电站接地电阻不宜大于 0.5Ω，非有效接地系统按入地短路电流校验。', 'DL/T 621《交流电气装置的接地》'],
  ['倒闸操作规则', '倒闸操作必须执行操作票制度，由两人进行，一人操作一人监护。', 'DL 408《电业安全工作规程（发电厂和变电所电气部分）》'],
];
rules.forEach((r, i) => {
  const [title, text, src] = r;
  const body = `## 条款摘录
${text}

## 出处
${src}（公开标准条款摘录示例，非完整原文，仅供作品演示使用）

## 适用说明
本条款用于指导对应设备的运行、巡视与试验工作，具体执行以最新有效版本为准。`;
  writeDoc(`rule-${(i + 1).toString().padStart(3, '0')}`, title, '规程', [], body);
});

console.log('corpus generated ->', corpusDir);
console.log('count by category:', JSON.stringify(written));
const total = written['台账'] + written['缺陷'] + written['规程'];
console.log('total docs:', total, '(target 30-50)');
