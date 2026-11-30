# 隐藏中介且存在处理直接效应

## Research question

这里同样看不到中介，但处理可以直接改变结局。为了把中介作用单独拿出来，两次计算固定同一个自然处理 A，只把中介从 M(A) 换成 M(0)。

## Study design and data source

Ghassami 等，Biometrika，2025。[期刊原文](https://doi.org/10.1093/biomet/asae037)。[作者代码](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py)。

使用 Ghassami 等人第6节、附录C和图2(c)的作者代码，系数来自 run.py 的任务4、种子5。expit 符号约定及高斯噪声按固定代码，潜在根变量和四个误差的方差为0.5。用两个中介方案的差作为目标。

样本量：500、2000。每档 500 次独立重复。

## DAG and identification

- **DAG edges.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y, A -> Y`
- **识别条件：** 结构扰动独立，满足一致性、中介正值性和所列图的代理排除条件。在适当条件下不存在未观测的 A 与 M、M 与 Y 的共同原因。给定 A、X，非零负载与加性高斯误差使相关平滑算子为单射，仍需桥存在。识别声明只针对间接效应。

## Variables and data-generating process

观察列：`X, A, Z, W, Y`。
评测种子为 `20961128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,499。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930007，尝试 300,000 次。

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y, A -> Y`

```math
\begin{aligned}
X&\sim N(0,1),\quad X_{latent}\sim N(0,0.5),\\
A\mid X,X_{latent}&\sim\mathrm{Bernoulli}(\mathrm{expit}(+0.21103602479507372X+0.24134383106788529X_{latent})),\\
M&=-0.989722499580723X-0.80587193145132285A+\epsilon_M,\\
W&=+0.76183764479993954M+0.79996459831249378X+\epsilon_W,\\
Z&=+0.93996851560063943M-0.60207737391529603X-0.64803996636682393A+\epsilon_Z,\\
Y&=+1.3541380429150014X+1.9452007523643331X_{latent}+0.90414084151663354M-0.6212702026900272W+0.869220148099485A+\epsilon_Y.
\end{aligned}
```

四个扰动均服从 $`N(0,0.5)`$，第二参数表示方差。两个根节点、四个误差与用于抽取处理的均匀随机数相互独立，个体之间也独立。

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
| `a` | 记号 | 干预处理取0或1，间接效应的两次结局计算保留自然 A |
| `n` | 记号 | 每次生成的行数 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

估计总体干预间接效应 $`E[Y(A,M(A))-Y(A,M(0))]`$，两次结局计算均保留自然处理 A。

先算 M 改变传到 Y 的直接和经 W 两部分。处理指数中心对称，因此 P(A=1)=1/2，将总中介改变量乘以1/2。蒙特卡洛先抽自然 A，两次计算固定该 A。 参考值为 **-0.173598438716**。

## Benchmark comparison

比较隐藏中介近端结局回归与把 W 代替 M 的代入法，两种方法都以自然处理固定后的中介方案差为目标。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。按样本量分别统计，各档等权汇总。

## Materials and access

复核目录：`contributions/proximal-ghassami-2025-hidden-generalized-mediation-v1/`。
