# 隐藏中介与完全前门效应

## Research question

中介 M 看不到，只能用 Z 和 W 提供间接信息。处理到结局的路径都经过 M，因此以两种处理下的总体均值差作为目标。

## Study design and data source

Ghassami 等，Biometrika，2025。[期刊原文](https://doi.org/10.1093/biomet/asae037)。[作者代码](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py)。

使用 Ghassami 等人第6节、附录C和图2(b)对应的作者代码。系数来自 run.py 的任务2、种子3。作者代码和手稿在 expit 符号约定与噪声设定上有出入，这里以固定代码提交为准，潜在根变量及四个误差的方差均为0.5。保留生成律，将目标改为前门总效应差。

样本量：500、2000。每档 500 次独立重复。

## DAG and identification

- **DAG edges.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y`
- **识别条件：** 结构扰动独立，满足一致性、正值性和所列图的代理排除条件。在适当条件下不存在未观测的 A 与 M、M 与 Y 的共同原因。对固定 A、X，非零负载和加性高斯噪声使论文函数类上的高斯平滑算子为单射，仍需桥存在。所有 A 到 Y 的路径都经过 M。

## Variables and data-generating process

观察列：`X, A, Z, W, Y`。
评测种子为 `20861128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,499。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930006，尝试 300,000 次。

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y`

```math
\begin{aligned}
X &\sim N(0,1), \qquad X_{latent}\sim N(0,0.5),\\
A\mid X,X_{latent} &\sim \mathrm{Bernoulli}\bigl(\mathrm{expit}(-0.21414497600219817X+0.25818094778258888X_{latent})\bigr),\\
M &= -0.78465566371734052X+0.94814654446671898A+\epsilon_M,\\
W &= 0.70118032177947898M+0.64176254088565932X+\epsilon_W,\\
Z &= -0.83812745099006558M-0.95665072286122244X+0.77942704399544094A+\epsilon_Z,\\
Y &= 1.0406307370010233X-1.5772008049512447X_{latent}-0.84741182636423484M-0.60778850420745933W+\epsilon_Y.
\end{aligned}
```

四个扰动均服从 $N(0,0.5)$，第二参数表示方差。两个根节点、四个误差与用于抽取处理的均匀随机数相互独立，个体之间也独立。

| 符号 | 类型 | 定义或设置 |
| --- | --- | --- |
| `X` | 观察列 | 标准正态基线协变量 |
| `X_latent` | 结构变量 | 正态潜在处理–结局混杂，方差0.5 |
| `A` | 观察列 | 二元处理，按逻辑模型分配 |
| `M` | 结构变量 | 潜在连续中介，不发布 |
| `W` | 观察列 | 连续中介代理，也在通往 Y 的有向路径上 |
| `Z` | 观察列 | 连续中介代理，无直接通向 Y 的路径 |
| `Y` | 观察列 | 连续结局，决定目标量纲 |
| `epsilon` | 记号 | 四个独立个体高斯误差，处理用独立抽样 |
| `expit` | 记号 | 逻辑函数 1÷(1+exp(−x)) |
| `i` | 记号 | 独立个体索引，式中省略 |
| `a` | 记号 | 干预设定的处理取值0或1 |
| `n` | 记号 | 每次生成的行数 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

在完全前门排除条件下估计总体总效应 $E[Y(1)-Y(0)]$。

A 增加一个单位时，M 的改变等于其处理系数。把这个改变乘以 M→Y 的系数与 M→W→Y 路径系数乘积之和。直接干预模拟共用两种干预的外生扰动。 参考值为 **-1.20754158099**。

## Benchmark comparison

以把 W 代替 M 的代入法为对照。两种方法都返回总效应差，不能用单个跨方案均值计分。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。按样本量分别统计，各档等权汇总。

## Materials and access

复核目录：`contributions/proximal-ghassami-2025-hidden-frontdoor-v1/`。
