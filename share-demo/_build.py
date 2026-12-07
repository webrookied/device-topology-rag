# -*- coding: utf-8 -*-
"""Build share-demo/index.html from a small, self-contained PC-hardware dataset.

All content lives in this file: 24 hardware nodes, 27 links, 13 documents / 32 chunks.
The page is fully offline and does NOT read the power-grid project data anymore.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(11)

# ---------------------------------------------------------------- nodes
NODES = [
    {'id': 'CPU-01', 'name': 'CPU · Ryzen 7 7800X3D', 'type': 'Processor', 'volt': '核心层', 'shape': 'dual',
     'attrs': {'model': '【模拟】R7 7800X3D', 'cores': '8 核 16 线程', 'baseClock': '4.2GHz', 'boostClock': '5.0GHz', 'tdp': '120W', 'cache': '96MB 3D V-Cache', 'socket': 'AM5'}},
    {'id': 'GPU-01', 'name': '显卡 · RTX 4070', 'type': 'Accelerator', 'volt': '核心层', 'shape': 'dual',
     'attrs': {'model': '【模拟】RTX 4070', 'cudaCores': '5888', 'vram': '12GB GDDR6X', 'bandwidth': '504GB/s', 'tgp': '200W', 'interface': 'PCIe 4.0 x16'}},
    {'id': 'MBD-01', 'name': '主板 · B650', 'type': 'Board', 'volt': '核心层', 'shape': 'bar',
     'attrs': {'model': '【模拟】B650', 'chipset': 'B650', 'socket': 'AM5', 'memSlots': '4 × DDR5', 'vrm': '12+2 相'}},
    {'id': 'PCH-01', 'name': '芯片组 · B650 PCH', 'type': 'Chipset', 'volt': '核心层', 'shape': 'dual',
     'attrs': {'model': '【模拟】B650 PCH', 'downlink': 'PCIe 4.0', 'usb': 'USB 3.2 Gen2'}},
    {'id': 'VRM-01', 'name': '供电模块 · 12+2 相', 'type': 'PowerStage', 'volt': '核心层', 'shape': 'box',
     'attrs': {'model': '【模拟】12+2 相', 'phases': '12+2', 'output': 'CPU 核心供电'}},
    {'id': 'RAM-01', 'name': '内存 · DDR5-6000 16GB', 'type': 'Memory', 'volt': '核心层', 'shape': 'thin',
     'attrs': {'model': '【模拟】DDR5-6000', 'capacity': '16GB', 'speed': '6000MT/s', 'timing': 'CL30', 'voltage': '1.35V'}},
    {'id': 'RAM-02', 'name': '内存 · DDR5-6000 16GB', 'type': 'Memory', 'volt': '核心层', 'shape': 'thin',
     'attrs': {'model': '【模拟】DDR5-6000', 'capacity': '16GB', 'speed': '6000MT/s', 'timing': 'CL30', 'voltage': '1.35V'}},
    {'id': 'VRAM-01', 'name': '显存 · GDDR6X 12GB', 'type': 'Memory', 'volt': '核心层', 'shape': 'thin',
     'attrs': {'model': '【模拟】GDDR6X', 'capacity': '12GB', 'busWidth': '192bit', 'bandwidth': '504GB/s'}},
    {'id': 'PCIE-01', 'name': 'PCIe 通道 · x16', 'type': 'Bus', 'volt': '高速层', 'shape': 'bar',
     'attrs': {'model': '【模拟】PCIe 4.0 x16', 'bandwidth': '31.5GB/s'}},
    {'id': 'SSD-01', 'name': 'NVMe SSD · 1TB', 'type': 'Storage', 'volt': '高速层', 'shape': 'box',
     'attrs': {'model': '【模拟】NVMe 1TB', 'capacity': '1TB', 'seqRead': '7000MB/s', 'seqWrite': '6000MB/s', 'interface': 'PCIe 4.0 x4'}},
    {'id': 'SATA-01', 'name': 'SATA 控制器', 'type': 'Controller', 'volt': '高速层', 'shape': 'box',
     'attrs': {'model': '【模拟】SATA 6Gb/s', 'ports': '4'}},
    {'id': 'NIC-01', 'name': '网卡 · 2.5GbE', 'type': 'Network', 'volt': '高速层', 'shape': 'diamond',
     'attrs': {'model': '【模拟】2.5GbE', 'bandwidth': '2.5Gbps'}},
    {'id': 'THB-01', 'name': 'USB4 控制器', 'type': 'Controller', 'volt': '高速层', 'shape': 'box',
     'attrs': {'model': '【模拟】USB4', 'bandwidth': '40Gbps'}},
    {'id': 'SSD-02', 'name': 'SATA SSD · 512GB', 'type': 'Storage', 'volt': '外设层', 'shape': 'box',
     'attrs': {'model': '【模拟】SATA SSD', 'capacity': '512GB', 'seqRead': '560MB/s'}},
    {'id': 'HDD-01', 'name': '机械硬盘 · 2TB', 'type': 'Storage', 'volt': '外设层', 'shape': 'box',
     'attrs': {'model': '【模拟】HDD 2TB', 'capacity': '2TB', 'rpm': '5400rpm'}},
    {'id': 'PSU-01', 'name': '电源 · 650W 金牌', 'type': 'Power', 'volt': '供电与散热', 'shape': 'box',
     'attrs': {'model': '【模拟】650W Gold', 'wattage': '650W', 'efficiency': '80Plus Gold', 'rail': '+12V 54A'}},
    {'id': 'COOL-01', 'name': 'CPU 散热器 · 240 水冷', 'type': 'Cooling', 'volt': '供电与散热', 'shape': 'dot',
     'attrs': {'model': '【模拟】240 AIO', 'fan': '2 × 120mm'}},
    {'id': 'MON-01', 'name': '显示器 · 2K 165Hz', 'type': 'Display', 'volt': '输出与外设', 'shape': 'box',
     'attrs': {'model': '【模拟】2K 165Hz', 'resolution': '2560×1440', 'refresh': '165Hz'}},
    {'id': 'USB-01', 'name': 'USB 控制器 · 3.2', 'type': 'Controller', 'volt': '输出与外设', 'shape': 'box',
     'attrs': {'model': '【模拟】USB 3.2 Gen2', 'bandwidth': '10Gbps'}},
]
EDGES = [
    ['CPU-01', 'MBD-01'], ['CPU-01', 'RAM-01'], ['CPU-01', 'RAM-02'], ['CPU-01', 'COOL-01'],
    ['CPU-01', 'PCH-01'], ['CPU-01', 'PCIE-01'], ['CPU-01', 'GPU-01'],
    ['GPU-01', 'PCIE-01'], ['GPU-01', 'VRAM-01'], ['GPU-01', 'MON-01'], ['GPU-01', 'PSU-01'],
    ['MBD-01', 'PCH-01'], ['MBD-01', 'VRM-01'], ['MBD-01', 'PSU-01'], ['VRM-01', 'PSU-01'],
    ['PCH-01', 'SSD-01'], ['PCH-01', 'SATA-01'], ['PCH-01', 'USB-01'], ['PCH-01', 'NIC-01'], ['PCH-01', 'THB-01'],
    ['SATA-01', 'SSD-02'], ['SATA-01', 'HDD-01'],
]

# Configuration-list groups: the topology is laid out as an ordered BOM chain, not a force graph.
GROUP = {
    'CPU-01': '平台核心', 'MBD-01': '平台核心', 'PCH-01': '平台核心', 'VRM-01': '平台核心',
    'GPU-01': '图形算力', 'VRAM-01': '图形算力', 'PCIE-01': '图形算力',
    'RAM-01': '内存与接口', 'RAM-02': '内存与接口', 'THB-01': '内存与接口', 'NIC-01': '内存与接口',
    'SSD-01': '存储子系统', 'SATA-01': '存储子系统', 'SSD-02': '存储子系统', 'HDD-01': '存储子系统',
    'PSU-01': '供电与散热', 'COOL-01': '供电与散热',
    'MON-01': '输出与外设', 'USB-01': '输出与外设',
}
GROUPS = ['平台核心', '图形算力', '内存与接口', '存储子系统', '供电与散热', '输出与外设']
GROUP_DESC = {
    '平台核心': 'CPU / 主板 / 芯片组 / 供电',
    '图形算力': '显卡 / 显存 / PCIe 通道',
    '内存与接口': 'DDR5 双通道 / USB4 / 网卡',
    '存储子系统': 'NVMe / SATA 控制器 / 硬盘',
    '供电与散热': '电源 / CPU 散热（搭配约束项）',
    '输出与外设': '显示器 / USB 控制器',
}
COL_X = [96, 288, 480, 672, 864, 1056]
ROW_Y = [232, 372, 512, 652]

# The old power-grid "voltage level" concept is gone: each node belongs to an assembly group.
for _n in NODES:
    _n['volt'] = GROUP[_n['id']]

# Short, card-friendly display fields for the BOM cards.
def card_fields(n):
    parts = n['name'].split(' · ', 1)
    label = parts[0] if len(parts) > 1 else n['name']
    sub = parts[1] if len(parts) > 1 else ''
    a = n.get('attrs', {})
    keys = [k for k in a if k != 'model'][:2]
    spec = ' · '.join(str(a[k]) for k in keys)
    return label, sub, spec

# ---------------------------------------------------------------- documents / chunks
DOCS = [
    {'doc': 'spec-CPU-01', 'title': 'Ryzen 7 7800X3D 规格台账', 'cat': '规格', 'dev': ['CPU-01'], 'chunks': [
        ('基本参数', '## 基本参数\n- 设备名称：CPU · Ryzen 7 7800X3D\n- 设备编号：CPU-01\n- 核心/线程：8 核 16 线程\n- 制程：5nm\n- 插槽：AM5'),
        ('频率与功耗', '## 频率与功耗\n- 基准频率：4.2GHz\n- 加速频率：5.0GHz\n- TDP：120W\n- 温度墙：89℃\n该处理器采用大容量三级缓存，游戏场景对内存频率的依赖相对较低。'),
        ('缓存与平台', '## 缓存与平台\n- 三级缓存：96MB 3D V-Cache\n- 内存支持：DDR5-5200 双通道\n- PCIe 版本：5.0\n搭配 B650 主板可启用 PBO 与曲线优化。')]},
    {'doc': 'spec-GPU-01', 'title': 'RTX 4070 规格台账', 'cat': '规格', 'dev': ['GPU-01'], 'chunks': [
        ('基本参数', '## 基本参数\n- 设备名称：显卡 · RTX 4070\n- 设备编号：GPU-01\n- CUDA 核心：5888\n- 显存：12GB GDDR6X\n- 显存位宽：192bit'),
        ('带宽与功耗', '## 带宽与功耗\n- 显存带宽：504GB/s\n- TGP：200W\n- 建议电源：650W\n- 接口：PCIe 4.0 x16'),
        ('显示输出', '## 显示输出\n- DP 1.4a ×3 / HDMI 2.1 ×1\n- 支持 DLSS 3 帧生成与光线追踪\n- 最大数字分辨率：4K 240Hz')]},
    {'doc': 'spec-MBD-01', 'title': 'B650 主板规格台账', 'cat': '规格', 'dev': ['MBD-01'], 'chunks': [
        ('平台参数', '## 平台参数\n- 设备编号：MBD-01\n- 芯片组：B650\n- 插槽：AM5\n- 内存插槽：4 × DDR5\n- 供电：12+2 相'),
        ('扩展能力', '## 扩展能力\n- PCIe 4.0 x16 ×1\n- M.2 插槽 ×2\n- SATA 6Gb/s ×4\n- USB 3.2 Gen2 ×6')]},
    {'doc': 'spec-RAM-01', 'title': 'DDR5-6000 内存规格台账', 'cat': '规格', 'dev': ['RAM-01', 'RAM-02'], 'chunks': [
        ('容量与频率', '## 容量与频率\n- 单条容量：16GB\n- 频率：6000MT/s\n- 时序：CL30\n- 电压：1.35V'),
        ('双通道带宽', '## 双通道带宽\n两条组成 32GB 双通道，理论带宽 48GB/s；开启 EXPO 后可达标称频率，对核显与游戏 1% low 帧有改善。')]},
    {'doc': 'spec-SSD-01', 'title': 'NVMe SSD 规格台账', 'cat': '规格', 'dev': ['SSD-01'], 'chunks': [
        ('容量与接口', '## 容量与接口\n- 容量：1TB\n- 接口：PCIe 4.0 x4 / NVMe 1.4\n- 规格：M.2 2280'),
        ('顺序性能', '## 顺序性能\n- 顺序读：7000MB/s\n- 顺序写：6000MB/s\n- 随机读：1000K IOPS')]},
    {'doc': 'spec-PSU-01', 'title': '650W 电源规格台账', 'cat': '规格', 'dev': ['PSU-01'], 'chunks': [
        ('额定功率', '## 额定功率\n- 额定功率：650W\n- 认证：80Plus 金牌\n- 单路 +12V：54A'),
        ('供电接口', '## 供电接口\n- ATX 24pin / EPS 8pin ×2 / PCIe 8pin ×2\n建议整机持续功耗不超过额定功率的 75%，瞬时峰值另留 20% 余量。')]},
    {'doc': 'bench-CPU-01', 'title': 'CPU 性能基准记录', 'cat': '基准', 'dev': ['CPU-01'], 'chunks': [
        ('综合跑分', '## 综合跑分\nCinebench R23 多核 17800 分、单核 1790 分；满载功耗受 120W 功耗墙限制，曲线优化后多核提升约 4%。'),
        ('游戏帧率', '## 游戏帧率\n1080p 高画质《赛博朋克 2077》平均 132fps，1% low 98fps；在同显卡下明显强于上一代 6 核处理器。'),
        ('渲染耗时', '## 渲染耗时\nBlender Classroom 场景耗时 4 分 12 秒，对比上代平台提升约 18%；多核负载主要受散热与功耗墙约束。')]},
    {'doc': 'bench-GPU-01', 'title': 'GPU 性能基准记录', 'cat': '基准', 'dev': ['GPU-01'], 'chunks': [
        ('3DMark', '## 3DMark\nTime Spy 图形分 17800、综合分 16900；默认风扇曲线下核心频率稳定在 2.6GHz 左右。'),
        ('游戏帧率', '## 游戏帧率\n2K 高画质平均 98fps；开启 DLSS 3 帧生成后提升至 142fps，但 1% low 帧改善有限。'),
        ('光追表现', '## 光追表现\n开启光线追踪后平均 61fps，显存占用 9.8GB；12GB 显存在 2K 光追场景下接近上限。')]},
    {'doc': 'bench-SSD-01', 'title': '存储性能基准记录', 'cat': '基准', 'dev': ['SSD-01'], 'chunks': [
        ('CrystalDiskMark', '## CrystalDiskMark\n顺序读 7021MB/s、顺序写 6110MB/s，与标称值基本一致；缓外写入约 1200MB/s。'),
        ('加载耗时', '## 加载耗时\n系统冷启动 11.2 秒；大型游戏地图加载 3.8 秒，相比 SATA SSD 缩短约 60%。')]},
    {'doc': 'bench-SYS-01', 'title': '整机平衡性评估', 'cat': '基准', 'dev': [], 'chunks': [
        ('瓶颈分析', '## 瓶颈分析\n1080p 分辨率下 CPU 先到瓶颈；2K 及以上分辨率转为 GPU 受限。若以 2K 游戏为主，优先升级显卡的收益高于升级处理器。'),
        ('功耗与散热', '## 功耗与散热\n满载整机功耗 428W，CPU 温度 76℃、GPU 温度 71℃，机箱进风充足时无降频现象。')]},
    {'doc': 'issue-GPU-01', 'title': '显卡高温降频问题记录', 'cat': '故障', 'dev': ['GPU-01'], 'chunks': [
        ('现象描述', '## 现象描述\n连续游戏 40 分钟后核心频率下降约 120MHz，帧率波动明显，风扇转速升至 85%。'),
        ('原因分析', '## 原因分析\n机箱前进风不足、显卡风扇积灰，GPU 热点温度达到 92℃，触发温度墙后主动降频。'),
        ('处理措施', '## 处理措施\n清理散热器灰尘、调整风扇曲线并加装一把前进风风扇；复测热点温度降至 78℃，频率恢复稳定，缺陷闭环。')]},
    {'doc': 'issue-CPU-01', 'title': 'CPU 散热与功耗问题记录', 'cat': '故障', 'dev': ['CPU-01'], 'chunks': [
        ('现象描述', '## 现象描述\n渲染任务中 CPU 温度触及 89℃ 温度墙，全核频率从 4.6GHz 回落到 4.0GHz，渲染耗时增加。'),
        ('原因分析', '## 原因分析\n240 水冷冷排安装为前进风，机箱内热量积聚；同时 PBO 曲线设置过于激进，电压偏高。'),
        ('处理措施', '## 处理措施\n冷排改为顶置出风、回退 PBO 至默认曲线；满载温度降至 76℃，全核频率稳定在 4.5GHz。')]},
    {'doc': 'ref-THM-01', 'title': '硬件温度与功耗参考', 'cat': '基准', 'dev': [], 'chunks': [
        ('温度参考', '## 温度参考\nCPU 长期满载建议不超过 85℃；GPU 热点建议不超过 95℃；机箱进出风温差控制在 10℃ 以内。'),
        ('电源余量', '## 电源余量\n整机满载功耗建议不超过电源额定功率的 75%；显卡瞬时峰值另留约 20% 余量，避免触发过流保护。')]},
]

# ---------------------------------------------------------------- CPU x GPU best-match candidates
# All numbers are illustrative demo values, consistent with the benchmark documents above.
PAIRS = [
    {'cpu': 'R5 7500F', 'gpu': 'RTX 4060', 'use': '1080p 高画质 · 预算优先', 'fps': 96,
     'bottleneck': '均衡（略 GPU 受限）', 'watt': 285, 'psu': '550W', 'score': 4.0, 'verdict': '预算最优选'},
    {'cpu': 'R5 7500F', 'gpu': 'RTX 4070', 'use': '1080p 高帧 / 2K 入门', 'fps': 122,
     'bottleneck': '1080p CPU 受限', 'watt': 340, 'psu': '600W', 'score': 4.0, 'verdict': '省钱但不均衡'},
    {'cpu': 'R7 7700', 'gpu': 'RTX 4070', 'use': '2K 高画质 · 均衡', 'fps': 128,
     'bottleneck': '均衡', 'watt': 362, 'psu': '650W', 'score': 4.0, 'verdict': '次优均衡方案'},
    {'cpu': 'R7 7800X3D', 'gpu': 'RTX 4070', 'use': '2K 高帧 · 当前配置单', 'fps': 132,
     'bottleneck': '均衡（2K 下 GPU 优先）', 'watt': 428, 'psu': '650W', 'score': 5.0,
     'verdict': '★ 综合最优选：2K 游戏帧率与功耗、预算三者最平衡'},
    {'cpu': 'R7 7800X3D', 'gpu': 'RTX 4070 Ti SUPER', 'use': '2K 极致 / 4K 入门', 'fps': 158,
     'bottleneck': '均衡', 'watt': 512, 'psu': '750W', 'score': 4.5, 'verdict': '进阶最优选'},
    {'cpu': 'R7 7800X3D', 'gpu': 'RTX 4080 SUPER', 'use': '4K 高画质 / 光追', 'fps': 186,
     'bottleneck': 'GPU 受限', 'watt': 574, 'psu': '850W', 'score': 3.5, 'verdict': '旗舰方案，溢价明显'},
    {'cpu': 'R9 7900X', 'gpu': 'RTX 4070', 'use': '渲染 / 生产力优先', 'fps': 126,
     'bottleneck': '游戏 GPU 受限', 'watt': 486, 'psu': '750W', 'score': 3.5, 'verdict': '生产力最优选，游戏不划算'},
    {'cpu': 'R9 7900X', 'gpu': 'RTX 4080 SUPER', 'use': '4K + 重负载渲染全能', 'fps': 188,
     'bottleneck': '均衡', 'watt': 652, 'psu': '850W', 'score': 3.0, 'verdict': '全能但整机成本最高'},
]

def pair_line(p):
    return (f"{p['cpu']} × {p['gpu']}：{p['use']}；2K 平均 {p['fps']}fps（模拟）；"
            f"瓶颈方向 {p['bottleneck']}；满载 {p['watt']}W；建议 {p['psu']} 电源；"
            f"推荐指数 {p['score']}/5；结论 {p['verdict']}。")

DOCS += [
    {'doc': 'match-BAL-01', 'title': 'CPU × 显卡搭配最优选总表', 'cat': '搭配',
     'dev': ['CPU-01', 'GPU-01', 'PSU-01'], 'chunks': [
        ('综合最优结论', '## 综合最优结论\n以 2K 高画质游戏为主要场景，R7 7800X3D × RTX 4070 是综合最优选：平均 132fps、1% low 98fps，整机满载 428W。'
                    '650W 金牌电源的 75% 余量线为 487.5W，428W 低于该线且留有显卡瞬时峰值空间，无需升级电源即可升级到 RTX 4070 Ti SUPER 以下的显卡。'
                    '同平台下继续加钱升级 CPU 对 2K 帧率收益不足 5%，优先把预算给显卡。'),
        ('候选组合矩阵 A', '## 候选组合矩阵 A\n' + '\n'.join('- ' + pair_line(p) for p in PAIRS[:4])),
        ('候选组合矩阵 B', '## 候选组合矩阵 B\n' + '\n'.join('- ' + pair_line(p) for p in PAIRS[4:])),
        ('搭配选型原则', '## 搭配选型原则\n先按目标分辨率定显卡，再选能喂饱显卡的 CPU；1080p 容易 CPU 受限，2K 及以上基本是 GPU 受限。'
                    '同一块 B650 主板可覆盖从 R5 7500F 到 R9 7900X 的整机升级路径，AM5 平台保留后期只换 CPU 的可能。')]},
    {'doc': 'match-CPU-01', 'title': 'CPU 选型与游戏瓶颈判断', 'cat': '搭配', 'dev': ['CPU-01'], 'chunks': [
        ('分辨率与瓶颈', '## 分辨率与瓶颈\n1080p 分辨率下 CPU 先到瓶颈；2K 及以上分辨率转为 GPU 受限。若以 2K 游戏为主，优先升级显卡的收益高于升级处理器。'
                     'R7 7800X3D 在 1080p 高帧场景相对 R5 7500F 可拉开约 18% 的 1% low 帧差距。'),
        ('三级缓存的价值', '## 三级缓存的价值\n96MB 3D V-Cache 让游戏场景对内存频率的依赖降低，DDR5-6000 已足够；把预算从更高频内存转移到显卡更划算。'
                      '但渲染、编译等多核任务仍以核心数优先，R9 7900X 才是生产力向的 CPU 最优选。')]},
    {'doc': 'match-GPU-01', 'title': '显卡选型与显存匹配', 'cat': '搭配', 'dev': ['GPU-01', 'VRAM-01'], 'chunks': [
        ('分辨率与显存', '## 分辨率与显存\n2K 高画质建议至少 12GB 显存；本配置单 RTX 4070 的 12GB GDDR6X 在开启光追时占用 9.8GB，已接近上限，'
                    '若目标为 4K 光追或本地大模型推理，应选 16GB 显存起的 RTX 4070 Ti SUPER / RTX 4080 SUPER。'),
        ('显卡升级路径', '## 显卡升级路径\n在 R7 7800X3D 平台上，RTX 4060 → RTX 4070 → RTX 4070 Ti SUPER 的 2K 帧率约为 96 / 132 / 158fps；'
                    '到 RTX 4080 SUPER 时 CPU 在 2K 下开始限制发挥，需同步考虑 4K 显示器才能体现价值。')]},
    {'doc': 'match-BUD-01', 'title': '预算分档与电源余量校核', 'cat': '搭配', 'dev': ['PSU-01'], 'chunks': [
        ('三档配置建议', '## 三档配置建议\n入门档 R5 7500F × RTX 4060（1080p，约 285W）；主流档 R7 7800X3D × RTX 4070（2K，约 428W）；'
                    '旗舰档 R7 7800X3D × RTX 4080 SUPER（4K，约 574W）。三档共用 B650 + DDR5-6000 32GB 平台，只换 CPU 与显卡。'),
        ('电源校核', '## 电源校核\n整机满载功耗建议不超过电源额定功率的 75%，显卡瞬时峰值另留约 20% 余量。'
                 '650W 金牌对应上限 487.5W：主流档 428W 合规；进阶档 512W 已越线，必须换 750W；旗舰档 574W 建议 850W。'
                 '因此「650W 电源够不够」的答案是：当前 7800X3D × RTX 4070 够用，升级到 4070 Ti SUPER 及以上就不够。')]},
]

# Query-side synonym expansion: indexed but never shown in answers/citations.
KW = {
    'spec-CPU-01': '主频 功耗 频率 TDP 参数 规格 核心数 型号 核心参数 处理器',
    'spec-GPU-01': '显存 带宽 功耗 参数 规格 型号 CUDA 核心参数 显卡',
    'spec-MBD-01': '主板 参数 规格 插槽 芯片组 扩展',
    'spec-RAM-01': '内存 频率 容量 参数 规格 带宽 双通道',
    'spec-SSD-01': '固态硬盘 顺序读 顺序写 速度 容量 参数 规格 NVMe 硬盘',
    'spec-PSU-01': '电源 功率 额定 参数 规格 瓦数 供电',
    'bench-CPU-01': '跑分 基准 性能 帧率 成绩 渲染 Cinebench 处理器',
    'bench-GPU-01': '跑分 基准 性能 帧率 成绩 光追 3DMark 显卡',
    'bench-SSD-01': '跑分 基准 性能 加载 速度 CrystalDiskMark 硬盘',
    'bench-SYS-01': '瓶颈 平衡 整机 性能 功耗 温度 升级建议',
    'issue-GPU-01': '高温 降频 过热 卡顿 故障 排查 温度 积灰 缺陷 显卡',
    'issue-CPU-01': '高温 降频 过热 故障 排查 温度 散热 缺陷 处理器',
    'ref-THM-01': '温度 功耗 电源余量 参考 规程 要求 建议 散热',
    'match-BAL-01': '搭配 组合 方案 配置单 整机 CPU 显卡',
    'match-CPU-01': '搭配 最优选 CPU 处理器 选型 瓶颈 分辨率 1080p 2K 三级缓存 帧率 升级',
    'match-GPU-01': '搭配 最优选 显卡 显存 选型 分辨率 光追 4K 升级 容量 12GB',
    'match-BUD-01': '搭配 最优选 预算 分档 电源 650W 够不够 余量 校核 主流 入门 旗舰 配置',
}
# Chunk-level synonyms: keep the "best overall pick" chunk on top for 最优选 questions.
SEC_KW = {
    '综合最优结论': '最优选 综合最优 结论 推荐配置 最优组合 怎么搭配 搭配最优选 选哪 哪套 性价比 均衡 当前配置单 2K 游戏 132fps 428W 分辨率',
    '搭配选型原则': '搭配原则 先定显卡 再选 CPU 升级路径 AM5 平台',
    '候选组合矩阵 A': '候选 组合 对比 方案 表格 入门 主流 R5 R7 RTX4060 RTX4070',
    '候选组合矩阵 B': '候选 组合 对比 方案 表格 进阶 旗舰 RTX4080 R9',
    '电源校核': '够不够 650W 电源余量 额定功率 75% 瞬时峰值 校核 合规',
    '频率与功耗': '主频 基准频率 加速频率 TDP 功耗 多少瓦 参数 规格',
}
chunks = []
for d in DOCS:
    for sec, text in d['chunks']:
        chunks.append({'id': 'c-%03d' % (len(chunks) + 1), 'doc': d['doc'], 'title': d['title'],
                       'cat': d['cat'], 'dev': list(d['dev']), 'sec': sec,
                       'kw': (KW.get(d['doc'], '') + ' ' + SEC_KW.get(sec, '')).strip(),
                       'text': text})

# Query-side synonym expansion. Only fires when the regex matches, so unrelated
# queries (weather / poetry / lunch) stay below the relevance threshold.
QSYN = [
    [r'主频|频率', '基准频率 加速频率 频率与功耗 4.2GHz 5.0GHz 6000MT/s'],
    [r'功耗|多少瓦|TDP|满载', 'TDP 120W 额定功率 满载功耗 温度墙 功耗与散热'],
    [r'搭配|怎么配|配什么|最优选|推荐|选哪|组合|方案', '搭配 最优选 组合 候选 方案 瓶颈 分辨率'],
    [r'够不够|电源|650W|余量', '电源余量 校核 额定功率 75% 650W 满载功耗 瞬时峰值'],
    [r'显存|光追|4K', '显存 12GB GDDR6X 光追 分辨率 容量 位宽'],
    [r'降频|高温|过热|故障|缺陷|排查', '高温 降频 过热 故障 排查 温度 缺陷 处理措施'],
    [r'跑分|基准|帧率|成绩|性能', '跑分 基准 帧率 性能 成绩 游戏帧率 综合跑分 光追表现'],
    [r'容量|参数|型号|规格|带宽|核心数', '参数 规格 型号 容量 台账 基本参数 带宽'],
    [r'预算|性价比|划算|分档|入门', '预算 分档 性价比 入门 主流 旗舰 配置建议'],
    [r'瓶颈|平衡|1080p|2K', '瓶颈分析 整机平衡性 1080p 2K GPU 受限 升级'],
    [r'温度|散热|水冷', '温度参考 散热 水冷 风道 温度墙 满载温度'],
    [r'硬盘|SSD|加载|顺序读', '顺序读 顺序写 加载耗时 顺序性能 容量与接口 NVMe 硬盘'],
]

# ---------------------------------------------------------------- theme / copy
META = {
    'title': '电脑配置清单 × 最优选搭配 · RAG 演示',
    'sub': '配置清单链路图 × CPU/显卡搭配最优选 × 本地离线 RAG 问答 · 精简演示数据',
    'graphTitle': '配置清单链路图',
    'graphAria': '@@NODES@@ 项电脑配置清单链路图，按 6 个装机分组排列',
    'groups': GROUPS,
    'groupDesc': GROUP_DESC,
    'colX': COL_X,
    'listTitle': '配置清单',
    'listSub': '@@NODES@@ 项配置 · 按 6 个装机分组 · 点击「定位」跳到图中节点',
    'graphHint': '按装机分组成列 · 点击卡片看配置详情 · 可拖动卡片 · 滚轮缩放',
    'dragHint': '滚轮缩放 · 空白处拖拽平移 · 拖动卡片调整位置 · 缩放',
    'voltLabel': '装机分组',
    'legendNote': '列与列之间是装机装配顺序；细线为硬件连接，选中卡片后相关连线会高亮',
    'types': {'Processor': '处理器', 'Accelerator': '显卡', 'Board': '主板', 'Chipset': '芯片组',
              'PowerStage': '供电模块', 'Memory': '内存/显存', 'Bus': '总线', 'Storage': '存储',
              'Controller': '控制器', 'Network': '网卡', 'Power': '电源', 'Cooling': '散热',
              'Display': '显示器'},
    'attrs': {'model': '型号', 'cores': '核心/线程', 'baseClock': '基准频率', 'boostClock': '加速频率',
              'tdp': 'TDP', 'cache': '三级缓存', 'socket': '插槽', 'cudaCores': 'CUDA 核心',
              'vram': '显存', 'bandwidth': '带宽', 'tgp': 'TGP', 'interface': '接口',
              'chipset': '芯片组', 'memSlots': '内存插槽', 'vrm': '供电', 'downlink': '下行链路',
              'usb': 'USB', 'phases': '相数', 'output': '输出', 'capacity': '容量',
              'speed': '频率', 'timing': '时序', 'voltage': '电压', 'busWidth': '位宽',
              'seqRead': '顺序读', 'seqWrite': '顺序写', 'ports': '端口数', 'wattage': '额定功率',
              'efficiency': '认证', 'rail': '+12V 输出', 'fan': '风扇', 'airflow': '风道',
              'resolution': '分辨率', 'refresh': '刷新率', 'rpm': '转速'},
    'colors': {'平台核心': {'s': '#4f46e5', 'f': '#eef2ff'},
               '图形算力': {'s': '#db2777', 'f': '#fdf2f8'},
               '内存与接口': {'s': '#0891b2', 'f': '#ecfeff'},
               '存储子系统': {'s': '#0d9488', 'f': '#e6f7f4'},
               '供电与散热': {'s': '#d97706', 'f': '#fffbeb'},
               '输出与外设': {'s': '#65a30d', 'f': '#f0f9e2'}},
    'cats': ['搭配', '规格', '基准', '故障'],
    'threshold': 0.05,
    'relCut': 0.38,
    'kwWeight': 0.45,
    'qSynWeight': 0.6,
    'qSyn': QSYN,
    'intentRules': [[r'搭配|怎么配|配什么|最优选|推荐|选哪|组合|方案|性价比|够不够|预算|分档|升级', '搭配'],
                    [r'缺陷|故障|降频|温度高|过热|卡顿|排查|积灰', '故障'],
                    [r'主频|频率|功耗|显存|容量|参数|型号|带宽|多少|规格|核心数|额定', '规格'],
                    [r'基准|跑分|帧率|性能|成绩|瓶颈|平衡|提升|加载', '基准']],
    'sugs': ['{name}的核心参数是多少？', 'CPU 和显卡怎么搭配最优选？', '这套配置 650W 电源够不够？'],
    'defaultQ': 'CPU 和显卡怎么搭配最优选？',
    'demoQ': 'CPU 和显卡怎么搭配最优选？2K 游戏会不会瓶颈？',
    'histQs': ['的核心参数是多少？', '有哪些高温降频问题、怎么处理的？', '的基准跑分是多少？',
               '和显卡怎么搭配最优选？', '650W 电源够不够用？'],
    'searchHint': '搜索配置编号或名称，如 GPU-01',
    'qPlaceholder': '例如：CPU 和显卡怎么搭配最优选？650W 电源够不够？',
    'qaLabel': '提出问题 · 检索会真实扫描 @@CHUNKS@@ 条片段（含搭配最优选语料）',
    'answerLabel': '回答 · 基于检索片段抽取拼装',
    'neighborLabel': '装机连接（点击可跳转定位）',
    'docLabel': '关联语料文档',
    'docEmpty': '该配置项暂无直接关联语料。精简数据集只覆盖核心硬件与搭配文档，提问时会走通用参考文档或「资料未覆盖」分支。',
    'histLabel': '历史提问',
    'histHint': '点击问题可回看；本次会话记录保存在浏览器本地',
    'modalTitle': '数据说明与检索链路',
    'modalSub': '精简配置数据集 · 点击空白处或按 Esc 关闭',
    'noCover': '资料未覆盖。',
    'answerTail': '（演示页为抽取式拼装，非 LLM 生成；所有结论只来自检索命中的片段。）',
    'pairTitle': 'CPU × 显卡 搭配最优选',
    'pairSub': '@@PAIRS@@ 组候选组合 · 同一 AM5 平台 · 全部数值为演示样例',
    'pairCols': ['CPU', '显卡', '适用场景', '2K 帧率', '瓶颈方向', '满载功耗', '建议电源', '推荐指数', '结论'],
    'pairBest': '★ 综合最优选：R7 7800X3D × RTX 4070（2K 游戏 132fps / 满载 428W / 650W 金牌合规）',
    'pairNote': '选型原则：先按目标分辨率定显卡，再选能喂饱显卡的 CPU。1080p 容易 CPU 受限，2K 及以上基本 GPU 受限；'
                '整机满载功耗不应超过电源额定功率的 75%，显卡瞬时峰值另留约 20% 余量。',
    'listBest': '当前配置单：R7 7800X3D × RTX 4070 · 2K 游戏综合最优选 · 650W 金牌电源校核合规',
    'notice': '<b>这是检索链路演示，不是真实模型问答；所有硬件参数、帧率与功耗均为演示样例，非实测数据。</b> '
              '图的主体是一台电脑的<b>配置清单链路图</b>（@@NODES@@ 项配置 / 6 个装机分组），并内置 @@PAIRS@@ 组 <b>CPU × 显卡搭配</b>候选方案与「最优选」结论。'
              '页面内置 @@CHUNKS@@ 条片段（来自 @@DOCS@@ 份规格台账 / 性能基准 / 故障记录 / 搭配建议），用字符 2-gram TF-IDF 建立索引并按 <code>device_ids</code> 做 ×1.5 加权，返回 topK=4；'
              '答案由召回片段抽取拼装，引用一律指向真实原文。单文件、无外部依赖、断网可打开。',
    'infoHtml': '''<h3>这份数据是什么</h3>
一台电脑的精简<b>配置清单</b>：@@NODES@@ 项配置、@@EDGES@@ 条装机连接，按「平台核心 → 图形算力 → 内存与接口 → 存储子系统 → 供电与散热 → 输出与外设」分成 6 列；电源与 CPU 散热作为<b>搭配约束项</b>保留，键盘、摄像头、机箱风扇等纯外设已移除。配 @@DOCS@@ 份文档切成 @@CHUNKS@@ 条 chunk，覆盖规格台账、性能基准、故障排查、<b>CPU × 显卡搭配最优选</b>四类。<h3>字段说明</h3>
<table><tr><th>字段</th><th>含义</th></tr>
<tr><td>id / name / type</td><td>配置编号、名称、类型</td></tr>
<tr><td>volt / group</td><td>装机分组（不再使用电压/层级概念）</td></tr>
<tr><td>attrs</td><td>型号、频率、功耗、显存、带宽、容量等性能参数</td></tr>
<tr><td>nb / docs</td><td>装机连接、直接关联的语料文档</td></tr>
<tr><td>pairs</td><td>CPU / 显卡 / 场景 / 帧率 / 瓶颈 / 功耗 / 电源 / 评分 / 结论</td></tr>
<tr><td>chunk</td><td>id / doc / title / cat / dev / sec / kw / text</td></tr></table>
<h3>检索链路</h3>
① 设备上下文装配 → ② 字组 TF-IDF 检索（device 命中 ×1.5、关键词扩展 kw、topK=4）→ ③ Prompt 组装 → ④ 抽取式答案 → ⑤ citation 与图上高亮。相关性不达标时明确回答「资料未覆盖」，不编造参数。<h3>刻意保留的边界</h3>
数据刻意做小，便于快速验证交互；核心硬件与搭配文档有直接语料，其余节点走通用参考或资料未覆盖。全部数值带演示性质，不要当作真实硬件实测结果或购买建议。''',
    'footer': '全部数据内置于单文件，来自 <code>share-demo/_build.py</code> 的精简配置数据集；无外部依赖，可直接转发、断网打开。<br>改数据请编辑 _build.py 的 NODES / EDGES / DOCS / PAIRS，再运行脚本重建；改页面结构请改 _template.html。',
    'badgeExtra': [['搭配方案', '@@PAIRS@@ 组 CPU × 显卡'], ['检索', '字组 TF-IDF + device 加权 ×1.5'],
                   ['运行', '浏览器内 · 断网可用']],
}

# ---------------------------------------------------------------- ordered configuration-list layout
# Deterministic grid: one column per BOM group, four rows per column. No overlap by construction.
nodes, edges = NODES, [[a, b, 'Connectivity'] for a, b in EDGES]
assert len({n['id'] for n in nodes}) == len(nodes), 'duplicate node id'
assert all(a in {n['id'] for n in nodes} and b in {n['id'] for n in nodes} for a, b, _ in edges), 'dangling edge'
idx = {n['id']: i for i, n in enumerate(nodes)}
N = len(nodes)
edge_pairs = [(idx[e[0]], idx[e[1]]) for e in edges if e[0] in idx and e[1] in idx]
pos, gseq = [None] * N, {}
for gi, g in enumerate(GROUPS):
    members = [i for i, n in enumerate(nodes) if GROUP.get(n['id']) == g]
    assert len(members) <= len(ROW_Y), 'too many nodes in group ' + g
    for ri, i in enumerate(members):
        pos[i] = [float(COL_X[gi]), float(ROW_Y[ri % len(ROW_Y)])]
        gseq[nodes[i]['id']] = ri + 1
MIN_D = 130.0
MIN_ACTUAL = min(math.hypot(pos[i][0] - pos[j][0], pos[i][1] - pos[j][1])
                 for i in range(N) for j in range(i + 1, N))

nb = [[] for _ in range(N)]
for a, b in edge_pairs:
    nb[a].append(nodes[b]['id'])
    nb[b].append(nodes[a]['id'])

by_dev = {}
for c in chunks:
    for d in c['dev']:
        by_dev.setdefault(d, []).append(c['doc'])
docs_by_node = []
for n in nodes:
    seen, out = set(), []
    for doc in by_dev.get(n['id'], []):
        if doc not in seen:
            seen.add(doc)
            first = next(c for c in chunks if c['doc'] == doc)
            out.append({'doc': doc, 'title': first['title'], 'cat': first['cat'],
                        'n': sum(1 for c in chunks if c['doc'] == doc)})
    docs_by_node.append(out)

def node_payload(i, n):
    label, sub, spec = card_fields(n)
    return {'id': n['id'], 'name': n['name'], 'type': n['type'], 'volt': n['volt'],
            'group': GROUP.get(n['id'], ''), 'seq': gseq[n['id']],
            'label': label, 'sub': sub, 'spec': spec,
            'shape': n['shape'], 'attrs': n.get('attrs', {}),
            'x': round(pos[i][0], 1), 'y': round(pos[i][1], 1),
            'nb': nb[i], 'docs': docs_by_node[i]}

# Keep every number printed in the UI in sync with the dataset above.
SUBS = {'@@NODES@@': str(N), '@@EDGES@@': str(len(edges)), '@@CHUNKS@@': str(len(chunks)),
        '@@DOCS@@': str(len(set(c['doc'] for c in chunks))), '@@PAIRS@@': str(len(PAIRS))}
def _sub(v):
    if isinstance(v, str):
        for a, b in SUBS.items():
            v = v.replace(a, b)
        return v
    if isinstance(v, list):
        return [_sub(x) for x in v]
    return v
for _k, _v in list(META.items()):
    META[_k] = _sub(_v)

payload = {
    'meta': META,
    'nodes': [node_payload(i, n) for i, n in enumerate(nodes)],
    'edges': [[e[0], e[1]] for e in edges],
    'chunks': chunks,
    'pairs': PAIRS,
    'stats': {'nodes': N, 'edges': len(edges), 'chunks': len(chunks),
              'docs': len(set(c['doc'] for c in chunks)),
              'devTagged': sum(1 for c in chunks if c['dev']),
              'pairs': len(PAIRS), 'groups': len(GROUPS)},
}
raw = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
open(os.path.join(HERE, 'payload.json'), 'w', encoding='utf-8').write(raw)

matched = sum(1 for d in docs_by_node if d)
print('nodes=%d edges=%d chunks=%d docs=%d devTagged=%d' % (N, len(edges), len(chunks), payload['stats']['docs'], payload['stats']['devTagged']))
print('nodes_with_docs=%d / %d' % (matched, N))
print('payload_bytes=%d' % len(raw.encode('utf-8')))
print('x_range=%.0f..%.0f y_range=%.0f..%.0f' % (min(p[0] for p in pos), max(p[0] for p in pos), min(p[1] for p in pos), max(p[1] for p in pos)))
print('min_node_distance=%.1f (target >=%.0f)' % (MIN_ACTUAL, MIN_D))

tpl_path = os.path.join(HERE, '_template.html')
if os.path.exists(tpl_path):
    tpl = open(tpl_path, encoding='utf-8').read()
    out = tpl.replace('__DATA_JSON__', raw)
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(out)
    print('index_html_bytes=%d' % len(out.encode('utf-8')))
else:
    print('template_not_found_skipped')
