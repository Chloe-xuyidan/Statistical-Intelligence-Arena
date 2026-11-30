# 超完备分类代理与二元风险差

## Research question

两个代理各有四类，潜在混杂只有三类。观察桥有不止一组解，这个例子检验的是换用有效桥解以后，总体风险差是否仍相同。

## Study design and data source

Cui 等，JASA，2024。[期刊原文](https://doi.org/10.1080/01621459.2023.2191817)。[公开稿](https://arxiv.org/html/2011.08411)。

根据原文第2.1节和定理2.1设计有限类别例子，没有复用第5.1节的高斯模拟。三类 U、四分类代理、由 Z 影响的处理和二元结局的具体数值为本提案设定。

样本量：500、2000。每档 500 次独立重复。

## DAG and identification

- **DAG edges.** `U -> Z, U -> W, U -> A, U -> Y, X -> A, X -> Y, Z -> A, A -> Y`
- **识别条件：** 单位与扰动独立，满足一致性和无干扰，各有限状态内两种处理均有正概率。给定 U、X 后 W 与 (A,Z) 独立，给定 A、U、X 后 Y 与 Z 独立。四个 (A,X) 单元的潜在代理核秩为3。4×4 观察桥矩阵的秩也是3，其零空间不改变边际风险差。

## Variables and data-generating process

观察列：`X, Z, W, A, Y`。
评测种子为 `20561128 + 10000k + r`，k 是从 0 开始的样本量档位，r = 0,…,499。核验设置：观察表用 n=128、种子 20261128，干预另用种子 930003，尝试 300,000 次。

### Structural equations

- **Structural parents.** `U -> Z, U -> W, U -> A, U -> Y, X -> A, X -> Y, Z -> A, A -> Y`

各单位独立。分别独立抽取 X 和 U。X 服从成功概率为 0.5 的 Bernoulli 分布；U 取 0、1、2 的概率依次为 0.30、0.45、0.25。给定 U 后，按下列矩阵的对应行独立抽取 Z 和 W，两者均取 0、1、2、3。

```math
P_{Z\mid U}=\begin{pmatrix}.56&.24&.12&.08\\.12&.52&.24&.12\\.10&.17&.23&.50\end{pmatrix},\qquad
P_{W\mid U}=\begin{pmatrix}.50&.28&.13&.09\\.14&.49&.16&.21\\.12&.17&.27&.44\end{pmatrix}.
```

用独立的 Bernoulli 随机扰动抽取处理和结局。

```math
\mathrm{logit} P(A=1\mid x,u,z)=-.5+.65x+.6u+.25z,
```

```math
\mathrm{logit} P(Y=1\mid a,x,u)=-1.4+\gamma_u+.6x+a(.35+.6x+.3u),\quad \gamma=(-1,.25,1).
```

| 符号 | 类型 | 定义或设置 |
| --- | --- | --- |
| `X` | 观察列 | 二元基线协变量 |
| `Z` | 观察列 | 四分类处理代理 |
| `W` | 观察列 | 四分类结局代理 |
| `A` | 观察列 | 二元处理 |
| `Y` | 观察列 | 二元结局 |
| `U` | 结构变量 | 三类潜在混杂 |
| `P_Z_given_U` | 记号 | 3×4 行随机矩阵，行按 U=0、1、2，列按 Z=0、1、2、3 排列 |
| `P_W_given_U` | 记号 | 3×4 行随机矩阵，W 的列顺序与 Z 相同 |
| `gamma` | 记号 | U 各类别的 logit 偏移为 −1、0.25、1 |
| `a,x,u,z` | 记号 | A、X、U、Z 的取值 |
| `logit` | 记号 | 优势的自然对数，Bernoulli 抽样使用独立均匀随机数 |
| `n` | 记号 | 每次生成的行数 |
| `r` | 记号 | 同一样本量下的独立重复编号 |
| `seed` | 记号 | 随机数种子 |

## Data-generating process and estimand

估计总体平均风险差 $E[Y(1)-Y(0)]$，不以条件对数优势比为目标。

在 X=0、1 和 U=0、1、2 上按自然概率求和。另一种算法先枚举 E[Y|Z,A,X] 和 P(W|Z,A,X)，在四个 (A,X) 单元中用伪逆求解桥，再按自然 (W,X) 分布积分。云端仿真独立抽取两种干预下的 Bernoulli 结局。 参考值为 **0.193996342092**。

## Benchmark comparison

比较粗风险差、按 X 标准化的风险差与秩 3 截断或正则化近端桥。桥解不唯一不计作失败。

在同一批模拟表上报告偏差、RMSE 和失败率。给出 95% 区间时，另报覆盖率、平均长度和有效区间数。按样本量分别统计，各档等权汇总。

## Materials and access

复核目录：`contributions/proximal-cui-2024-guide-overcomplete-categorical-risk-v1/`。
