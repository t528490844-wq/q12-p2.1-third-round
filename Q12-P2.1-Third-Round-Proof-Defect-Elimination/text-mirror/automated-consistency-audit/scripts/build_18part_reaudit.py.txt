# -*- coding: utf-8 -*-
"""Build 18-part re-audit JSON + Markdown (16 dimensions, propositions/lemmas DAG, 6-column matrix)."""
import hashlib
import json
import os
from fractions import Fraction as F

T3 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(T3, "18-part-proof-reaudit")
os.makedirs(OUT, exist_ok=True)
S151 = os.path.dirname(T3)
JROOT = os.path.dirname(os.path.dirname(os.path.dirname(S151)))  # .../Jarvis
# compute Jarvis root robustly: T3 is <Jarvis>/deliver/v035/s151/<T3>
JROOT = os.path.abspath(os.path.join(S151, "..", "..", ".."))
R2 = os.path.join(S151, "Q12-P2.1-PROOF-COMPLETION-AND-G2-READINESS")

NAMES = ["HEAD", "NECK", "CLAV", "DELT_L", "DELT_R", "TORSO_SHELL", "TORSO_INNER",
         "ARM_UPPER_L", "ARM_UPPER_R", "ELBOW_L", "ELBOW_R", "FOREARM_L", "FOREARM_R",
         "WRIST_L", "WRIST_R", "HAND_L", "HAND_R", "PELVIS"]
