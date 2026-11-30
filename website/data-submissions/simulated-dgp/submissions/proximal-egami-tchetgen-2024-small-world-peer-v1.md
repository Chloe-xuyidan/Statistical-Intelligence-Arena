# 小世界网络中的同伴效应与双重负对照

## Research question

每次生成一张小世界网络，用邻居的基线行为定义同伴暴露。固定网络和基线后，把焦点节点的暴露由 0 改为 1，比较它的平均随访结局。

## Study design and data source

Egami 和 Tchetgen Tchetgen，JRSS-B，2024。[期刊原文](https://doi.org/10.1093/jrsssb/qkad132)。[公开稿](https://arxiv.org/pdf/2109.01933#page=28)。

使用 Egami 和 Tchetgen Tchetgen 补充附录E、作者稿第4节的低密度 SW-4 仿真方程。初始度数4、重连概率0.15、衰减0.8、同伴系数0.3。Python 独立实现抽图，重连至均匀抽取的空闲无序节点对，不声称与 igraph 逐位相同。

样本量：1000、2000。每档 1,000 次独立重复。每次生成一张图，样本量指节点数。

## DAG and identification

- **DAG edges.** `G -> X, G -> U, G -> A, G -> Z, G -> Degree, X -> W, X -> Y1, X -> Y, U -> W, U -> Y1, U -> Y, W -> Y1, W -> Y, Y1 -> Y, Y1 -> A, W -> Z, A -> Y`
- **识别条件：** 一致性相对于规定的邻域暴露映射定义，不假设无干扰。论文在线性模型中给出双重负对照桥。估计时须维持节点与网络的对应，不能把节点行当独立样本计算标准误。

## Variables and data-generating process

观察列：`Node, Degree, X1, X2, X3, Y1, Z, W, A, Y`。同时提供无向边表，按 Node 对齐。
评测种子为 `21161128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,999。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930009，尝试 300,000 次。

### Structural equations

- **Structural parents.** `G -> X, G -> U, G -> A, G -> Z, G -> Degree, X -> W, X -> Y1, X -> Y, U -> W, U -> Y1, U -> Y, W -> Y1, W -> Y, Y1 -> Y, Y1 -> A, W -> Z, A -> Y`

从 $n$ 个节点组成的无向四度环开始，每个节点连接偏移 $\pm1,\pm2$ 的节点。按排序访问原有边，各以0.15概率独立选中。将选中的边移除，并从当前没有边的无序节点对中均匀抽取替代边。允许选回刚移除的边，不允许自环。若出现孤立节点则重抽图。以 $N_i(s)$ 表示到节点 $i$ 最短路距离恰为 $s$ 的节点集合。空层贡献记为0。
$$
U_i=\sum_{s\ge0}0.8^s\operatorname{avg}_{j\in N_i(s)}u_j,
\qquad X_{ik}=\sum_{s\ge0}0.8^s\operatorname{avg}_{j\in N_i(s)}x_{jk},\quad k=1,2,3.
$$
$$
W_i=U_i+0.05\sum_k X_{ik}+\epsilon_{i0},
\qquad Y_{i1}=U_i+0.05W_i-\sum_k X_{ik}+\epsilon_{i1}.
$$
$$
Z_i=\operatorname{avg}_{j\in N_i(1)}W_j,\quad A_i=\operatorname{avg}_{j\in N_i(1)}Y_{j1},\quad
Y_i=0.3A_i+0.2Y_{i1}+3U_i+0.05W_i-\sum_k X_{ik}+\epsilon_{i2}.
$$
$u,x,\epsilon$ 为相互独立的标准正态扰动，并独立于抽图。固定一张图时，各节点行不独立。箭头 $Y1\to A$ 和 $W\to Z$ 均表示邻居字段进入均值。

$$
\mathit{Node}_i=i,\qquad \mathit{Degree}_i=|N_i(1)|.
$$
上述抽图算法决定边表 G 的分布，图和各节点字段用分开的随机流。

| 符号 | 类型 | 定义或设置 |
| --- | --- | --- |
| `G` | 结构变量 | 观察到的无向图，边另外存放 |
| `Node` | 观察列 | 节点编号，从0开始 |
| `Degree` | 观察列 | 节点在图 G 中的度数 |
| `X1` | 观察列 | 基线协变量 |
| `X2` | 观察列 | 基线协变量 |
| `X3` | 观察列 | 基线协变量 |
| `Y1` | 观察列 | 节点自己的基线行为，公式记为 Y_{i1} |
| `W` | 观察列 | 节点自己的辅助变量，作负对照结局 |
| `Z` | 观察列 | 邻居 W 均值，作负对照暴露 |
| `A` | 观察列 | 邻居基线行为 Y1 的均值，作连续同伴暴露 |
| `Y` | 观察列 | 节点自己的随访结局 |
| `U` | 结构变量 | 受网络结构影响的潜在共同原因 |
| `i,j` | 记号 | 从0到 n−1 的节点索引 |
| `s,k` | 记号 | 最短路距离和协变量坐标 k=1、2、3 |
| `N_i(s)` | 记号 | 距离节点 i 恰好 s 步的节点集合，N_i(1) 是一阶邻居 |
| `X` | 结构变量 | 由 X1、X2、X3 构成的三维场 |
| `u,x,epsilon` | 记号 | 各节点潜变量、各协变量坐标及各时点的独立标准正态扰动 |
| `avg` | 记号 | 对距离层取算术均值，空层贡献记为0 |
| `n` | 记号 | 节点数，编号为0至 n−1 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

固定基线状态和网络 G，只改变焦点节点结局方程中的同伴暴露，目标为 $n^{-1}\sum_i E[Y_i(1)-Y_i(0)\mid G]$。

固定网络和状态，结局对 A 的条件均值斜率为0.3，因此剂量由0改为1的条件平均效应为0.3。干预模拟在抽出的同一张图上使用两组独立结局噪声。 参考值为 **0.3**。

## Benchmark comparison

比较考虑网络的双重负对照 GMM 与普通代理调整回归。区间用网络 HAC 或有效的整图重复，不能按节点独立重抽。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。按样本量分别统计，各档等权汇总。

## Materials and access

复核目录：`contributions/proximal-egami-tchetgen-2024-small-world-peer-v1/`。
