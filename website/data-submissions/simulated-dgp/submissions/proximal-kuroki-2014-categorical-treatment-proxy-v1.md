# 处理代理直接影响处理的分类机制

## Research question

处理代理 Z 会影响用不用处理，但它也与结局共有未观测原因，直接把它当工具变量并不合适。用三分类的 Z、W 构造结局桥，看能否恢复总体平均风险差。

## Study design and data source

Kuroki 和 Pearl，Biometrika，2014。[期刊原文](https://doi.org/10.1093/biomet/ast066)。[公开稿](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf)。

保留 Kuroki 和 Pearl 图1(c)、第3节及式(2)的有限类别识别结构。三分类代理矩阵和两个 Bernoulli 模型的系数由本提案设定。

样本量：500、2000。每档 500 次独立重复。

## DAG and identification

- **DAG edges.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y`
- **识别条件：** 单位独立，满足一致性、无干扰和正值性，给定 U 后可交换。给定 U 后 W 与 (A,Z) 独立，给定 (A,U) 后 Y 与 Z 独立。两个测量核满秩，枚举可验证每个处理组的 P(W|Z,A) 可逆。

## Variables and data-generating process

观察列：`Z, W, A, Y`。
评测种子为 `20461128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,499。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930002，尝试 300,000 次。

### Structural equations

- **Structural parents.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y`

令 $`\mathcal K=\{-1,0,1\}`$，$`s(t)=(1+e^{-t})^{-1}`$。按 $`(0.3,0.4,0.3)`$ 在 $`\mathcal K`$ 上抽取 $`U`$。给定 $`U`$ 后独立抽取 $`Z,W`$，再依次抽取 $`A,Y`$。

```math
P(Z=z\mid U=u)=0.18+0.46I(z=u),\qquad
P(W=w\mid U=u)=0.15+0.55I(w=u).
```

```math
A\mid U,Z\sim\mathrm{Bernoulli}(s(-0.45+0.8U+0.7Z)),\qquad
Y\mid A,U\sim\mathrm{Bernoulli}(s(-0.4+1.1A+0.75U+0.35AU)).
```

不同样本量沿用同一组固定参数。条件抽样使用独立外生扰动。

| 符号 | 类型 | 定义或设置 |
| --- | --- | --- |
| `U` | 结构变量 | 潜在混杂，取值 −1、0、1 |
| `Z` | 观察列 | 处理前的三分类处理代理 |
| `W` | 观察列 | 处理前的三分类结局代理 |
| `A` | 观察列 | 二元处理 |
| `Y` | 观察列 | 二元 Bernoulli 结局 |
| `K` | 记号 | 有序类别 −1、0、1 |
| `s` | 记号 | 逆 logit 函数 1÷(1+exp(−t)) |
| `I` | 记号 | 指示函数，条件成立时等于1 |
| `u,z,w,a` | 记号 | U、Z、W、A 的取值 |
| `n` | 记号 | 每次生成的行数 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

估计二元处理造成的总体平均风险差 $`E[Y(1)-Y(0)]`$。

对三个 U 值按 (0.3,0.4,0.3) 加权，求两个 Bernoulli 风险之差。另由观察分布构造每个处理组的3×3条件矩阵，精确解桥后对 W 边际化。干预核验独立抽 U 并计算条件均值差。 参考值为 **0.236456556818**。

## Benchmark comparison

比较未调整均值差和饱和有限状态结局桥。样本条件矩阵奇异时计为失败。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。按样本量分别统计，各档等权汇总。

## Materials and access

复核目录：`contributions/proximal-kuroki-2014-categorical-treatment-proxy-v1/`。