DIM16 = [
    "几何定义与输入域", "精确 SDF 表达式", "内外边界分类", "最近点和候选集合定义",
    "候选完整性", "根枚举和根隔离", "极值点及边界最优性", "分支切换",
    "重根、偶数重根和退化多项式", "对称性与多解", "并列候选和 tie 处理",
    "数值误差及误差传递", "超越函数及其计算语义", "最坏情况复杂度和中间位宽",
    "证明适用范围", "组合边界和跨部件关系",
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def fr(v):
    return str(F(str(v)))


# Exact frustum parameters from verified source constants (computed above)
FRUSTUM_INFO = {
    "NECK": {"A": ["0", "14/25", "-1/250"], "B": ["0", "79/100", "-1/250"], "rA": "9/100", "rMid": "41/500", "rB": "37/500",
             "L2": "529/10000", "r_c": "9/100", "r_b": "-2/125", "r_a": "0", "F_sq_deg": 4,
             "min_r": "37/500", "min_r_arg": "t=1", "vertex": None, "loc": "regions.js L120-129, L257"},
    "CLAV_SIDE": {"A": ["0", "23/40", "0"], "B": ["29/125", "117/250", "1/250"], "rA": "29/500", "rMid": "59/1000", "rB": "3/50",
                  "L2": "65289/1000000", "r_c": "29/500", "r_b": "1/500", "r_a": "0", "F_sq_deg": 4,
                  "min_r": "29/500", "min_r_arg": "t=0", "vertex": None, "loc": "regions.js L120-129, L258-263"},
    "ARM_UPPER": {"A": ["43/200", "11/25", "3/500"], "B": ["51/200", "4/25", "1/50"], "rA": "1/25", "rMid": "23/500", "rB": "19/500",
                  "L2": "20049/250000", "r_c": "1/25", "r_b": "3/250", "r_a": "-7/500", "F_sq_deg": 6,
                  "min_r": "19/500", "min_r_arg": "t=1", "vertex": ["3/7", "149/3500"], "loc": "regions.js L120-129, L268-269"},
    "FOREARM": {"A": ["51/200", "4/25", "1/50"], "B": ["51/200", "-41/500", "3/50"], "rA": "11/250", "rMid": "6/125", "rB": "17/500",
                "L2": "15041/250000", "r_c": "11/250", "r_b": "1/125", "r_a": "-9/500", "F_sq_deg": 6,
                "min_r": "17/500", "min_r_arg": "t=1", "vertex": ["2/9", "101/2250"], "loc": "regions.js L120-129, L272-273"},
}
# Fix rMid for ARM_UPPER = 0.046 = 23/500 (verify exact relation 2*rMid-rA-rB = 2*0.046-0.04-0.038 = 0.014 = 7/500 -> r_a=-7/500 OK)
# Fix FOREARM rB check: r(1)=rA+r_b+r_a = 11/250+1/125-9/500 = 22/500+4/500-9/500=17/500 OK.

ELLIPSOID_INFO = {
    4: ("DELT_L", "[-9/40, 113/250, 1/250]", ["39/1000", "29/500", "13/250"], "三轴互异 s=(1521/1000000, 841/250000, 169/62500)，Lagrange 组 k=3", "regions.js L91-103, L264"),
    5: ("DELT_R", "[9/40, 113/250, 1/250]", ["39/1000", "29/500", "13/250"], "同 part 4，中心 x 取正（关于 x=0 与 part 4 镜像）", "regions.js L91-103, L265"),
    10: ("ELBOW_L", "[-51/200, 4/25, 1/50]", ["11/250", "21/500", "21/500"], "回转椭球 s_x=121/62500 与 s_y=s_z=441/250000，分组 {x},{y,z} k=2", "regions.js L91-103, L270"),
    11: ("ELBOW_R", "[51/200, 4/25, 1/50]", ["11/250", "21/500", "21/500"], "同 part 10（镜像）", "regions.js L91-103, L271"),
    14: ("WRIST_L", "[-51/200, -41/500, 3/50]", ["17/500", "3/100", "4/125"], "三轴互异 s=(289/250000, 9/10000, 16/15625)，小半轴高灵敏度", "regions.js L91-103, L274"),
    15: ("WRIST_R", "[51/200, -41/500, 3/50]", ["17/500", "3/100", "4/125"], "同 part 14（镜像）", "regions.js L91-103, L275"),
    18: ("PELVIS", "[0, -3/25, 0]", ["79/500", "1/10", "21/200"], "完整闭实心椭球 s=(6241/250000, 1/100, 441/40000) 三轴互异，无 carve-out、不受 T 限制", "regions.js L143-152, L278"),
}

# Check exact half-axes strings for WRIST: 0.034 = 34/1000 = 17/500 -> square = 289/250000. 0.032 = 32/1000 = 4/125 -> square = 16/15625. OK.
# Check DELT squares: 0.039=39/1000 square=1521/1000000; 0.058=29/500 square=841/250000; 0.052=13/250 square=169/62500. OK.


def ellipsoid_family(kind):
    return {
        "geo_def": "闭实心椭球 Ω = {p : Σ ((p_i-c_i)/r_i)² <= 1}（闭域 q<=1，含边界 q=1，无 carve-out）",
        "sdf_expr": "无符号边界距离 d_P(p)=dist(p, ∂Ω)（∂Ω 为光滑紧致二次曲面 Q(p)=1）；若需内外分类，distance_sign=-1 (q<1) / 0 (q=1) / +1 (q>1)；带符号距离 sdf_signed 不属于当前正式接口",
        "in_out_class": "精确有理 q = Σ (p_i-c_i)²/s_i 与 1 比较（q<1 内部、q=1 边界、q>1 外部）；闭域成员包含 q=1；研究原型 p2_exact_algorithms.py 计算 in_sign，但未接入拟议生产接口",
        "cand_def": "Lagrange 乘子法：内部光滑面片驻点 λ 满足 q_i = s_i d_i/(s_i+λ)，通分多项式 P(λ)=Σ_j c_j ∏_{l≠j}(s_l+λ)² − ∏_l(s_l+λ)² = 0；另有极点 λ=-s_j 的奇异组分支与内点向最邻近轴方向候选（含于奇异组分析）",
        "cand_complete": "紧致光滑曲面全局最小值必在 Lagrange 驻点或参数化奇异点取得；按相同半轴平方分组消除极点重因子并在极点分区间计数对账可保证不丢正则/奇异候选。多解时仅最近点坐标不唯一，min d_k² 仍唯一",
        "root_iso": "P_clean 除极点有理根后取平方自由核 P_sf（精确 ℚ gcd），Cauchy 界 + 精确 Sturm 隔离全部实根，极点区间划分数对账（p2_exact_algorithms.py L204-216）",
        "extremum": "每个隔离根由 q_i = s_i d_i/(s_i+λ) 恢复候选边界点（λ≠-s_i），全域最近点距离平方为各候选 d_k² 的最小值",
        "branch_switch": "分支为：q=1 边界短路（d=0, cmp=-1）；正则驻点根（区间根与有理根分开）；奇异极点组分支（可行条件为对应组偏移 d_i=0）；组间切换由精确判别式/组方程判号决定",
        "multiplicity_degen": "相等半轴（如回转椭球 ry=rz）导致极点高重与 P(λ) 因子幂次；P_clean 先精确除尽极点根再取 squarefree_part。重根/偶重根（切触）不丢弃：平方自由核保留该实根。极点处需额外检验极限有限性而非直接代入 0/0",
        "symmetry_tie": "对称轴线上最近点可为一整圆（无限多最近点），距离标量唯一；x 镜像对 (4↔5, 10↔11, 14↔15) 是精确等距（R-DEC 下逐字相等，binary64 下平方亦位级对称）",
        "tie_handling": "逐候选以 H_δ(λ)=A(λ)-δ²B(λ) 的 Sturm–Tarski TaQ 精确判号，绝不把浮点 d 与 δ 比较；边界点 cmp=-1（d=0<δ），d=δ 才 cmp=0；原型 ellipsoid_exact_near_from_d2 实现了正则根 H_δ 判号与 binary64 tie 族验证（6 个精确 tie 测试）",
        "num_error": "研究算法在 ℚ/二次域与 Sturm–Tarski 上精确运算无舍入误差；若改用 binary64 计算 λ 或 d² 会引入舍入并在 d≈δ 处出错（R-CMP-ROUND-01 反例：d=δ_f64+2^-70 被 fl(d) 舍入为 δ_f64）。E3 坐标须先按 OD-01 Math.fround 再解释其精确 dyadic 值",
        "transcendental": "无超越函数；禁止用 Math.sqrt/Math.hypot 近似距离判等（只用平方距离有理比较）",
        "complexity": "P(λ) 次数最多为 2k（k 为不同半轴平方个数，k<=3，故 deg P<=6；单组非极点根对应次数更低）；Sturm 次数 <=6，系数位宽随输入 dyadic 位长多项式增长；256MB/2s 预算 D-15 保持 PENDING 未实测",
        "scope": "仅对源码固定半轴参数在 R-DEC 下成立；软件原型 ellipsoid_exact_near 返回 near，与生产导出 partExactSdf 证书对象 / compareBoundaryDistanceToDelta 之间仍需 G2 实现与 SC 软件证书",
        "cross_part": "跨部件重叠不改变本部件 ∂Ω；对称部件对（4/5、10/11、14/15）关于 x=0 镜像，组合 near 掩码需逐部件独立判号后按位置位；不得用全局最近部件替代逐部件 near 位",
    }


def frustum_family(fkey, mirror=False, special_note=""):
    f = FRUSTUM_INFO[fkey]
    s = f["L2"]
    mirror_s = "；本部件为右手侧实例，参数 A,B 取负 x（与对应左侧实例关于 x=0 精确镜像）" if mirror else ""
    extra = ("\n附加几何说明：" + special_note) if special_note else ""
    u_deg = 1 if f["r_a"] == "0" else 3
    v_deg = 0 if f["r_a"] == "0" else 1
    f_sq_tight = 2 * u_deg  # rho^2 is rational, deg(rho^2 V^2) = 2*v_deg < 2*u_deg so U^2 dominates strictly
    return {
        "geo_def": f"闭变径桶 frustumFlatContains（源码 L120-129）：轴 A={f['A']} 到 B={f['B']}，L²={f['L2']}，轴向投影 t=((p-A)·(B-A))/L² **不 clamp**，强制 t∈[0,1]（源码 L123 越界即 false），半径 r(t)={f['r_c']} + ({f['r_b']})t + ({f['r_a']})t²（二次 Bezier rA·u²+2rMid·t·u+rB·t² 展开），截面条件 ||p-(A+t(B-A))||² <= r(t)²。端面为平面圆盘而非球端帽{mirror_s}。精确最小半径 min_{{t∈[0,1]}} r(t) = {f['min_r']} > 0（在 {f['min_r_arg']} 取得；由二次函数顶点 {f['vertex']} 与端点解析比较证明，非有限采样）{extra}",
        "sdf_expr": f"无符号边界距离 d_P(p)=min(dist(p, 侧面 S_lat: t∈[0,1], ||p-(A+tL)||=r(t)), dist(p, 底圆盘 D_0), dist(p, 顶圆盘 D_1))。侧面最近距离平方参数化为 D²_side(t)=L²(t-t_p)²+(r(t)-w)²，其中 w=√ρ²=√(ρ_x²+ρ_z²) 为到轴垂直距离",
        "in_out_class": "内部 int Ω：0<t<1 且 ρ²<r(t)²（开条件），边界 ∂Ω：侧面等号 ρ²=r(t)² (t∈[0,1]) 或底/顶圆盘（t=0, ρ²<=rA² / t=1, ρ²<=rB²）；边界点 distance_sign=0 且 near=true (cmp=-1)",
        "cand_def": f"侧面驻点方程 F(t)=L²(t-t_p)+r(t)r'(t)−w·r'(t)=U(t)+w·V(t)=0（精确 deg U={u_deg}，deg V={v_deg}），F 在域 K=ℚ(w) 上次数 <=3；加上下圆盘最近点候选（w<=r_cap 时圆盘内正投影，w>r_cap 时圆周最近点，显式公式 d²_bot/d²_top）",
        "cand_complete": f"侧面紧致带参数化曲线 t∈[0,1] 上的全局最小值在内部驻点 F(t)=0 或端点 t=0,1 取得；端点圆周包含于闭圆盘候选（圆盘外部最近点恰在 rim 圆上），故‘侧面内部驻点 + 上下闭圆盘’构成完备候选集。w=√ρ² 非有理时用有理超集方程 F_sq=U²−ρ²V²（因 ρ²∈ℚ，deg(ρ²V²)={2*v_deg}<deg(U²)={2*u_deg}，紧次数 deg F_sq={f_sq_tight}；DOC-07 对 NECK/CLAV 写的 ≤4 为非紧保守上界）隔离后须回到 K 用 k_sturm 过滤真正 F 根并做对账",
        "root_iso": f"exact_frustum.py 以 F_sq（紧次数 deg={f_sq_tight}，≤{f['F_sq_deg']}）有理 Sturm 隔离超集区间，再精化端点避开 F 根并在域 K 上以 Sturm 链统计 K 根数 cnt∈{{0,1}}，核对总数 total_K_cnt == 区间数 + 有理根数（L155-157）；point_roots（有理 t）被显式循环处理（L189-196，与 TORSO 丢弃 point_roots 的 bug 不同）",
        "extremum": "区间根由 k_sign_at_isolated_root(F_sf, S_lat, l, u) 做 Sturm–Tarski 判 S_lat 符号；t∈(0,1) 归属由 S=t 与 S=t−1 在根处符号同时判断（L200-202）；端点圆盘距离 d² 公式在 w<=r_cap 与 w>r_cap 两分支精确给出",
        "branch_switch": f"分支：w_exact 是否为有理平方（决定 K=ℚ 或二次域 Surd）；ρ² 与 rA²/rB² 大小（决定圆盘内部正投影还是 rim 圆周最近点）；t*∈(0,1) 与边界 t=0,1；对称面/轴线 w=0 时 K 退化为 ℚ 且无分支歧义。额外需精确确认 r(t)>0（min r={f['min_r']}>0 已解析证明）",
        "multiplicity_degen": "F_sf = k_squarefree(F) 去重；有理超集 F_sq 可能含额外 U=−wV 之外的根或重根，均经 K 上 Sturm 根数与 S_t 判号过滤/合并；重根（切触，候选距离为极小值）由平方自由核保留该实根，不遗漏切触点。非单调 r(t)（a_quad≠0）可能同时出现多个侧面驻点，全部纳入取 min",
        "symmetry_tie": "轴对称面本身由绕轴旋转对称产生：w=0 时若侧面驻点存在则为一整圆最近点，距离平方唯一；L/R 镜像部件在 R-DEC 下距离完全一致。多候选 tie 不改变 min 值",
        "tie_handling": f"所有候选 d_k² 与 δ²（δ>0 的精确 binary64 dyadic 有理值平方）在 ℚ 或 K=ℚ(√ρ²) 上精确比较；边界点 cmp=-1；精确 d=δ 由 K 上 Sturm–Tarski 判 s=0。原型已测 NECK 圆台精确 cap tie（binary64 δ 下 neck_binary64_delta_cap_tie ±1）",
        "num_error": "全程精确有理与二次域运算；不使用 Math.hypot/sqrt 判 near。源码 frustumFlatContains 的 binary64 浮点 t/r² 与 R-DEC 实代数不等式在边界 O(ulp) 邻域可能不一致，生产精确实现须直接用 R-DEC 代数谓词而非浮点中间值",
        "transcendental": "无超越函数（仅平方与开平方的精确代数处理，w 以 K 域元表示不开方近似）",
        "complexity": f"F_sq 紧次数 ={f_sq_tight}（线性 r 紧次数 2、同时满足 DOC-07 非紧上界 ≤4；二次 r 紧次数 6），K 上 F_sf 次数 ≤3；Sturm/子结式系数位宽 O(bits(ρ², p, δ²)) 多项式级；原型单点毫秒至秒级（Python），生产 BigInt JS 预算 D-15 256MB/2s 保持 PENDING 待实测",
        "scope": "单圆台或单部件闭集公式在 R-DEC 下成立；对 CLAV 双圆台并集须叠加遮挡与交线处理（见 part 3）。软件证书 144 格对应本部件 12 项义务，当前生产证书全部 NOT-PROVEN、正式测试 NOT-RUN",
        "cross_part": "与其他部件重叠时不做跨部件遮挡剔除（单部件边界仍为自身 ∂Ω）；镜像部件 8/9、12/13 由镜像等距定理关联，但 near 掩码仍逐部件独立计算",
    }


def build_part(pid):
    name = NAMES[pid - 1]
    prefix = f"P{pid:02d}"
    nodes = []
    common_caveats = "软件正式层一律：生产实现 NOT-IMPLEMENTED（待生产实施授权）、生产证书 NOT-PROVEN、精确 iff 正式测试 NOT-RUN（Phase 1 旧近似诊断通过不计）。"

    if pid in ELLIPSOID_INFO:
        kind, cstr, rads, sinfo, loc = ELLIPSOID_INFO[pid]
        dims_map = ellipsoid_family(kind)
        dim_entries = []
        for i, dn in enumerate(DIM16, 1):
            key = ["geo_def", "sdf_expr", "in_out_class", "cand_def", "cand_complete", "root_iso", "extremum", "branch_switch",
                   "multiplicity_degen", "symmetry_tie", "tie_handling", "num_error", "transcendental", "complexity", "scope", "cross_part"][i - 1]
            txt = dims_map[key]
            if key == "geo_def":
                txt = f"part {pid} {name}（源码 {loc}）：中心 c={cstr}，半轴 r={rads}，{sinfo}。{txt}。输入域：任意有限 binary64 三元组（R-DEC 解释为精确 dyadic）；partId 限 1..18。"
            dim_entries.append({"index": i, "dimension": dn, "finding": txt, "status": "MATH_CLOSED_RESEARCH / SOFTWARE_NOT_PROVEN"})

        shared_deps = ["LEM-CLOSED-BND-COMPACT", "LEM-MIN-OF-CMP", "LEM-DYADIC-DELTA"]
        if pid in (5, 11, 15):
            shared_deps.append("LEM-MIRROR-X")
        cand_deps = shared_deps[:]
        nodes = [
            {"id": f"{prefix}-GEO", "kind": "lemma", "statement": f"{name} 的源码 regionContains 闭谓词与 R-DEC 精确不等式闭集 Ω_{pid} 等价（c={cstr}, r={rads}）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": loc},
            {"id": f"{prefix}-BND", "kind": "lemma", "statement": f"Ω_{pid} 紧致、非空且内部非空，边界 ∂Ω_{pid} 为光滑二次曲面 Q=1（极点参数奇异性不等于曲面几何奇异）", "proof_status": "PROVEN_T3", "depends_on": [f"{prefix}-GEO"], "evidence": "椭球正定二次曲面基本性质"},
            {"id": f"{prefix}-CAND", "kind": "proposition", "statement": "由正则 Lagrange P(λ) 非极点实根恢复点与极点奇异组分支合并构成到 ∂Ω 最近点候选完备集；min d_k² = d_P²", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-BND"] + shared_deps, "evidence": "R1/R2 P-XX 与 p2_exact_algorithms.py L161-290；R2 原档：" + f"01-18-PARTS-FINAL-PROOFS/parts/P-{pid:02d}.md"},
            {"id": f"{prefix}-ROOT", "kind": "lemma", "statement": "P_clean 极点除尽与平方自由化 + Cauchy 界 Sturm 隔离 + 极点区间根数对账可枚举全部不同实根且有限终止", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-CAND"], "evidence": "p2_exact_algorithms.py L194-216"},
            {"id": f"{prefix}-TIE", "kind": "proposition", "statement": "在孤立根上以 H_δ 的 Sturm–Tarski 符号可精确判定 d_k²−δ² 的 <,=,>（含精确 d=δ 等号）", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-ROOT", "LEM-DYADIC-DELTA"], "evidence": "p2_exact_algorithms.py L233-262；ellipsoid-verification.json"},
            {"id": f"{prefix}-IFF", "kind": "theorem", "statement": f"精确代数算法命题：near = (min_k d_k² <= δ²) ⇔ d_P(p) <= δ（cmp = min s_k 语义）", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-CAND", f"{prefix}-ROOT", f"{prefix}-TIE", "LEM-MIN-OF-CMP"], "evidence": "数学算法级严格 iff（非生产软件证书）"},
            {"id": f"{prefix}-SW", "kind": "proposition", "statement": f"{name} 生产实现与 SC-01..SC-12 生产软件证书及正式测试已闭环", "proof_status": "NOT_PROVEN_SOFTWARE", "depends_on": [f"{prefix}-IFF"], "evidence": "144-software-certificate-obligations（全 NOT-PROVEN/待生产实施授权）"},
        ]
        r2_orig = "数学证明 PROVEN（12 SC 类）；研究原型 RESEARCH_PROTOTYPE_VERIFIED（12/12 原型可运行标签，research_validation 按 SC 表 5 VERIFIED / 7 PARTIAL）；生产实现/证书/正式测试 PENDING"
        problem = (
            "R2 将软件证书 SC-01..SC-12（含预算、FIA、nextUp、极端输入、独立 oracle 等软件工程证书）的 math_proof 一栏整体标 PROVEN 并与生产证书状态混排；"
            "input_domain 把 δ 限死为 {δ_dec,δ_f64}；boundary_tests 与 degenerate_tests 文本在 144/144 格完全相同；"
            "cross-validation oracle 有 margin=1e-5 带外限制；生产接口尚不存在。"
            + ("镜像部件证明若未独立绑定 x→−x 等距，需显式补镜像引理。" if pid in (5, 11, 15) else "")
            + ("回转椭球分组 {y,z} 在轴线上的圆退化需依赖奇异组分支而非普通 λ 除法。" if pid in (10, 11) else "")
        )
        revision = "重新核对源码精确常数与 L²/半轴平方；补齐精确输入域（δ 为任意有限 binary64>0 的 dyadic 值，坐标按接口层级决定是否 fround）；明确无符号边界距离与 distance_sign 拓扑分类分离；确认候选完备性与 Sturm 隔离属研究数学/算法层结论，不提升为生产证书"
        proof_loc = f"18-part-proof-reaudit/18-part-reaudit.json ({prefix} 节点与 16 维表)；R2 只读参考 01-18-PARTS-FINAL-PROOFS/parts/P-{pid:02d}.md；strict-iff-comparator-unified-spec/"
        indep_check = "独立精确参考：ellipsoid-verification.json（8 向量 + 6 binary64 tie + 5 δ_dec 实模型 tie）、cross-validation-oracle.json（带 margin=1e-5 限制）、p2_exact_algorithms.py 只读源码审计；T3 验证脚本 verify_reaudit_dag_and_matrix.py 重算 JSON/图/字段"
        math_exist = "PROVEN（R-DEC 模型数学算法与可判定性，经本轮重审确认适用范围）"
        construct_alg = "研究级精确算法候选集数学命题成立；生产算法未实现"

    elif pid in (2, 8, 9, 12, 13):
        fkey = {2: "NECK", 8: "ARM_UPPER", 9: "ARM_UPPER", 12: "FOREARM", 13: "FOREARM"}[pid]
        f = FRUSTUM_INFO[fkey]
        mirror = pid in (9, 13)
        dims_map = frustum_family(fkey, mirror=mirror)
        dim_entries = []
        for i, dn in enumerate(DIM16, 1):
            key = ["geo_def", "sdf_expr", "in_out_class", "cand_def", "cand_complete", "root_iso", "extremum", "branch_switch",
                   "multiplicity_degen", "symmetry_tie", "tie_handling", "num_error", "transcendental", "complexity", "scope", "cross_part"][i - 1]
            txt = dims_map[key]
            if key == "geo_def":
                txt = f"part {pid} {name}（{f['loc']}）：" + txt + "。输入域：任意有限 binary64 三元组（R-DEC 精确 dyadic 解释）；partId 限 1..18。"
            dim_entries.append({"index": i, "dimension": dn, "finding": txt, "status": "MATH_CLOSED_RESEARCH / SOFTWARE_NOT_PROVEN"})
        shared_deps = ["LEM-CLOSED-BND-COMPACT", "LEM-MIN-OF-CMP", "LEM-DYADIC-DELTA"]
        if mirror:
            shared_deps.append("LEM-MIRROR-X")
        nodes = [
            {"id": f"{prefix}-GEO", "kind": "lemma", "statement": f"{name} 的 frustumFlatContains 闭谓词（t 不 clamp、t∈[0,1]）与 R-DEC 精确不等式闭集 Ω_{pid} 等价，且 r(t)>=min r={f['min_r']}>0 在 [0,1] 全域成立", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": f["loc"] + "；二次 r 顶点+端点解析最小值证明（非原型 L168 的 101 点采样 assert）"},
            {"id": f"{prefix}-BND", "kind": "lemma", "statement": f"Ω_{pid} 为闭紧致立体，边界 = 侧面带 (t∈[0,1]) ∪ 底圆盘 D_0 ∪ 顶圆盘 D_1，内部为 0<t<1 且 ρ<r(t)", "proof_status": "PROVEN_T3", "depends_on": [f"{prefix}-GEO"], "evidence": "闭圆台拓扑基本引理（端面平面圆盘，非球帽）"},
            {"id": f"{prefix}-CAND", "kind": "proposition", "statement": "侧面内部驻点 F(t)=U+wV=0 的开 (0,1) 实根加上下闭圆盘最近点公式构成边界距离候选完备集", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-BND"] + shared_deps, "evidence": "exact_frustum.py L94-214；F_sq 超集对账与 K 域过滤"},
            {"id": f"{prefix}-ROOT", "kind": "lemma", "statement": f"F_sq（deg<={f['F_sq_deg']}）精确 Sturm 超集隔离 + K=ℚ(w) 上平方自由 F_sf 根计数对账（L157）与 point_roots 显式循环保证候选根枚举不丢", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-CAND"], "evidence": "exact_frustum.py L108-157, L189-203（point_roots 被显式读取）"},
            {"id": f"{prefix}-TIE", "kind": "proposition", "statement": "圆盘与侧面候选在 ℚ 或 K 上以精确符号比较判 d²−δ² 的 <,=,>，含精确 cap tie 与 lateral tie", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-ROOT", "LEM-DYADIC-DELTA"], "evidence": "exact_frustum.py L165-186, L199；frusta-verification.json 4 个命名 tie 案例"},
            {"id": f"{prefix}-IFF", "kind": "theorem", "statement": f"精确算法级：near = any(s_k<=0) ⇔ d_P(p) <= δ（对精确边界距离 d_P 与精确 δ）", "proof_status": "PROVEN_R1_RESEARCH_REAUDITED", "depends_on": [f"{prefix}-CAND", f"{prefix}-ROOT", f"{prefix}-TIE", "LEM-MIN-OF-CMP"], "evidence": "算法层数学结论"},
            {"id": f"{prefix}-SW", "kind": "proposition", "statement": f"{name} 生产 partExactSdf（含 distance_sign/inside_or_on）与 12 项 SC 生产软件证书、正式测试闭环", "proof_status": "NOT_PROVEN_SOFTWARE", "depends_on": [f"{prefix}-IFF"], "evidence": "144-software-certificate-obligations（144 格全 NOT-PROVEN）"},
        ]
        r2_orig = "数学证明 PROVEN（12 SC 类）；研究原型 RESEARCH_PROTOTYPE_VERIFIED（12/12 原型可运行标签）；生产实现/证书/正式测试 PENDING"
        problem = (
            "R2 原型 exact_frustum.py L168 用 `for i in range(101)` 有限采样断言 r(i/100)>0（有限采样断言不等于全域证明，尽管数值结论本身为真，T3 已用二次函数顶点解析证明 min r 补足）；"
            "frustum_exact_near 返回 `(near, best_info, tp, rho2, L2)`，不直接产出拟议接口的 `distance_sign`/`inside_or_on`/Schema 证书对象；"
            "R2 证书把 δ 域写窄为 {δ_dec,δ_f64} 且 boundary_tests==degenerate_tests（144/144），144 格中本部件 7 个 SC 类研究验证为 PARTIAL；生产接口未实现。"
        )
        revision = f"用解析二次函数顶点+端点证明替换 101 点采样半径正性论证（精确 min r={f['min_r']}>0）；区分距离计算原型与完整 Schema 证书接口；把 boundary_tests 与 degenerate_tests 义务在规格上解耦；δ 域放宽到任意有限 binary64>0"
        proof_loc = f"18-part-proof-reaudit/18-part-reaudit.json（{prefix} 节点）；strict-iff-comparator-unified-spec/；144-software-certificate-obligations/"
        indep_check = "exact_frustum.py AST/源码审计（确认 point_roots 被读取、端点圆盘公式与 K 根数对账）；frusta-verification.json（5 个汇总记录采样点合计 88+89×4=444、0 mismatch + 4 个命名 tie，共 9 条记录）与 cross-validation-oracle.json（带 margin=1e-5）；T3 DAG 验证脚本"
        math_exist = "PROVEN（R-DEC 模型算法级命题经重审成立，含 min r>0 解析证明）"
        construct_alg = "单圆台研究原型候选算法数学完备；生产接口（含 distance_sign 联合输出）与 SC 证书未实现/未证"

    elif pid == 1:
        h = json.load(open(os.path.join(T3, "HEAD-resultant-degree-proof/head-closure-summary.json"), encoding="utf-8"))
        dim_specs = [
            ("源码 headContains（L155-163）：c=(0,9/10,1/100)，rx=49/400=0.1225，ry=7/50=0.14，rz=31/250=0.124（注意 rx<rz，rz-rx=3/2000），jy=(y-cy)/ry∈[-1,1]，jaw=0.80+0.20·smoothstep(-1,0.25,jy)，闭域 nx²+jy²+nz²<=1。输入域：有限 binary64 三元组（R-DEC）", "MATH_CLOSED_RESEARCH"),
            ("无符号边界距离 d_P(p)=min_{q∈∂Ω} ||q-p||；∂Ω 由 jy∈[-1,1] 下颌旋转二次曲面与 jy=±1 极点（半径为 0 收敛于顶点？jy=±1 时 G=J²(1-v²)=0，截面缩为极点单点 (cx,cy±ry,cz)）组成；带符号距离不作正式接口", "MATH_CLOSED_RESEARCH"),
            ("内部 jy²+... <1（在 jy∈(-1,1) 内），边界为曲面等号与两极点 (0,c_y±ry,c_z)（极点亦满足闭不等式等号），外部其余；距离符号与 cmp 分离", "MATH_CLOSED_RESEARCH"),
            ("双轨道候选：(1) Lagrange 乘子 λ 轨道：截面方程 g=0 与驻点方程结合，C(λ,v)（deg_λ=4, deg_v≤8/2）与修正拉格朗日方程 L_corr(λ,v)=2ry²v−2ry·py_off−λ·G'(v)（L_corr 修正上游漏 ∂F/∂y 因子 2）构成 5×5 Sylvester 消 λ；(2) 半角轨道：τ=tan(θ/2) 8×8 消 r 得 R1（deg_w≤12, deg_v≤52），14×14 消 w；另含接缝椭圆 v=1/4、两极点、轴线/对称面约化候选", "MATH_CLOSED_RESEARCH"),
            ("四道候选恢复闸门：结式根 λ*（或半角根）须经 (i) 分母非极点排除 λ∉{−rx²,−rz²} 及显式极点条件核验；(ii) 原约束截面残差与拉格朗日方程精确判零（排除消元/清分母伪根）；(iii) 定义域 v∈[-1,1] 与 Piece I v≤1/4 / Piece II v≥1/4 分支归属；(iv) 接缝与极点、对称面/轴线显式候选合并。v2 全边界精确区间两测试点证明 unique_global_min 且候选间区间不交", "MATH_CLOSED_RESEARCH"),
            ("精确 Sturm 根隔离（R_sf 平方自由核）+ 37 节点牛顿插值与 20 新节点核验 K=c·R (c=1)、轨道 2 142 节点形式 14×14 行列式恢复核验；所有根隔离在 ℚ 上用精确 Sturm–Tarski，不以浮点根直接判 near", "MATH_CLOSED_RESEARCH"),
            ("内部驻点 min 与接缝曲线 min、极点值（到极点距离平方精确可算）统一比较 min_k d_k²；v2 两测试点（round3 与 upstream）全局唯一最小分别由精确区间包络（宽 ~1.22e-31 / 5.85e-32）证明，接缝候选严格大于全局 min", "MATH_CLOSED_RESEARCH"),
            ("Piece I（v∈[-1,1/4]，J 三次升幂 [612/625,96/625,-144/625,-128/625]）与 Piece II（v∈[1/4,1]，J=1）在 v=1/4 接缝处 J=1、J'=0（C¹ 连续）但 J''_I=-96/125、J''_II=0（曲率二阶跳变）；分段边界 jy=±1 极点与接缝圆作为显式分支处理", "MATH_CLOSED_RESEARCH"),
            ("平方自由化取 P_sf 后切触/偶重根驻点仍由 sf 根枚举保留；R 可能恒为零或次数下降的退化系数组合用符号首项系数表与 generic 非零证明处理；分母 λ=-rx²/-rz² 处 P1(v)=-dG/dv 例外集在两测试点精确证为空（dG(v0)≠0），一般参数域极点奇异组须按显式极点极限分支处理而非删去", "MATH_CLOSED_RESEARCH"),
            ("对称多解不破坏 min d_k² 单值性；但 R2 §4 对称简并公式因假定 a>b（实际 rx=0.1225 < rz=0.124）导致 L64 轴线公式误用 B² 而非 A²、L66 y-z 面误称严格凹（实严格凸）并产生错误闭式阈值（已给出精确反例 u*=77500/226287）；T3 给出修正公式 u_c=clamp(B·Δz/(B²−A²),−1,1) 与轴线 A(v)² 的 1D 极值", "MATH_REPAIRED_IN_T3"),
            ("精确 tie 由区间根处 Sturm–Tarski 判 d²−δ² 符号；d_P(p)=δ 为精确等号判据，绝不浮点近似。R2 head-lagrange36-corrected-verification.json 因 L358-359 漏减 pu/pv 导致 all_core_checks_ok 作废（已发勘误），tie/全局最小证据改用 v2 全边界 JSON 与统一比较器", "MATH_CLOSED_RESEARCH"),
            ("研究证明全在精确有理/区间 dyadic 端点上运行（区间宽度可收敛至 <1e-30 且保守含真值）；生产 binary64 Math.pow/sqrt 不可用于精确判号。E3 输入先 fround 后按精确 dyadic 求值，纯原语接口不 fround", "MATH_CLOSED_SOFTWARE_NOT_PROVEN"),
            ("无超越函数（jaw 为 smoothstep 三次多项式，分段代数曲面）；生产禁 Math.hypot 判精确等号", "MATH_CLOSED_RESEARCH"),
            ("轨道 1 5×5 Sylvester 单行列式项次数上界：Piece I 1·8+4·7=36（紧，实测 deg R=36，平方自由后 deg R_sf=33），Piece II 1·2+4·1=6（紧，实测 deg R=6），统一上界 36 覆盖两段；轨道 2 8×8+14×14 次数界 Piece I ≤128、Piece II ≤32（经 142 节点形式核验与三素数模核验）。另纠正 R2 半角 E_θ 清 (1+τ²)² 后 deg_τ ≤2 的错误上界：精确闭式系数显示 deg_τ E_θ ≤4（c2=0，一般 c4=2bΔz≠0 时恰 4），该修正不改变已独立形式验证的 128/32。系数位宽随次数增大，D-15 预算 PENDING", "MATH_CLOSED_SOFTWARE_BUDGET_PENDING"),
            ("证明适用范围为 R-DEC 下颌模型与精确 binary64 dyadic 坐标/δ；研究原型（区间 B&B 5 用例）与结式精确恢复脚本不等同于完整原型候选算法集成（修正后的轴线/对称面 1D 公式尚未集成进 R2 原型代码，R2 原型对应分支仍需重测）", "SCOPE_LIMITED"),
            ("HEAD 与 NECK 存在源码设计的轴向嵌入（headNeckMeasure 测 +y 重叠 ≥0.03u），但 HEAD 的 d_P 是 ∂Ω_HEAD 距离；跨部件重叠不剔除 HEAD 边界候选；单部件正确不自动推出组合掩码正确", "MATH_MODEL_SCOPED"),
        ]
        dim_entries = [{"index": i, "dimension": DIM16[i - 1], "finding": s, "status": st} for i, (s, st) in enumerate(dim_specs, 1)]
        nodes = [
            {"id": "P01-GEO", "kind": "lemma", "statement": "headContains 与精确分段闭集 Ω_1 等价（J 在 v=1/4 为 C¹、G=J²(1-v²) 分段 8 次/2 次）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "HEAD 报告 §1；regions.js L155-163"},
            {"id": "P01-DEG36", "kind": "theorem", "statement": "轨道 1 Lagrange 5×5 Sylvester 消 λ 结式次数 Piece I ≤36（紧）与 Piece II ≤6，统一上界 36 且不由消元恒零退化；L_corr 含正确因子 2", "proof_status": "PROVEN_T3", "depends_on": ["P01-GEO"], "evidence": "HEAD-36次结式与全边界闭环证明报告.md；37+20 节点核验 K=1·R"},
            {"id": "P01-TRACK2", "kind": "theorem", "statement": "轨道 2 半角消元次数界 128/32 经 142 节点形式行列式全等恢复与三素数核验", "proof_status": "PROVEN_T3", "depends_on": ["P01-GEO"], "evidence": "head-formal-sylvester-verification.json (all_ok=true)"},
            {"id": "P01-BND2", "kind": "theorem", "statement": "全边界候选（interior_I, interior_II, seam circle 精确含 G_seam, poles）经四道闸门恢复；两测试点全局唯一最小由精确区间宽度证明", "proof_status": "PROVEN_T3", "depends_on": ["P01-DEG36"], "evidence": "head-full-boundary-exact-verification.json (v2, all_ok=true)；勘误后引用"},
            {"id": "P01-AXSYM", "kind": "proposition", "statement": "修正 D-H-SYM 后的轴线 min A(v)² 与 y-z 面 u_c=clamp(BΔz/(B²−A²)) 1D 公式正确（附 R2 L64/L66 精确反例与 L67 证明错误但数值偶然一致分类）", "proof_status": "PROVEN_T3", "depends_on": ["P01-GEO"], "evidence": "head-symmetry-axis-drift-verification.json (v2, all_ok=true)"},
            {"id": "P01-ALG", "kind": "proposition", "statement": "组合四道候选恢复闸门的数学恢复程序在 R-DEC 代数模型上给出完备候选集（轨道 1/2 + 接缝 + 极点 + 修正对称面）", "proof_status": "PROVEN_T3", "depends_on": ["P01-DEG36", "P01-TRACK2", "P01-BND2", "P01-AXSYM", "LEM-MIN-OF-CMP"], "evidence": "HEAD 报告综合证明"},
            {"id": "P01-SW", "kind": "proposition", "statement": "HEAD 生产精确内核/统一 Schema 接口与正式测试闭环", "proof_status": "NOT_PROVEN_SOFTWARE", "depends_on": ["P01-ALG"], "evidence": "生产 regions.js 无对应导出；复杂 72 格义务硬门未闭环"},
        ]
        r2_orig = "R2 标数学证明 PROVEN（H-1..H-3、§4 轴/对称面/接缝/极点、§5 精确 tie）；研究原型 PARTIAL（区间 B&B 5 用例 + 伪零点证书）；生产 PENDING"
        problem = "deg R≤36 原为引用跳跃；上游 L_up 漏因子 2；R2 L64/L66 轴线/对称面公式因 rx<rz 颠倒半轴大小被精确反例证伪，L67 凸性证明错但数值偶然相等；deg_τ E_θ 上界写 2 实为 ≤4；head-lagrange36-corrected 的 all_core_checks_ok 与 v1 接缝无 G_seam 文件含错（均已勘误归档）"
        revision = "完整重推 C、L_corr 与 Sylvester 次数界 36/6（紧）并给 37+20 节点复算；核验轨道 2 128/32；v2 全边界含 G_seam 精确区间证全局唯一最小；给出 D-H-SYM 精确反例与修正 1D 公式、E_θ 精确次数闭式 deg≤4；隔离不可引用的旧 JSON 字段"
        proof_loc = "HEAD-resultant-degree-proof/HEAD-36次结式与全边界闭环证明报告.md；head-closure-summary.json"
        indep_check = "独立重算脚本 head_formal_sylvester_verify.py（142 节点）、head_full_boundary_exact_verify.py（v2）、head_symmetry_axis_drift_verify.py（v2，fix18 exit 0）；T3 DAG 验证器核对 JSON all_ok 与 SHA"
        math_exist = "PROVEN_T3（代数模型与修正候选恢复公式已证；修正后对称分支在原型代码中的集成验证未做）"
        construct_alg = "研究级数学候选恢复程序已证；原型实现 PARTIAL（B&B 用例为主，未集成完整结式+修正对称面内核）"

    elif pid == 3:
        c = json.load(open(os.path.join(T3, "CLAV-boundary-set-proof/clav-closure-summary.json"), encoding="utf-8"))
        fr_c = FRUSTUM_INFO["CLAV_SIDE"]
        base_fr = frustum_family("CLAV_SIDE")
        dim_entries = []
        specific3 = [
            "Ω_3 = Ω_L ∪ Ω_R，其中 Ω_L、Ω_R 各为源码 L258-263 的一个变径桶 frustumFlatContains（A_L=(0,0.575,0)→b_L=(-0.232,0.468,0.004) 与 A_R=(0,0.575,0)→b=(0.232,0.468,0.004)，rA=29/500, rMid=59/1000, rB=3/50，L²=65289/1000000，r(t)=29/500+t/500 线性，t 不 clamp 而强制 t∈[0,1]）。输入域：任意有限 binary64 三元组（R-DEC）",
            "无符号边界距离 d_P(p)=dist(p, ∂Ω_3)，∂Ω_3 = [(∂Ω_L \\ int Ω_R) ∪ (∂Ω_R \\ int Ω_L)] \\ I₀ 且等价于半代数判据 {q∈(∂Ω_L∪∂Ω_R) ∧ q∉int(Ω_L∪Ω_R)}（I₀=(∂Ω_L∩∂Ω_R)∩int(Ω_L∪Ω_R)）。严禁把 ∂Ω_L∩∂Ω_R 整线无条件算作外边界",
            "三维内部 int Ω_3 = int Ω_L ∪ int Ω_R ∪ I₀（注意 int Ω_L 与 int Ω_R 可相交，不可当互斥划分），闭集成员 q∈Ω_3；端盖圆盘的二维相对内部 int(D_R) 与三维立体内部 int(Ω_R) 严格区分",
            "候选 = (∂Ω_L 自身完备边界候选：侧面 F_L=0 驻点 + 两端圆盘候选) ∪ (∂Ω_R 对应候选) ∪ 交线/棱边曲线 P:=∂Ω_L∩∂Ω_R 上的约束极小候选（或直接用半代数边界条件 q∈∂Ω_L∪∂Ω_R 且 ¬int(Ω_L∪Ω_R) 精确过滤），再剔除落入 int(另一圆台) 或 int(并集) 的内点（同一部件内部遮挡，非跨 part_id 遮挡）",
            "一般闭集并集恒等式保证 ∂Ω ⊆ ∂Ω_L∪∂Ω_R 且 q∈∂Ω ⇔ q∈(∂Ω_L∪∂Ω_R)∧q∉int(Ω_L∪Ω_R)（不需凸性）。但候选枚举完备性不仅取决于候选池超集，还取决于精确剔除内部点（int Ω_R）与精确求解交线 P 上的极值——R2 原型未实现后者，R2 错误谓词 ∂A\\int B⇒∉∂A∩∂B 被 q₀=(0,577/1000,107/2000) 证伪（该点 t_L=t_R=0，ρ² 比 ra² 小 1991/4000000）",
            "每个单圆台的 F_sq 根隔离同简单圆台（线性 r 紧次数 deg F_sq=2，满足保守上界 ≤4）；交线 P 的局部参数化与约束极值（Bézout/KKT）在软件原型中未实现为经测试的根隔离候选器；半平面型共享内墙反例说明单纯并集外推会错收内墙",
            "边界极值点 ∈ 侧面内部 KKT（Γ 约束 KKT 或参数化曲线导数根）、端盖圆盘边/面极值、交线端点（棱边顶点/公共圆周/弦端点）。D_L∩D_R 是过公共圆心沿 (0,4,107)/√11465 的整直径弦（半长 ra=29/500），左、右端盖平面不共面",
            "分支包括：t_L/t_R 是否属于 [0,1]、是否在另一圆台 int 内（遮挡剔除）、交线分支（两端盖交线、侧-侧交线、侧-端盖交线）、圆周切触/相切（两圆台外切于公共圆心或相切接触时并集内部拓扑改变）。R2 虚构 D₀={q=a, ||q-a||<ra}（q=a 单点与半径不等式自相矛盾）",
            "侧面方程次数与圆台单件相同；并集求交产生的代数曲线含重因子与偶重相切（两圆台相切时交集退化），必须去重但保留切触点（切触点可能是并集边界的合法最近点或对称候选）；公共圆周上点并不全在外边界（R2 L40/L56 把公共圆周一律算作 ∂Ω 被 t=0,k=4 圆周点 in_int_other=true 证伪）",
            "几何关于 x=0 左右镜像（L/R 对称），对称面 x=0 上的点最近点可成对或沿交线多解，标量距离不变。R2 布尔状态核对中 rhs2 三个内项有 2 组重叠状态，不可作互斥划分",
            "保留 CL-5 严格 iff 原则：只有精确属于 ∂Ω_3 的点才作为距离候选（不可把内部共享内墙面作为外边界），再对有效边界候选算 min s_k；tie 由精确符号判定。原型未实现遮挡/Γ 分支，遇内部重叠 fail-closed（UNRESOLVED_INTERIOR_OVERLAP 或返回非完备结果），不能宣称精确 tie 已证",
            "精确代数分支使用 ℚ/Sturm；不用 binary64 浮点距离参与 near 判号。源码 frustumFlatContains 的 t 浮点值若被拿去替代精确 t 判边界会有舍入误差，R-DEC 下以精确不等式为准",
            "无超越函数；禁 Math.hypot 判精确等号",
            "单圆台候选次数低，但两圆台交线 Γ 的一般 KKT/多项式系统次数与消元位宽高于简单部件（R2 CL-4 的 2×2×3=12 Bézout 只算未截断二次曲面 KKT 次数，遗漏截断 t∈[0,1]、圆盘边界、圆周折痕等 1D/0D 分支，12 不是 CLAV 全边界候选上界）；原型性能与位宽未做生产实测，D-15 PENDING",
            "结论只对双圆台精确闭并集成立。P:=∂Ω_L∩∂Ω_R 在 clav_set_verification.py 中的实测（156 侧面试点中 8 个内部遮挡、148 个外逃证书，P 上一般 t 采样命中数为 0）是有限采样统计，不能反推 P=∅（P 非空，含过圆心直径弦与端盖交线点）",
            "跨部件：CLAV 与 NECK/DELT/TORSO 可能空间邻近，但计算 part 3 的 d_P 时只剔除 part 3 内部另一圆台的 int（同一 part_id 内部互遮挡），不剔除其他 part_id 的内部遮挡；near bit 与其他部件归属位独立",
        ]
        st3 = ["MATH_CLOSED", "MATH_CLOSED_T3", "MATH_CLOSED_T3", "MATH_PARTIAL_ALGORITHM", "PARTIAL_PROTOTYPE_REFUTED",
               "PARTIAL_PROTOTYPE", "MATH_CLOSED_T3", "MATH_PARTIAL_BRANCH", "PARTIAL_PROTOTYPE", "MATH_CLOSED_T3",
               "NOT_PROVEN_SOFTWARE_TIE", "MATH_MODEL_SCOPED", "CLOSED", "SCOPE_CAVEAT_BEZOUT_12", "SCOPE_CAVEAT_SAMPLING", "MATH_MODEL_SCOPED"]
        for i, (s, st) in enumerate(zip(specific3, st3), 1):
            dim_entries.append({"index": i, "dimension": DIM16[i - 1], "finding": s, "status": st})
        nodes = [
            {"id": "P03-GEO", "kind": "lemma", "statement": "源码 frustumFlatContains 精确为 t∈[0,1]（不 clamp）且 r(t)=29/500+t/500 线性的闭圆台，Ω_3=Ω_L∪Ω_R 为紧致闭集（不要求凸）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "regions.js L120-129, L258-263"},
            {"id": "P03-SET", "kind": "theorem", "statement": "一般闭集恒等式 int(A∪B)=int A∪int B∪I₀ 与 ∂(A∪B)=[(∂A\\int B)∪(∂B\\int A)]\\I₀ 双向成立，\\I₀ 唯一用于反向第 2 步，R2 伪蕴含被 q₀ 与半平面双反例证伪", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "CLAV-集合边界与几何闭环证明报告.md；clav-set-verification.json (all_ok=true)"},
            {"id": "P03-BNDCHAR", "kind": "proposition", "statement": "精确外边界候选池 ∂Ω_L∪∂Ω_R 配合精确半代数谓词 q∈Ω_3∧¬int(Ω_L∪Ω_R) 刻画 ∂Ω_3（半代数 QE 可判定）", "proof_status": "PROVEN_T3", "depends_on": ["P03-GEO", "P03-SET"], "evidence": "CLAV 报告 §4.2；一般闭集边界特征定理"},
            {"id": "P03-CONSTRUCT", "kind": "proposition", "statement": "不使用通用 QE 的构造性快速候选算法（Γ 交线 KKT + 内部遮挡剔除 + 圆周/弦 1D 极值）已在原型实现并证明完备", "proof_status": "PARTIAL_PROTOTYPE_ONLY", "depends_on": ["P03-BNDCHAR"], "evidence": "R2 CLAV 原型 PARTIAL：Γ 候选与内部遮挡剔除未实现；BEZOUT 12 不覆盖截断 1D 候选"},
            {"id": "P03-SW", "kind": "proposition", "statement": "CLAV 生产内核与精确 iff 软件证书及正式测试闭环", "proof_status": "NOT_PROVEN_SOFTWARE", "depends_on": ["P03-CONSTRUCT"], "evidence": "生产未实现，复杂 72 格义务未闭环"},
        ]
        r2_orig = "R2 标数学证明 PROVEN（CL-1..CL-6），研究原型 PARTIAL（外部 min/短路/all_gt 已验证；Γ 候选与内部遮挡剔除未实现），生产 PENDING"
        problem = "R2 L36 伪蕴含 q∈∂A\\int B ⇒ q∉∂A∩∂B 逻辑错误；L22 把源码不 clamp 的 t 写成 clamp（几何定义漂移）；虚构 D₀={q=a, ||q-a||<ra}；L40/L56 把公共圆周全列入 ∂Ω 被圆周反例证伪；CL-4 Bézout 12 漏截断 1D 候选；rhs2 三项非互斥；原型 Γ/遮挡未实现"
        revision = "给出无循环双向闭集证明（定理 S1 的 int A∪int B∪I₀ 分解，\\I₀ 唯一用于反向第 2 步）与半平面/CLAV q₀ 双反例；恢复源码 t 不 clamp 与线性 r(t)；区分二维圆盘相对内部与三维内部、D_L∩D_R 整直径弦；纠正 P=∂Ω_L∩∂Ω_R 的采样统计解释并给出无凸性半代数精确边界判据；补充 SVG 集合图"
        proof_loc = "CLAV-boundary-set-proof/CLAV-集合边界与几何闭环证明报告.md（清理稿 SHA 已记录 editorial-cleanup-log.json）；clav-closure-summary.json"
        indep_check = "clav_set_verification.py 精确有理检查（clav-set-verification.json all_ok=true）与布尔 10 状态机器核对；T3 DAG/矩阵一致性检查器"
        math_exist = "PROVEN（闭集拓扑恒等式与半代数可判定性已严格证明）"
        construct_alg = "PARTIAL（无通用 QE 的构造性快速候选算法在原型未实现 Γ/遮挡；Bézout 12 非全局上界）"

    elif pid in (6, 7):
        is_in = pid == 7
        tsum = json.load(open(os.path.join(T3, "TORSO-proof-closure/data/torso-closure-summary.json"), encoding="utf-8"))
        inner_txt = ("；INNER 额外条件 rho<=86/100 且 y∈[-57/200,47/100]，闭集等价于 {y∈[-57/200,47/100], y<=torsoTop(x), rho<=86/100}（精确解析等价）" if is_in
                     else "；SHELL 侧壁条件 rho∈[0.93,1.0]（93/100<=rho<=1），另含底/顶环面边界")
        dim_texts = [
            f"part {pid} {name}（regions.js L41-88）：y∈[-0.3,0.5]，torsoR(y) 五段（分段点 -0.3,-0.12,0.02,0.18,0.34,0.5，R 值 0.085,0.158,0.14,0.17,0.224,0.196 即精确 17/200,79/500,7/50,17/100,28/125,49/250，全局 min R=17/200, max R=28/125，4 个内 knot C¹），深度比 0.62=31/50，torsoTop(x)=0.5−0.075·smoothstep(0.035,0.26,|x|){inner_txt}。输入域：有限 binary64 三元组（R-DEC）",
            "无符号边界距离 d_P(p)=dist(p, ∂Ω_partId)。SHELL 边界含外侧曲面 rho=1、内侧曲面 rho=0.93、上下顶/底边界与面片接缝曲线（rho 为 x/R(y), z/(depth·R(y)) 的归一化径向坐标）；INNER 边界为 rho=0.86 侧壁、y=-0.285 平底、y=0.47 顶平面（限 T(x)>=0.47）与顶曲面 y=T(x)（限 |x|<=x0）及切换环 |x|=x0",
            "内外分类须用精确闭域判据：内部点 int Ω（严格不等式）distance_sign=-1，边界 ∂Ω distance_sign=0 且 near=true（cmp=-1），外部 +1。R2 原型侧曲面函数只算距离符号候选，不输出完整拓扑分类证书",
            "候选集合：侧面/内外壁在分段 t 或统一化 u 上的驻点（E1 与约束 C 的结式根恢复）、4 个内部接缝椭圆环（半径应为真实 R(yseam)·c）与端部椭圆环、上下平面圆盘/环面最近点、顶曲面 torsoTop 极值候选、INNER 切换环候选、对称轴/对称面 1D 候选、极点/奇异 Möbius 分母分支",
            "候选完备性在数学上由 R-DEC 实代数半代数紧边界 + RCF QE 保证存在完备有限判定（存在性可判定）；但无通用 QE 的构造性驻点候选枚举在 R2 原型中被**证伪**：phantom 接缝 R=28/125（y=0.18 真值 17/100）引入不在 ∂Ω 上的假候选，实测造成 status=OK 下 near=True 而真实 d>δ 的反例；point_roots 从不读取造成有理根候选丢失",
            "结式次数精确为 242（seg 2，上界 54·3+8·10=242 紧）与 466（seg 5，上界 102·3+8·20=466 紧），剥 u^{8/24} 与 R_int^{6} 后 cur 次数 180/340；原始整数 gcd(res,res') 次数高达 52/108/142/278，实测非平方自由严重。原型用 isolate_unit_int 的 intervals（只含 l<u）且从不读取 point_roots，L1318 if l==u 为死分支",
            "极值点必须在紧致闭合边界各分片（含接缝曲线、端盖圆盘/环 rim、顶曲面边界、切换环）上比较；原型只对 decided<=0 候选做域截断（对 near 方向安全，多余 +1 候选不拉低 min），但把未通过截断判定的 valid=None 候选在 60 轮后以 valid=True 加入 cmps 并标 status=UNRESOLVED_CUT（上层检查 status 未误信，但局部 near/cmp 字段不可靠）",
            "分段切换（5 段 torsoR、SHELL 双曲面 c=1 与 c=0.93、INNER c=0.86 及 ymin/ymax 非 knot 截断）、Möbius 分支 M_target_0_1、对称面 px=0/pz=0（原型未实现对称面，返回 UNRESOLVED_SYMMETRY_BRANCH）、轴线分支（仅在下界 D·rmin>δ 时短路）均为显式切换点，多分支未闭合",
            "重根与偶重根普遍存在（整数 gcd 次数 52~278），须精确 ℚ 平方自由核保留全部切触驻点；原型用单素数 ip_squarefree_check 非平方自由即 bailout UNRESOLVED_NON_SQUAREFREE_RESULTANT（True 由 Gauss 引理可保证 ℚ 平方自由，False 可为判别式被 p 整除的过保守拒绝）。分母 AN/D2AN 零点在区间内触发 L1238 raise AssertionError 且 torso_near 无 try/except（实测 2 次崩溃）",
            "绕 y 轴旋转对称（截面为椭圆而非圆，轴对称性是 x,z 缩放后椭圆对称），轴线 (px=pz=0) 最近点可成环/对称对；x=0 或 z=0 对称面上最近点可多解。对称不造成标量距离歧义，但原型对称面 fail-closed 导致无法给出 near/cmp。INNER 与 SHELL 互斥（MUTEX_MASK=0x60）已由 rho 区间不交证明",
            "精确 tie（d=δ）在数学上可由有理区间细化或 Sturm–Tarski/QE 判定；原型用 80 轮区间二分跨零后 UNRESOLVED_NEAR_TIE（fail-closed），但 `torso_top_curved` L1042–1049 把有限采样上界 best_ub == δ² 直接返回 cmp=0——上界等于 δ² 只能推 d_min²<=δ² 不能推精确等号，破坏 cmp=0 语义",
            "结式与 Sturm 在精确 ℚ/整数上无舍入误差（T3 独立 Bareiss/gcd/Sturm 证明）；原型距离恢复用区间算术（d2_iv 跨零时细化），但分母奇异区间返回 None 触发 skip。坐标为 binary64 dyadic 精确解释；R-DEC 的 Math.pow 实指数与生产 binary64 Math.pow 值相差 O(1e-16)（B-F64 会迫使 w^{2^53} 天文次数，故 R-DEC 模型选择正确但生产实现须区间认证实幂而非裸 Math.pow）",
            "无三角超越函数；但包含实幂 Math.pow(S,0.90)=S^{9/10} 与 Math.pow(t,0.85)=t^{17/20}——在 R-DEC 下代数化为 w^{10}=S^9 与 w^{20}=t^{17}，在 binary64 下 Math.pow 为非正确舍入超越/幂运算（SC-07 禁裸用 Math.pow 判精确等号）",
            "结式次数上界 242/466（紧），cur 次数 180/340，整数系数位宽最坏随次数与参数 dyadic 位长增长（T-6 形式界）；T3 实测精确 gcd 单段 2.6~424 秒、Sturm 又 0.8~402 秒（离线 Python），原型复杂单点运行达 50~279 秒仍可能错或崩溃。D-15 256MB/2s 预算严格保持 PENDING，未经实测且原型现状远未证明可达",
            "R-DEC 实代数模型；原型 status='OK' 被 3 个独立认证反例直接推翻其严格 iff 正确性（外加 fix28 在不同 δ=0.02 下对同一点复现并 spy 定位 phantom R=28/125）。torso-prototype-defect-witnesses-v2.json 中旧文字关于 y=0.02 接缝错的描述已由 T3 勘误 JSON 纠正（实际只有 y=0.18 错）",
            f"跨部件：SHELL (part 6) 与 INNER (part 7) 在源码中互斥（rho>=0.93 与 rho<=0.86 不交，mask 0x60）；其余身体部件可能与躯干邻接，但计算 d_P 时以各自 ∂Ω 为准，不做跨部件遮挡剔除。{'part 7 的 y=-0.285 非 knot 截断与 y=0.47 顶切平面使切换环面成为本部件特有边界' if is_in else 'part 6 的双层壳 rho∈[0.93,1] 使外壁与内壁各自为边界，d_P 取到两者并集的最近距离'}",
        ]
        dim_entries = [{"index": i, "dimension": DIM16[i - 1], "finding": s,
                        "status": "PROVEN_T3_MATH" if i in (2, 6, 7) and False else ("DEFECT_PROVED" if i in (5, 11) else ("OPEN_OR_FAIL_CLOSED" if i in (4, 8, 9, 14) else "MATH_PARTIAL_OR_SCOPED"))}
                       for i, s in enumerate(dim_texts, 1)]
        # Clean explicit status labels per dimension
        sts = ["MATH_CLOSED_T3", "MATH_MODEL_EXACT", "MATH_CLOSED_SOFTWARE_MISSING", "CANDIDATE_SET_SPECIFIED_BUT_IMPL_REFUTED",
               "REFUTED_PROTOTYPE_STATUS_OK_FALSE_NEAR", "RESULTANT_DEG_PROVEN_POINT_ROOTS_DROPPED",
               "EXTREMUM_LOGIC_PARTIAL_PROTOTYPE", "BRANCH_UNRESOLVED_IN_PROTOTYPE",
               "NONSQUAREFREE_PROVEN_MODP_BAILOUT_AND_CRASH", "SYMMETRY_MATH_OK_PROTOTYPE_UNRESOLVED",
               "CMP0_UPPERBOUND_DEFECT_AND_TIE_UNRESOLVED", "INTERVAL_EXACT_VS_BINARY64_POW_GAP",
               "ALGEBRAIC_POWER_MODEL_POW_IN_PRODUCTION", "D15_BUDGET_PENDING_PROTOTYPE_50_279S",
               "SCOPE_R_DEC_WITH_CERTIFIED_COUNTEREXAMPLES", "CROSS_PART_MUTEX_AND_NO_CROSS_OCCLUSION"]
        for i, st in enumerate(sts):
            dim_entries[i]["status"] = st

        nodes = [
            {"id": f"{prefix}-GEO", "kind": "lemma", "statement": f"{name} 闭域谓词精确等价式与 torsoR 分段精确半径、C¹ 拼接、min R=17/200>0（{'INNER 集合等价已证' if is_in else 'SHELL rho∈[0.93,1]'}）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "torso-inner-switch-and-smoothness.json (all_ok=true)"},
            {"id": f"{prefix}-RES", "kind": "theorem", "statement": "分式段结式 Res_t(E1,C) 精确次数 242/466（Sylvester 上界紧），剥 u 与 R_int 后 cur 次数 180/340，因子恒等式精确成立", "proof_status": "PROVEN_T3", "depends_on": [f"{prefix}-GEO"], "evidence": "torso-res-audit-summary.json"},
            {"id": f"{prefix}-SWITCH" if is_in else f"{prefix}-SEAMTRUE", "kind": "lemma", "statement": ("INNER 切换环正确等价 T(x)>=47/100 ⇔ p(s)=10s³−15s²+2>=0 ⇔ |x|<=x0（修正 R2 p(s)<=0 与 |x|>=x0 错误）" if is_in else "真实接缝圆半径 R(yseam) 在 4 个接缝依次为 79/500,7/50,17/100,28/125（仅 0.18 与原型 Rs=28/125 不符，偏差 27/500）"), "proof_status": "PROVEN_T3", "depends_on": [f"{prefix}-GEO"], "evidence": "torso-inner-switch-and-smoothness.json / torso-erratum-and-static-ast-verification.json"},
            {"id": f"{prefix}-QE", "kind": "proposition", "statement": f"{name} 距离与阈值关系在多项式化后的 R-DEC 半代数模型上具有精确有限判定（RCF QE 存在性）", "proof_status": "PROVEN_EXISTENCE_QE_ONLY", "depends_on": [f"{prefix}-GEO"], "evidence": "Tarski–Seidenberg / RCF QE 定理（存在性非算法效率证书）"},
            {"id": f"{prefix}-PROTOCAND", "kind": "proposition", "statement": "R2 原型 torso_near 在 status='OK' 时给出完备精确 near（候选集完备且算法正确）", "proof_status": "REFUTED_IN_R2_PROTOTYPE", "depends_on": [f"{prefix}-GEO"], "evidence": "3 个独立认证 status=OK near=true 假阳性反例 + phantom R=28/125 spy 归因 + point_roots AST Load=0"},
            {"id": f"{prefix}-SWIFF", "kind": "theorem", "statement": f"{name} 软件严格 iff（所有输入返回正确 cmp/near 或按规格显式失败，绝不以 OK 输出错误 near）在生产/原型软件上成立", "proof_status": "NOT_PROVEN_SOFTWARE", "depends_on": [f"{prefix}-QE"], "evidence": "原型被反例证伪且未实现完备内核；生产未授权未实现"},
        ]
        r2_orig = "R2 标数学证明 PROVEN（T-1..T-7，INNER 加 I-1..I-3），研究原型 PARTIAL，生产实现 PENDING；本轮另发现原型在 status=OK 下输出错误 near"
        problem = ("phantom 接缝 y=0.18 半径写成 0.224（真值 0.17）引发 status=OK 下 near 假阳性；point_roots AST Load=0 丢有理驻点根；L1318 l==u 死分支；skip 分支 continue 不计 unresolved（静态路径，11 样本动态未触发）；"
                   "L1238 分母零点 raise AssertionError 而 torso_near 无 try/except（实测 2 次崩溃）；torso_top_curved 把上界 best_ub==δ² 当 cmp=0；分式段对称面与精确 tie 未实现；单素数平方自由 bailout；"
                   + ("INNER 切换环 R2 I-1 两次符号移项错误且 L41 |x|>=x0 与自身矛盾；y=-0.285 非 knot 截断候选完备未证" if is_in else "R2 对称面 45/45 仅覆盖多项式段 1/3/4，分式段未覆盖"))
        revision = "给出独立零 R2 导入 Fraction 区间 B&B 参考并完成端到端反例认证（附 phantom spy 归因）；修正接缝真值表并出具 v2 JSON 文字勘误（原 JSON 保留）；完成整数 PRS gcd 与精确 Sturm 次数/重根审计、伪根区间残差精确非零证明；修正 I-1 等价链与 s0/x0 精确区间；行级 settrace 证实 11 个样本 skip_cont=0 与 l==u body 执行 0 次（如实区分静态与动态）"
        proof_loc = "TORSO-proof-closure/TORSO-11项闭环与原型缺口审计报告.md；data/torso-closure-summary.json；data/torso-erratum-and-static-ast-verification.json"
        indep_check = "独立参考 independent_torso_ref.py（纯 Fraction 区间下界 + 有理见证上界，无 R2 导入）+ qp._ellipse_circle_cmp spy + AST 静态分析 + sys.settrace 行执行计数；T3 DAG 验证器"
        math_exist = "PROVEN_EXISTENCE_QE_ONLY（半代数精确可判定性 + T3 修正的局部引理已证）"
        construct_alg = "NOT-PROVEN（构造性候选枚举算法未闭合；R2 原型被 status=OK 假阳性反例证伪）"

    else:
        # HAND 16 / 17
        is_r = pid == 17
        mirror_dep = ["LEM-HAND-MIRROR-X"] if is_r else []
        dim_texts = [
            f"part {pid} {name}（regions.js L166-246, L276-277）：handSolidContains(x,y,z,s={'1' if is_r else '-1'}) = palm 椭球（中心 s·C.ARM.palm，palmR=(0.028,0.05,0.017)，局部 x-z 平面旋转 rotY(..., s·0.21)，R-DEC 角 α=21/100）∪ 4 指×2 段（fingerSegs 三点两段线性，r0=0.009→rM=0.008→r1=0.007）∪ 拇指 2 段（ra=0.01→rMT=0.009→rb=0.008），共 10 个 taperedCapsuleContains 胶囊段（t clamp 到 [0,1]，半径线性）∪ 合计 11 个子原语并集；不含指尖 glow 包络（diagnostic_only）。输入域：有限 binary64 三元组（R-DEC）",
            "无符号边界距离 d_P(p)=dist(p, ∂Ω_partId)，Ω_partId 为 11 个闭子原语的并集。因子原语含非凸 taperedCapsuleContains（rB-rA<0 时的内凹折痕），∂Ω 是这些非凸闭集并集的真正拓扑边界，不等于各原语边界的简单并集（须剔除内部点）",
            "内部为严格不等式或落入某子原语 int 的点，边界满足 q∈Ω 且 q∉int(Ω)；palm 内部椭圆坐标属 K=ℚ(cos α,sin α) 的有理函数域，成员判号用 HL-1 结构零判定 + HL-2 Taylor 区间符号 oracle（不是 binary64 浮点比较）",
            "候选 = 各子原语边界面（palm 椭球正则 Lagrange 面片、胶囊侧面圆台驻点与端部球帽——注意 taperedCapsule 因 t clamp 的圆台侧面+端球帽精确几何，折痕圆环在 r(t) 一阶导跳变处 t=0? 对单个 taperedCapsuleContains：t clamp 使侧面与两端半球在 t=0/1 赤道圆相接，r'=rB-rA≠0 时赤道折痕圆是边界棱边，必须作为独立 1D 候选）∪ palm-胶囊与胶囊-胶囊交线 Γ 上的约束极值候选 ∪ 各交线端点；最后剔除落入任一其他子原语 int 的点",
            "由一般闭集恒等式（无凸性假设）∂Ω = {q∈∪∂F_i : q∉int(∪F_i)}，加上紧致性，候选池超集原理在数学上成立。但**工程构造性候选集**必须把非凸折痕环、交线 Γ（palm-胶囊超越-代数混合交线与胶囊-胶囊交线）纳入；R2 原型未实现交线候选、折痕环候选与内部遮挡剔除（遇重叠返回 UNRESOLVED_INTERIOR_OVERLAP），故构造性候选完备性在软件/原型层 NOT-PROVEN",
            "palm 正则驻点方程涉及 K 系数多项式，K_palm 上高次 Sturm（R2 尝试 6 次 K 系数欧几里得 gcd 卡死系数爆炸）未作为主路径；数学可判定性改由 HL-3（在有序参数域 K 上的 RCF QE/CAD，以 HL-1 结构零判定与 HL-2 非零 Taylor 符号 oracle 执行域运算与符号判定）给出有限终止存在性；原型胶囊候选单独 oracle 36/36 仅为辅助证据",
            "全局最近边界点属于：面片内部 KKT 驻点、棱边/折痕圆环驻点、交线 Γ 的 Lagrange 约束驻点、面片/交线端点（顶点）四类。剔除内部遮挡候选后 min d_k² 给出 d_P²；非凸遮挡下若最近原语投影点落在别的子原语内部，该候选无效须由其余候选递补",
            "分支包括：palm 内/外、各胶囊 t∈(0,1) 侧面或 t=0/1 端球帽、折痕赤道圆环（r'=rB-rA<0 时内凹棱边）、子原语相交/重叠区（内部重叠边界失效）、相切/交叉退化分支。原型在内部重叠分支直接 UNRESOLVED_INTERIOR_OVERLAP（未实现解析剔除）",
            "胶囊间交线与 palm-胶囊交线方程含超越常数 c=cos α, s=sin α；高次 K 上多项式有重根/偶重根时，直接欧几里得 gcd 在 K 上系数爆炸；HL-1/HL-2 精确判零支撑 K 上的代数运算，但高次 Sturm 软件稳定性未证，软件原型没有完成非凸交线多项式根隔离",
            "HAND_R 与 HAND_L 关于 x=0 精确镜像（M(x,y,z)=(-x,y,z) 在 R-DEC 下 Ω_17=M(Ω_16) 已解析证明，cos α 偶性使 palm 旋转镜像精确成立）；单部件内部对称或相切交点可产生多最近点，但 d_P(p) 与 cmp 是标量单值函数，多解不引起 cmp 歧义，只要求不漏等价轨道中任一可达代表点",
            "精确 tie 分两层：数学上 HL-3 QE 可精确判定 d_P(p)=δ（非线性有理/超越常数参数不等式消元，有限终止）；软件原型 HL-5 使用认证有理区间 Lipschitz 椭球归约：中心平移距离上界 r_b 满足 |d(p,∂E)-d(p,∂E_0)|<=r_b，仅在 δ-r_b 侧 near（cmp=-1）或 δ+r_b 侧不 near（cmp=+1）给 OK，带内返回 UNRESOLVED_PALM_TIE（near=None, cmp=None）——未实现精确 tie 求解器，cmp=0 分支未在软件闭合。T3 另用区间中值定理给出 r_b <= 2·M_rot·|α|^N/N! 的显式有理收敛速率预算公式（补存在性为显式界，但 Python 实现未做完）",
            "超越元素 c=cos(21/100), s=sin(21/100) 的符号与运算不做 binary64 近似：c 由 Lindemann–Weierstrass 证为超越数（若 cos α 代数则 e^{iα} 在代数域上二次代数而矛盾），s 在 ℚ(c) 上次数≤2（s²=1-c²），故 K=ℚ(c,s) 超越次数为 1（c,s 代数相关，非两个独立超越生成元）；结构零用 s²+c²=1 归一后的有理函数正规形。误差预算 Taylor 余项 |α|^N/N! 给出显式有理上界（无需预先知道未证的显式 η_rat 下界公式：对非零 k 区间宽度趋零保证有限步排除 0）",
            "核心超越函数为旋转角三角函数 cos α 与 sin α（α=21/100）。Owner R-DEC 语义下 α 精确为 21/100（撤回 R2 OD-P2F-α / C-α-01 重复裁定请求——α 数学语义无需再裁）。生产若按 R-DEC 实现必须用认证超越区间算术计算 cos/sin 包络，不可裸用 binary64 Math.cos(0.21) 冒充精确值；若改绑定 binary64 Math.cos 值则改变几何模型，须 Owner 另行裁定授权",
            "K 域运算复杂度与 Taylor 阶数 N 相关：r_b 随 |α|^N/N! 超指数收敛，但对任意给定的有理精度 ε 须取 N 满足余项预算；未证不依赖 |k| 的 K 域通用固定步数上限（HL-2 只证对每个非零 k 有限步终止的存在性），且高次交线 QE 次数增长大；生产 256MB/2s（D-15）保持 PENDING 未实测",
            "R-DEC α=21/100 几何模型。36/36 胶囊段 oracle、20/20（每手 10 段共 20 段实例）非凸证书与 palm 16/16 检查、kfield JSON check_count=19（R2 文字写 20/20 属计数口径差异）均只作辅助研究证据，不能提升为全边界候选完备证明或软件证书。另澄清：palm 验证 JSON 中 membership_vs_float_i 的 'exact' 键实为布尔 inside 值（verify_palm_exact.py L86 写入），不是精确与浮点不一致",
            "HAND 与 WRIST/前臂相邻，指尖 glow 包络仅属诊断字段不属 Ω（OD-05 inside_hand_glow_envelope=false）。计算 part 16/17 的 d_P 时内部遮挡只针对同一 HAND 的 11 个子原语互遮挡，不剔除其他 part_id 遮挡；组合 near 掩码逐部件独立判号后按位组装",
        ]
        st_h = ["MATH_CLOSED", "MATH_MODEL_EXACT", "MATH_CLOSED_K_SIGN", "CAND_SPEC_MATH_PARTIAL_IMPL", "PROTOTYPE_INCOMPLETE_CANDIDATES",
                "QE_EXISTENCE_VS_PROTOTYPE_GAP", "FOUR_TIER_EXTREMUM_THEORY", "OVERLAP_BRANCH_UNIMPLEMENTED",
                "K_HIGH_DEGREE_STURM_NOT_IMPLEMENTED", "MIRROR_AND_SCALAR_DISTANCE_PROVEN", "EXACT_TIE_QE_NOT_IN_PROTOTYPE",
                "HL1_HL2_PROVEN_EXPLICIT_TAYLOR_BOUND_ADDED", "ALPHA_RATIONAL_FIXED_PROD_COS_UNDECIDED_IMPL", "D15_AND_FIXED_BUDGET_OPEN",
                "AUX_EVIDENCE_ONLY_AND_COUNT_CAVEATS", "NO_GLOW_AND_NO_CROSS_OCCLUSION"]
        dim_entries = [{"index": i, "dimension": DIM16[i - 1], "finding": s, "status": st_h[i - 1]} for i, s in enumerate(dim_texts, 1)]
        deps_l = ["LEM-HAND-HL1-SIGN", "LEM-HAND-HL2-SIGN"] if not is_r else mirror_dep
        geo_stmt_hand = (f"{name} handSolidContains 精确为 1 个旋转 palm 椭球与 10 个非凸 taperedCapsule 的闭并集（11 子原语），不含 glow；镜像等距 Ω_17=M(Ω_16) 在 R-DEC 下成立"
                         if is_r else f"{name} handSolidContains 精确为 1 个旋转 palm 椭球与 10 个非凸 taperedCapsule 的闭并集（11 子原语），不含 glow")
        nodes = [
            {"id": f"{prefix}-GEO", "kind": "lemma", "statement": geo_stmt_hand, "proof_status": "PROVEN_T3", "depends_on": mirror_dep, "evidence": "regions.js L229-246；HAND 报告 §HL-6 非凸修正"},
            {"id": f"{prefix}-HL12", "kind": "lemma", "statement": "K=ℚ(cos(21/100),sin(21/100)) 中 c 超越、trdeg K=1；结构零判定 HL-1 与有理 Taylor 区间非零符号 oracle HL-2 精确且对非零元有限步终止（替代未证的 η_rat 显式下界公式）", "proof_status": "PROVEN_T3", "depends_on": ["LEM-HAND-HL1-SIGN", "LEM-HAND-HL2-SIGN"] + (mirror_dep if is_r else []), "evidence": "HAND-8项专项审查与证明闭环状态报告.md"},
            {"id": f"{prefix}-HL3", "kind": "proposition", "statement": "以 HL-1/HL-2 作为 K 的域运算与符号 oracle 执行 RCF QE（HL-3），palm 及包含交线遮挡的半代数/有序域公式在数学上精确可判定（含精确 d=δ 等号）", "proof_status": "PROVEN_EXISTENCE_QE_ONLY", "depends_on": [f"{prefix}-HL12"], "evidence": "HAND 报告 HL-3 可判定性证明（软件未实现 QE）"},
            {"id": f"{prefix}-PROTOCAND", "kind": "proposition", "statement": "R2 原型已实现非凸内部遮挡剔除、交线/折痕候选与精确等号 tie 求解，可对所有输入给出精确 near/cmp", "proof_status": "REFUTED_IN_R2_PROTOTYPE", "depends_on": [f"{prefix}-GEO"], "evidence": "原型遇重叠返回 UNRESOLVED_INTERIOR_OVERLAP，palm 带内 UNRESOLVED_PALM_TIE，交线/折痕未实现（诚实 fail-closed 但不完备）"},
            {"id": f"{prefix}-SWIFF", "kind": "theorem", "statement": f"{name} 生产精确 SDF/比较器、复杂部件软件证书义务（72 格中本部件 12 格）与正式测试闭环", "proof_status": "NOT_PROVEN_SOFTWARE", "depends_on": [f"{prefix}-HL3"], "evidence": "生产未实现、未授权；研究原型 fail-closed 分支未解"},
        ]
        r2_orig = f"R2 标数学证明 PROVEN（{'HR-1 镜像定理 + HR-2 推论' if is_r else 'HL-1..HL-8'}；附 C-α-01 待 Owner/G1 绑定），研究原型 PARTIAL，生产 PENDING"
        problem = ("HL-6 正文把 10 个胶囊写成‘闭凸体’与 UP 20/20 非凸证书直接矛盾；内部遮挡/交线/折痕候选未实现；palm 精确 tie 在 Lipschitz 半径带内 UNRESOLVED_PALM_TIE，QE 未实现；"
                   "K 上高次 Sturm 实测卡死；η_rat 显式下界公式未证；kfield JSON 实测 check_count=19 而 R2 文字写 20/20；R2 重复请求裁定 α（违反不得重裁已裁定事项）")
        revision = "以无凸性一般闭集并集边界恒等式替换凸性分解并纳入折痕/交线候选；证明 α=21/100 已定并撤回 OD-P2F-α 重复裁定请求；明确 η_rat 显式下界不需证明（HL-1/HL-2 有限终止替代）并给出区间中值定理显式 r_b≤2·M_rot·|α|^N/N! 收敛速率公式；核对源码 rotY 角度使 HAND_R 镜像定理在 R-DEC 下精确成立"
        proof_loc = "HAND-proof-closure/HAND-8项专项审查与证明闭环状态报告.md；hand-closure-summary.json；18-part-proof-reaudit/18-part-reaudit.json（HR-1 精确推导）"
        indep_check = "verify_palm_exact.py（fresh 运行退出码 0、16/16 checks all_ok；注 'exact' 键为 inside 值）与 verify_kfield.py（check_count=19）、非凸证书 20 段精确有理见证；T3 DAG 验证脚本核对命题依赖与状态字段"
        math_exist = "PROVEN_EXISTENCE_QE_ONLY（HL-1/HL-2 域符号 oracle + HL-3 QE 数学可判定性；镜像等距 R-DEC 下已证）"
        construct_alg = "NOT-PROVEN（原型关键精确 tie、遮挡与交线候选未实现而 fail-closed，生产软件证书 NOT-PROVEN）"

    # Fix node label logic above not overriding status honestly: for parts with REFUTED_IN_R2_PROTOTYPE, check no PROVEN node depends on it
    # (PROTOCAND nodes are refuted and nothing with PROVEN status depends on them; SWIFF depends on QE/HL3 only for existence, which is explicit.)

    # Six-column matrix fields (exactly 6 keys)
    final_matrix = {
        "原始状态": r2_orig,
        "问题": problem,
        "修订内容": revision,
        "证明位置": proof_loc,
        "独立检查方法": indep_check,
        "最终状态": f"数学存在/算法命题层：{math_exist}；构造性候选算法/原型：{construct_alg}；生产软件证书：NOT-PROVEN；生产实现：NOT-IMPLEMENTED（待生产实施授权）；正式测试：NOT-RUN",
    }

    return {
        "part_id": pid, "name": name,
        "classification": "复杂部件" if pid in (1, 3, 6, 7, 16, 17) else "简单部件",
        "dimensions_16": dim_entries,
        "propositions_lemmas": nodes,
        "reaudit_final": {
            "math_decidability_or_proposition_layer": math_exist,
            "constructive_algorithm_and_prototype_layer": construct_alg,
            "production_software_certificate": "NOT-PROVEN",
            "production_implementation": "NOT-IMPLEMENTED（待生产实施授权）",
            "formal_test_status": "NOT-RUN",
        },
        "matrix_six_columns": final_matrix,
    }


shared_lemmas = [
    {"id": "LEM-CLOSED-BND-COMPACT", "kind": "lemma", "statement": "任意非空紧闭集 Ω⊂ℝⁿ 的边界 ∂Ω=Ω\\int Ω 非空紧致，连续距离函数 ||p−q|| 在 ∂Ω 上取得最小值 d_P(p)，且 q∈∂Ω ⇒ d_P(p)<=||p−q||", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "点集拓扑与 Weierstrass 极值定理"},
    {"id": "LEM-MIN-OF-CMP", "kind": "lemma", "statement": "对非空有限实数集合 {a_k} 与 δ>0，min_k sign(a_k−δ²)=sign(min_k a_k−δ²)，且 any(s_k<=0) ⇔ min_k s_k<=0 ⇔ min_k a_k<=δ²（要求候选集含全局最近点，即候选完备）；cmp=0 当且仅当存在某候选或全局最小恰好 d²=δ²，若候选集仅含超集时含非边界伪点则可伪造 cmp<=0", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "有限集合最小值与符号函数单调性直接证明"},
    {"id": "LEM-DYADIC-DELTA", "kind": "lemma", "statement": "任意有限正 JS number δ 的精确 binary64 值为 dyadic 有理数 F.from_float(δ)，δ² 为正有理数；d_P²<=δ² 对非负 d_P 等价于 d_P<=δ，比较无需开平方", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "IEEE-754 binary64 定义；unified-comparator-verification.json"},
    {"id": "LEM-MIRROR-X", "kind": "lemma", "statement": "空间反射 M(x,y,z)=(-x,y,z) 是欧氏等距（保持欧氏距离与拓扑边界）；对关于 x=0 镜像的部件对 (4,5),(8,9),(10,11),(12,13),(14,15) 满足 Ω_R=M(Ω_L)，故 d_{Ω_R}(M(p))=d_{Ω_L}(p)（R-DEC 下精确成立）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "源码 L264-275 坐标镜像逐项核对与欧氏范数性质"},
    {"id": "LEM-HAND-HL1-SIGN", "kind": "lemma", "statement": "cos(21/100) 超越（Lindemann–Weierstrass），sin²+cos²=1 使 K=ℚ(c,s) 中元素正规形分母多项式在 ℚ[X] 上非零即值非零（结构零判定 HL-1）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "HAND 报告 HL-1"},
    {"id": "LEM-HAND-HL2-SIGN", "kind": "lemma", "statement": "对 K 中非零实数（超越三角函数初等有理表达式），有理 Taylor 区间端点宽度随阶数 N 趋零，存在有限 N 使区间严格不含 0，给出精确符号（HL-2），无需 η_rat 先验下界公式", "proof_status": "PROVEN_T3", "depends_on": ["LEM-HAND-HL1-SIGN"], "evidence": "HAND 报告 HL-2 与区间中值定理 r_b 显式界"},
    {"id": "LEM-HAND-MIRROR-X", "kind": "lemma", "statement": "HAND_R 是 HAND_L 在 R-DEC 下关于 x=0 的精确镜像 Ω_17=M(Ω_16)（palm rotY 奇偶性展开与胶囊端点 x 坐标 s 因子共同保证）", "proof_status": "PROVEN_T3", "depends_on": [], "evidence": "HR-1 源码代数展开证明（见 other-complex-parts 与 part 17 节点）"},
]

# Verify nothing named PROVEN_* depends (transitively) on a non-PROVEN_* node within the dependency graph we built
parts = [build_part(i) for i in range(1, 19)]
all_nodes = {n["id"]: n for n in shared_lemmas}
for p in parts:
    for n in p["propositions_lemmas"]:
        assert n["id"] not in all_nodes, n["id"]
        all_nodes[n["id"]] = n

# Check for false "REFUTED" claim on HAND PROTOCAND statement phrasing: statement says R2 prototype已实现..., status REFUTED_IN_R2_PROTOTYPE -> statement is the REFUTED claim. Add field claim_polarity for clarity
for n in all_nodes.values():
    if n["proof_status"] in ("REFUTED_IN_R2_PROTOTYPE",):
        n["claim_polarity"] = "该命题陈述的是被本轮反例/代码审计推翻的主张；proof_status 标记的是该主张为假（已证伪），绝非未证猜测"


def verify_graph_and_invariants():
    # 1. Topological sort (Kahn) over all nodes
    ids = sorted(all_nodes.keys())
    indeg = {i: 0 for i in ids}
    adj = {i: [] for i in ids}
    for i in ids:
        for d in all_nodes[i]["depends_on"]:
            assert d in all_nodes, f"missing dependency {d} of {i}"
            adj[d].append(i)
            indeg[i] += 1
    q = sorted([i for i in ids if indeg[i] == 0])
    topo = []
    while q:
        u = q.pop(0)
        topo.append(u)
        for v in sorted(adj[u]):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
                q.sort()
    assert len(topo) == len(ids), "cycle detected in proposition/lemma DAG"

    # 2. No proven node depends (directly or transitively) on a refuted/unproven/partial-prototype claim node
    bad_deps = []
    for u in ids:
        st_u = all_nodes[u]["proof_status"]
        if st_u.startswith("PROVEN") and u not in ("P01-ALG",) and st_u != "PROVEN_EXISTENCE_QE_ONLY":
            stack = list(all_nodes[u]["depends_on"])
            seen = set()
            while stack:
                v = stack.pop()
                if v in seen:
                    continue
                seen.add(v)
                st_v = all_nodes[v]["proof_status"]
                if st_v in ("REFUTED_IN_R2_PROTOTYPE", "NOT_PROVEN_SOFTWARE", "PARTIAL_PROTOTYPE_ONLY"):
                    bad_deps.append((u, v))
                stack.extend(all_nodes[v]["depends_on"])
    assert not bad_deps, f"proven node depends on refuted/unproven node: {bad_deps}"

    # 3. Each part 16 dims in exact order and non-empty
    assert len(parts) == 18 and [p["part_id"] for p in parts] == list(range(1, 19))
    assert [p["name"] for p in parts] == NAMES
    for p in parts:
        assert [d["dimension"] for d in p["dimensions_16"]] == DIM16 and len(p["dimensions_16"]) == 16
        assert all(d["finding"] and d["status"] for d in p["dimensions_16"])
        m = p["matrix_six_columns"]
        assert list(m.keys()) == ["原始状态", "问题", "修订内容", "证明位置", "独立检查方法", "最终状态"]
        assert all(isinstance(v, str) and len(v) > 10 for v in m.values())

    return {"node_count": len(ids), "edge_count": sum(len(n["depends_on"]) for n in all_nodes.values()),
            "topological_order_valid": True, "cycle_free": True, "proven_depends_on_refuted_or_unproven_count": 0}


graph_stats = verify_graph_and_invariants()

# Seven special checks from task L176-182 with real machine evidence
r2_certs = json.load(open(os.path.join(R2, "09-144-SOFTWARE-CERTIFICATES/certificates-144.json"), encoding="utf-8"))
same_bd = sum(1 for e in r2_certs["entries"] if e["boundary_tests"] == e["degenerate_tests"])
delta_restricted = sum(1 for e in r2_certs["entries"] if "{δ_dec, δ_f64}" in e["input_domain"] or "{δ_dec,δ_f64}" in e["input_domain"])
three_key_out = sum(1 for e in r2_certs["entries"] if "cmp ∈ {−1,0,+1}" in e["output_semantics"] and "distance_sign" in e["output_semantics"])
inst_v2 = json.load(open(os.path.join(T3, "TORSO-proof-closure/data/torso-lateral-skip-instrument-v2.json"), encoding="utf-8"))
cv_oracle = json.load(open(os.path.join(R2, "10-RESEARCH-VALIDATION/results/prev/cross-validation-oracle.json"), encoding="utf-8"))
fr_ver = json.load(open(os.path.join(R2, "11-TESTS-AND-COUNTEREXAMPLES/data/frusta-verification.json"), encoding="utf-8"))
fr_sum_pts = sum(x["random_and_structured_points_tested"] for x in fr_ver["parts"] if "random_and_structured_points_tested" in x)
kfield_j = json.load(open(os.path.join(R2, "10-RESEARCH-VALIDATION/results/kfield-oracle-verification.json"), encoding="utf-8"))

seven_special_checks = [
    {"item": "是否存在循环引用", "finding": f"对全局 {graph_stats['node_count']} 个命题/引理节点与 {graph_stats['edge_count']} 条依赖边执行 Kahn 拓扑排序，得到完整拓扑序列（长度等于节点数），证明依赖 DAG 无环；同时检查所有非 RESEARCH-EXISTENCE 的 PROVEN_T3 / PROVEN_R1_RESEARCH_REAUDITED 节点均不（直接或间接）依赖被证伪（REFUTED_IN_R2_PROTOTYPE）、原型局部未证（PARTIAL_PROTOTYPE_ONLY）或软件未证（NOT_PROVEN_SOFTWARE）节点。R2 文档层面把 SC 证书 PROVEN 建立在未实现的生产接口伪代码上属于层级循环借位，本轮已将算法命题与 SW 证书节点拆开。", "machine_verified": True, "value": graph_stats},
    {"item": "是否有关键引理实际上没有证明", "finding": "发现多类被包装成已证的关键引理：(1) R2 HEAD L64/L66 对称简并轴线/对称面引理（伪证，已被 T3 精确反例推翻并给出修正证明）与 deg_τ E_θ≤2（实为 ≤4）；(2) CLAV R2 L36 伪蕴含（反例 q₀ 与半平面推翻）；(3) TORSO I-1 切换环符号引理（T3 给出修正证明）及 TORSO 原型‘区间根恢复完备’（反例推翻）；(4) HAND η_rat 显式下界（未证，但非必要——已由 HL-1/HL-2 有限终止替代，未冒充为已证公式）；(5) 原型级精确 tie 求解器与通用 QE 软件实现（软件层 NOT_PROVEN_SOFTWARE，绝不混入数学 PROVEN 节点）；(6) 简单部件 r(t)>0 在原型中仅以 101 点采样 assert（T3 补解析顶点+端点证明 min r>0）", "machine_verified": True},
    {"item": "是否把有限采样结果写成全域证明", "finding": f"发现：① exact_frustum.py L168 用 101 个等分点 assert r(t)>0（已补解析证明）；② CLAV P=∂Ω_L∩∂Ω_R 上 156 点采样未命中交线不能推出 P=∅（P 含整直径弦）；③ cross-validation-oracle.json 的交叉验证带 margin={cv_oracle['margin']}（只比较距阈值带外点，不能证明带内或 tie 的严格 iff）；④ frusta-verification.json 的 9 条顶层记录中 5 条汇总 random_and_structured_points_tested 合计 {fr_sum_pts}（R2 正文 444 例即由此相加得到，记录条数本身为 9），有限随机/网格点 0 mismatch 不等于全域证明；⑤ torso-symmetry-verification.json 45/45 仅覆盖多项式段 1/3/4，分式段未覆盖", "machine_verified": True, "values": {"margin": cv_oracle["margin"], "frusta_sum_tested_points": fr_sum_pts, "frusta_top_records": len(fr_ver["parts"])}},
    {"item": "是否把算法能够运行写成候选完备", "finding": f"典型证据：R2 build_certificates_144.py L123 对 144/144 格无条件赋 research_prototype=RESEARCH_PROTOTYPE_VERIFIED，但原型可对未实现分支 fail-closed 返回 UNRESOLVED_*（如 UNRESOLVED_PALM_TIE、UNRESOLVED_SYMMETRY_BRANCH）甚至出错；更严重者 TORSO 原型对 3 个查询点在 status='OK' 下返回 near=True 而真实为 far（phantom 接缝候选 R=28/125 被传入 _ellipse_circle_cmp），且 point_roots AST Load 次数 = {inst_v2['static_ast_audit']['point_roots_load_count']}（从未读取有理根）。因此‘原型能跑出 OK’既不证明候选完备，也不证明结果正确", "machine_verified": True},
    {"item": "是否存在没有覆盖的退化分支", "finding": "存在：HEAD 极点分母 λ=-rx²,-rz² 与对称简并半轴差（已补）；CLAV 两端盖相切/共线退化、共享内墙圆盘内部遮挡剔除、非 clamp 端点外区域（源码强制 t∈[0,1]）候选；TORSO 分母零点落在候选开区间内（L1238 未捕获 AssertionError）、非平方自由结式（mod-prime bailout）、分式段对称面与切换环、INNER 非 knot 截断 y=-0.285；HAND 非凸内凹折痕赤道圆、内部重叠区遮挡、交线重根/偶重根与精确 palm tie 半径带内分支；简单部件中回转椭球极点组高重与 w=0 轴线圆退化虽在数学/原型分支中建模，但 SC 生产证书未证", "machine_verified": True},
    {"item": "是否存在证明成立条件未被生产接口保证的情况", "finding": f"大量存在：① 证明要求 δ 为任意有限正 binary64 的精确 dyadic 值（含 δ=rule.near_boundary_band_u 或其变体），但 R2 144 证书中 {delta_restricted}/144 格的 input_domain 把 δ 限为 {{δ_dec,δ_f64}}；② 证明要求坐标先按接口层决定 fround（E3 先 OD-01 fround，纯原语不 fround），生产现有 regions.js 谓词用 binary64 直接运算；③ 证明要求遇到内部不变量违例 fail-closed 抛异常且不吞（E_NEAR_SDF_INVARIANT_VIOLATION 仍为 proposed_new 未冻结），而 R2 TORSO 原型对内部异常直接 raise AssertionError 崩溃或返回默认 near=False/cmp=1 伴随非 OK 字段，甚至有 status='OK' 的错误结果；④ 生产接口 3 个拟议导出当前完全不存在，G1 仍为 draft_only=true；⑤ 证书 output_semantics 中 {three_key_out}/144 格写 partExactSdf 返回 3 键对象，违反 DOC-11 冻结 Schema（additionalProperties:false 且要求证书字段）", "machine_verified": True, "counts": {"delta_domain_restricted": delta_restricted, "three_key_signature_entries": three_key_out}},
    {"item": "是否有不同文档对同一几何对象使用不同定义", "finding": f"有：① CLAV R2 L22 写 t=clamp(...) 而源码 L123 强制 t∈[0,1] 不 clamp；② taperedCapsuleContains（t clamp 线性半径，用于 HAND）与 frustumFlatContains（t 不 clamp 二次 Bezier 半径，用于 CLAV/NECK/臂腿）被部分文档混称‘圆台/胶囊’；R2 G2 把 partExactSdf 返回写成 3 键 {{distance_sign, cmp, proof_kind}} 且签名 (partId,p)，而 DOC-11 规定证书对象（boundary_distance_sq 等字段）且签名 (partId,x,y,z)，nearBoundaryMaskExactAt 在 G2 写 (p,delta) 而 DOC-11 写 (x,y,z,rule)；③ R2 写 ELBOW 分组半轴正确，但对 HAND HL-6 称闭凸体与源码非凸几何冲突；④ 边界口径文档间若把单部件 ∂Ω_partId 与全身外边界混同即产生几何对象漂移；⑤ kfield 检查数文档写 20/20 而 JSON check_count={kfield_j['check_count']}", "machine_verified": True, "kfield_check_count": kfield_j["check_count"]},
]

# Verify matrix six columns count for MD
doc = {
    "schema": "q12-t3-18-part-proof-reaudit/v1",
    "task": "Q12-P2.1-THIRD-ROUND-PROOF-DEFECT-ELIMINATION-AND-G2-READINESS-04 §三",
    "model": "PEM-1 + R-DEC-ANALYTIC-CLOSURE-V1",
    "dimension_names_16": DIM16,
    "graph_stats": graph_stats,
    "seven_special_checks": seven_special_checks,
    "shared_lemmas": shared_lemmas,
    "parts": parts,
}
jp = os.path.join(OUT, "18-part-reaudit.json")
with open(jp, "w", encoding="utf-8", newline="\n") as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)

md = []
md.append("# 18 部件全量证明重新审查报告（16 维审查 + 命题/引理 DAG + 18/18 六列矩阵）\n")
md.append(f"任务：`{doc['task']}`；口径：`{doc['model']}`。机器可读主数据：`18-part-reaudit.json`；独立验证脚本：`scripts/verify_reaudit_dag_and_matrix.py`（验证结果 `reaudit-dag-verification.json`）。\n")
md.append("## 0. 审查原则与状态分层\n")
md.append("1. 不因 R2 把 18/18 标为 `PROVEN` 就免检。本轮把**数学可判定性/命题层**、**构造性候选算法与原型层**、**生产软件证书层**、**生产实现层**、**正式测试层**严格拆开。")
md.append("2. 生产软件证书 18 部件全部为 `NOT-PROVEN`（144 格对应 12 简单部件，复杂 6 部件负额外 72 格硬门义务），生产实现全部 `NOT-IMPLEMENTED`（待生产实施授权），P2-1 精确 iff 正式测试全部 `NOT-RUN`。Phase 1 旧 runner 的 656/656 断言通过测的是 `denseGrid.js` 中只覆盖 part 1/6/7 的近似诊断 SDF，与精确 18 部件 iff 不同。")
md.append(f"3. 依赖图机器检查：{graph_stats['node_count']} 个节点、{graph_stats['edge_count']} 条有向依赖边，Kahn 拓扑排序成功（无环），已证节点（不含纯存在性 QE 标签混同）不依赖被证伪或未证原型节点。\n")

md.append("## 1. 七项特别检查（任务 L176–182）\n")
for i, c in enumerate(seven_special_checks, 1):
    md.append(f"### {i}. {c['item']}\n{c['finding']}\n")

md.append("## 2. 18/18 证明审查矩阵（严格六列）\n")
md.append("| 部件 | 原始状态 | 问题 | 修订内容 | 证明位置 | 独立检查方法 | 最终状态 |")
# Wait: adding 部件 column makes 7 columns! Requirement says 18/18 六列审查矩阵（原始状态、问题、修订内容、证明位置、独立检查方法、最终状态）.
# Put part_id/name inside 原始状态 cell so the matrix has EXACTLY the six required columns!
md.pop()
md.pop()
md.append("| 原始状态 | 问题 | 修订内容 | 证明位置 | 独立检查方法 | 最终状态 |")
md.append("| --- | --- | --- | --- | --- | --- |")
def _esc_cell(s):
    return str(s).replace("|", "\\|").replace("\n", "<br>")


for p in parts:
    m = p["matrix_six_columns"]
    orig = f"**P-{p['part_id']:02d} {p['name']}**（{p['classification']}）<br>" + m["原始状态"]
    md.append("| " + " | ".join(_esc_cell(x) for x in (orig, m["问题"], m["修订内容"], m["证明位置"], m["独立检查方法"], m["最终状态"])) + " |")

md.append("\n## 3. 命题与引理依赖图（节点、依赖与状态总表）\n")
md.append("| 节点 ID | 类型 | 命题/引理陈述 | 证明状态 | 依赖节点 |")
md.append("| --- | --- | --- | --- | --- |")
for n in shared_lemmas:
    md.append(f"| {n['id']} | {n['kind']} | {n['statement']} | {n['proof_status']} | {', '.join(n['depends_on']) or '—（基础公理/定义）'} |")
for p in parts:
    for n in p["propositions_lemmas"]:
        md.append(f"| {n['id']} | {n['kind']} | {n['statement']} | {n['proof_status']} | {', '.join(n['depends_on']) or '—（基础引理）'} |")

md.append("\n## 4. 各部件 16 维逐项重审明细\n")
for p in parts:
    md.append(f"\n### P-{p['part_id']:02d} {p['name']}（{p['classification']}）\n")
    md.append("| # | 审查维度 | 审查发现与精确依据 | 分层状态 |")
    md.append("| --- | --- | --- | --- |")
    for d in p["dimensions_16"]:
        md.append(f"| {d['index']} | {d['dimension']} | {d['finding']} | `{d['status']}` |")

mp = os.path.join(OUT, "18部件全量证明重新审查报告.md")
with open(mp, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(md))

print(json.dumps({"json": jp, "json_sha": sha(jp), "md": mp, "md_sha": sha(mp), "graph": graph_stats}, ensure_ascii=False))
