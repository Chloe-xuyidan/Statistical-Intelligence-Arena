# 结局代理直接影响结局的线性机制

## Research question

这里的 W 不只是混杂的代理，它也进入结局方程。在这个线性设定中，比较剂量 1 和 0 下的总体平均结局，看看线性矩方程能否恢复差值。

## Study design and data source

Kuroki 和 Pearl，Biometrika，2014。[期刊原文](https://doi.org/10.1093/biomet/ast066)。[公开稿](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf)。

取图1(d)和第4.2节的线性结构，第4.3节给出协方差形式。与图1(c)相比多了 W→Y。高斯误差和具体系数为本提案设定。

样本量：500、2000。每档 500 次独立重复。

## DAG and identification

- **DAG edges.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y, W -> Y`
- **识别条件：** 高斯扰动独立，响应为加性线性形式，满足一致性和无干扰，两个剂量均在支持范围内。以 (A,W) 作回归量、(A,Z) 作工具的总体矩矩阵非奇异。允许 W 影响 Y，不假设 Z 无条件外生。

## Variables and data-generating process

观察列：`Z, W, A, Y`。
评测种子为 `20661128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,499。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930004，尝试 300,000 次。

### Structural equations

- **Structural parents.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y, W -> Y`

独立抽取标准正态变量 $`U,\epsilon_Z,\epsilon_W,\epsilon_A,\epsilon_Y`$，再按下式生成。

```math
Z=0.9U+\epsilon_Z,\qquad
W=1.2U+\epsilon_W,\qquad
A=0.7U+0.6Z+\epsilon_A,\qquad
Y=0.8A+0.35W+0.9U+\epsilon_Y.
```

系数固定。剂量干预只替换 A 的分配方程。

| 符号 | 类型 | 定义或设置 |
| --- | --- | --- |
| `U` | 结构变量 | 潜在高斯混杂 |
| `Z` | 观察列 | 连续处理代理 |
| `W` | 观察列 | 连续结局代理，也是结局的原因 |
| `A` | 观察列 | 连续暴露 |
| `Y` | 观察列 | 连续结局 |
| `a` | 记号 | 目标对比中固定的连续剂量0或1 |
| `epsilon` | 记号 | A、W、Z、Y 的独立标准正态扰动 |
| `n` | 记号 | 每次生成的行数 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

连续剂量设为 1 与 0 时的总体平均结局差 $`E[Y(1)-Y(0)]`$，单位与 Y 一致。

A 的结构系数就是 0.8。另对残差 Y−bA−cW 写出相对 A、Z 的正交矩，得到 b=0.8、c=0.35+0.9/1.2=1.10。模拟共用 U、W，两种剂量下的中心结局噪声独立。 参考值为 **0.8**。

## Benchmark comparison

以 (A,W) 作回归量、(A,Z) 作工具，做含截距的两阶段最小二乘。对照 Y 对 A、Z、W 的普通回归，另记矩阵奇异次数。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。按样本量分别统计，各档等权汇总。

## Materials and access

复核目录：`contributions/proximal-kuroki-2014-outcome-driving-proxy-v1/`。
