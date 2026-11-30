# 双重负对照与效应修饰

## Research question

处理效果和个体的潜在类型有关，观察到的协变量还会影响处理和负对照暴露。这个例子用 Shi 等人的二元模型，比较双重负对照能否纠正直接比较两组风险时留下的偏差。目标是总体平均风险差。

## Study design and data source

Shi 等，JRSS-B，2020。[期刊原文](https://doi.org/10.1111/rssb.12361)。[公开稿](https://arxiv.org/pdf/1808.04906#page=17)。

采用论文第4节的离散模拟。作者改变了估计模型的设定，但没有改变生成机制，因此不另计。它与目录里的 Shi 等人合成控制设计不同。

样本量：2000。每档 4,000 次独立重复。

## DAG and identification

- **DAG edges.** `X1 -> A, X2 -> A, X3 -> A, X4 -> A, X5 -> A, X6 -> A, X7 -> X78, X8 -> X78, X7 -> A, X8 -> A, X78 -> A, U -> A, U -> Z, A -> Z, U -> W, U -> Y, A -> Y, X1 -> U, X2 -> U, X3 -> U, X4 -> U, X5 -> U, X6 -> U, X7 -> U, X8 -> U, X78 -> U, X1 -> Z, X2 -> Z, X3 -> Z, X4 -> Z, X5 -> Z, X6 -> Z, X7 -> Z, X8 -> Z, X78 -> Z, X1 -> W, X2 -> W, X3 -> W, X4 -> W, X5 -> W, X6 -> W, X7 -> W, X8 -> W, X78 -> W, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X78 -> Y`
- **识别条件：** 个体独立同分布，满足一致性和无干扰。给定 X、U 后处理具有正值性。给定 A、U、X 后 Y 与 Z 独立，给定 U、X 后 W 与 (A,Z) 独立。两个 Z 水平之间的潜在类别概率差为 0.4(1+a)>0。桥函数 h(a,w,x)=b(x)+0.5a(w−b(x)) 的条件期望等于 b(x)+0.25au。

## Variables and data-generating process

观察列：`X1, X2, X3, X4, X5, X6, X7, X8, X78, A, Z, W, Y`。
评测种子为 `20361128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,3999。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930001，尝试 300,000 次。

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X3 -> A, X4 -> A, X5 -> A, X6 -> A, X7 -> X78, X8 -> X78, X7 -> A, X8 -> A, X78 -> A, U -> A, U -> Z, A -> Z, U -> W, U -> Y, A -> Y, X1 -> U, X2 -> U, X3 -> U, X4 -> U, X5 -> U, X6 -> U, X7 -> U, X8 -> U, X78 -> U, X1 -> Z, X2 -> Z, X3 -> Z, X4 -> Z, X5 -> Z, X6 -> Z, X7 -> Z, X8 -> Z, X78 -> Z, X1 -> W, X2 -> W, X3 -> W, X4 -> W, X5 -> W, X6 -> W, X7 -> W, X8 -> W, X78 -> W, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X78 -> Y`

```math
X_j\stackrel{iid}{\sim}\mathrm{Unif}(0,1),\ j=1,\dots,8;\quad X_{78}=X_7X_8;\quad s=\sum_{j=1}^8X_j.
```

```math
p=\mathrm{expit}(-0.01-0.01(s-20X_{78})),\quad q_a=\mathrm{expit}(-0.01-0.2a-0.01(s-20X_{78})),\quad b=\mathrm{expit}(-1-0.1(s+X_{78})).
```

```math
A\mid X\sim\mathrm{Bern}(p),\quad Z\mid A=a,X\sim\mathrm{Bern}(q_a),\quad U\mid A=a,Z=z,X\sim\mathrm{Bern}(0.4(1+a)z).
```

```math
W\mid U=u,X\sim\mathrm{Bern}(b+0.5u),\quad Y\mid A=a,U=u,X\sim\mathrm{Bern}(b+0.25au).
```

上面 A、Z、U 的顺序是论文用来生成观察数据的联合分解。干预使用因果顺序，先写出联合单元概率：

```math
f_{azu}=p^a(1-p)^{1-a}q_a^z(1-q_a)^{1-z}r_{az}^{u}(1-r_{az})^{1-u},\quad r_{az}=0.4(1+a)z,
```

先抽取边际 U，再抽 A|U,X 和 Z|A,U,X。以上分布由 f 的求和与相除得到。按各自父节点独立抽 W、Y。做干预时仅替换后一种分解中的 A 分配。

| 符号 | 类型 | 定义或设置 |
| --- | --- | --- |
| `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8` | 观察列 | 8 个连续基线协变量 |
| `X78` | 观察列 | 交互项 X7×X8 |
| `A` | 观察列 | 二元观察处理 |
| `Z` | 观察列 | 二元负对照暴露 |
| `W` | 观察列 | 二元负对照结局 |
| `U` | 结构变量 | 二元潜在基线混杂 |
| `Y` | 观察列 | 二元主要结局 |
| `s` | 记号 | 八个基线协变量之和 |
| `p` | 记号 | 给定 X 的处理概率 |
| `q_a` | 记号 | 处理组 a 的负对照暴露概率 |
| `b` | 记号 | 基准结局风险 |
| `f_azu` | 记号 | 给定 X 时 A=a、Z=z、U=u 的联合概率 |
| `r_az` | 记号 | 观察分解中的类别概率，等于 0.4(1+a)z |
| `a,z,u` | 记号 | A、Z、U 的二元取值 |
| `j` | 记号 | 基线协变量下标1至8 |
| `n` | 记号 | 每次生成的行数 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

总体平均风险差 $`E[Y(1)-Y(0)]`$。

固定 U、X 时风险差为 0.25U。按 P(U=1|X)=0.4(1−p)q0+0.8pq1 求边际均值。对 X7、X8 按独立均匀分布积分，其余六个协变量之和使用分段 Irwin–Hall 密度。每段做20节点 Gauss–Legendre 积分，得到约 0.0700287167，与原文保留两位小数的 0.07 一致。另抽样生成 U 和两种干预结局进行核对。 参考值为 **0.0700287167393**。

## Benchmark comparison

对照未调整的组间均值差，检验论文第 4 节的双重负对照桥估计。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。

## Materials and access

复核目录：`contributions/proximal-shi-2020-categorical-double-negative-controls-v1/`。
