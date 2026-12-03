# D8：共同因子与 AR(1) 残差下的等权 DiD 机制

## Research question

- **Primary domain.** `did`
- **Keywords.** Difference-in-differences; common factors; AR(1); single treated unit; counterfactual proxy; conformal inference
- **Question and intended use.** 当处理组的未处理结局等于对照结局的等权平均加上平稳残差时，方法能否恢复单一处理单位在最后一期的政策效应，并在残差存在时间相关时合理量化不确定性？本提案为 T04 的新 D8 机制，供本地复现与后续评审。8 个参数场景合计为一个机制。
- **Behavior under test.** 比较原始结局平稳或带趋势、残差独立或 AR(1) 时的效应估计和推断。正确的等权代理可消除共同因子，但无法消除处理单位特有的残差。原始结局有趋势不等于正确代理的残差有趋势；残差平稳也不等于可交换。

## Study design and data source

- **Motivation and references.** Victor Chernozhukov、Kaspar Wüthrich、Yinchu Zhu (2021), “An Exact and Robust Conformal Inference Method for Counterfactual and Synthetic Controls,” *Journal of the American Statistical Association*, 116(536), 1849–1864，[DOI 10.1080/01621459.2021.1920957](https://doi.org/10.1080/01621459.2021.1920957)。具体生成依据是[作者稿 arXiv:1712.09089v10](https://arxiv.org/abs/1712.09089v10)附录 G 的 **DGP1**，PDF 第 54–56 页（印刷页码 53–55），以及表 I.1–I.4（PDF 第 97–100 页）。第 2.1 节给出政策效应框架；第 2.3.1 节（PDF 第 12 页）给出 DiD 等权反事实代理。原文明确将 DGP1 列为 DiD 正确设定的机制。
- **Population and sampling.** 每次独立模拟生成 1 个处理单位、J=20 个对照单位、T0=20 个处理前时期和 1 个处理后时期，即一个 21×21 的完整结局面板。各面板独立，面板内部保留单位间共同因子以及时间 AR(1) 依赖。数值接口一行编码一个完整面板，n 表示面板数/模拟重复数；不会将单位时间记录视为 iid 行。正式本地收集检查使用 n=128、seed=1729。完整推断比较计划每场景尝试 5000 个面板，与原文重复次数一致，尚未执行该比较。

本贡献属于 `adapted_from_source`。J=T0=20 是原文四张零效应表的一个共同参数单元；只收集等权 DGP1，未实现 DGP2–4。四个 tau=0 场景使用原文的平稳/趋势因子和 rho=0/0.6 组合。四个 tau=1 场景为明确标注的本地效应扩展；原文 power 图使用 J=50、T0=19，因此不声称复现该图。

附录未明确 AR 初值，这里将处理残差和各对照误差的初值独立设为 N(0,1)，使 AR 状态从第一期起平稳；原始正态扰动全部相互独立。该初值与独立性构造作为复现补充公开，未以作者仿真代码默认值的名义报告。实现采用独立编写的 Python/NumPy 代码。

核对的本地 PDF 共 102 页，首页日期为 May 25, 2022，arXiv 页脚为 v10 / 20 May 2021，按文件实际显示记录；它是作者稿，而非期刊排版文件。其 SHA-256 为 `5ca99bed3ca8170d3f988c02deb231fb24883bb61aafe080089dd0106cf0320f`。

## DAG and identification

- **Variables and causal structure.** `X1`、`X2` 对应未观察共同因子 F1、F2；`C` 为同一时点的 20 维观察对照结局向量；`A` 为指定处理单位的固定政策状态；`Y` 为该单位的观察结局。图表示每一期的实质变量，C→Y 对应原文用对照结局生成处理结局的结构方程。时间索引和固定载荷作为设计参数；AR 扰动及其跨期依赖写在方程中。此图不宣称跨期独立，亦不把潜在因子作为观察协变量。
- **DAG edges.** `X1 -> C, X2 -> C, C -> Y, A -> Y`

~~~mermaid
flowchart LR
    X1["X1 (unobserved common factor F1)"] --> C["C (observed control outcomes)"]
    X2["X2 (unobserved common factor F2)"] --> C
    C --> Y["Y (observed treated outcome)"]
    A["A (fixed policy status)"] --> Y
~~~

- **Assumptions.** 处理前无政策效应；所有对照单位始终未处理；政策不改变因子、对照结局或误差路径；一致性成立。政策在第 21 期固定实施，不由误差或结局决定。识别结构是处理单位未处理结局等于等权对照代理加均值为零的平稳 u，因此处理组与等权对照组的未处理期望趋势相同。b=1 时该等权关系依然成立，没有刻意违反平行趋势。rho_u=0 时残差 iid；rho_u=0.6 时残差平稳且相关，不具有一般的 iid 可交换性。多个完整面板只是评测重复，方法应分别分析每个面板。

## Variables and data-generating process

- **Variables and observed input.** `generate(config,n,seed)` 返回 442 个长度为 n 的有限数值列：行政索引 `panel_id`，以及 `y_j01_t01` 至 `y_j21_t21` 的 441 个连续结局。j=01 为处理单位，j=02,...,21 为对照；t=01,...,20 为处理前，t=21 为处理后。列名恢复单位、时间和固定处理路径；方法端不把 panel_id 当作预测变量。每个方法得到相同面板与 J、T0、单位/时间标签。方法拟合时不读取场景名、生成 config、tau、rho、b、F1/F2、u/epsilon、未观察潜在结局或参考真值。对照单位未处理时的结局本身是观察数据。完整逐列类型与角色见 schema.csv。
- **Draw order and scenarios.** 每个独立面板先抽初值，再抽两个因子的扰动、各对照 AR 创新和处理残差创新；递推 AR 状态，生成对照结局，计算处理单位未处理基线，最后在第 21 期加入 tau。两个因子在同一面板同一时点由各对照共享。不同面板的原始抽样互相独立。固定 J=20、T0=20、T*=1，8 个场景如下：

| 场景 | 因子均值参数 b | rho_u=rho_epsilon | tau | 来源 |
| --- | --- | --- | --- | --- |
| stationary_iid_null（默认） | 0 | 0 | 0 | 原文表 I.1 的选定单元 |
| stationary_ar06_null | 0 | 0.6 | 0 | 原文表 I.2 的选定单元 |
| trending_iid_null | 1 | 0 | 0 | 原文表 I.3 的选定单元 |
| trending_ar06_null | 1 | 0.6 | 0 | 原文表 I.4 的选定单元 |
| stationary_iid_tau1 | 0 | 0 | 1 | 本地效应扩展 |
| stationary_ar06_tau1 | 0 | 0.6 | 1 | 本地效应扩展 |
| trending_iid_tau1 | 1 | 0 | 1 | 本地效应扩展 |
| trending_ar06_tau1 | 1 | 0.6 | 1 | 本地效应扩展 |

### Structural equations

- **Structural parents.** `X1 -> C, X2 -> C, C -> Y, A -> Y`

以下 r 为独立面板索引。所有初值、z1、z2、xi、v 是互相独立的标准正态原始随机量；AR 状态的相关性由递推产生。b=1 的趋势仅通过固定时间索引进入因子均值。

```math
r=1,\ldots,n,\qquad j=2,\ldots,21,\qquad
t=1,\ldots,21,\qquad J=T_0=20,\qquad T=T_0+T_\ast=21,\quad T_\ast=1.
```

```math
u_{r0}\sim N(0,1),\qquad \epsilon_{rj0}\sim N(0,1),\qquad
z_{1rt},z_{2rt},\xi_{rjt},v_{rt}\overset{ind}{\sim}N(0,1).
```

```math
X_{1rt}=F_{1rt}=z_{1rt},\qquad
X_{2rt}=F_{2rt}=bt+z_{2rt},\qquad b\in\{0,1\}.
```

```math
\epsilon_{rjt}=\rho_\epsilon\epsilon_{rj,t-1}
+\sqrt{1-\rho_\epsilon^2}\xi_{rjt},\qquad
u_{rt}=\rho_u u_{r,t-1}+\sqrt{1-\rho_u^2}v_{rt},
\qquad \rho_u=\rho_\epsilon\in\{0,0.6\}.
```

```math
\lambda_{1j}=\lambda_{2j}=\frac{j-1}{20},\qquad
C_{rjt}=Y_{rjt}
=\lambda_{1j}+F_{1rt}+\lambda_{2j}F_{2rt}+\epsilon_{rjt},
\qquad j=2,\ldots,21.
```

```math
w_j=\frac1{20},\qquad A_t=\mathbf1\{t>20\},\qquad
B_{rt}=\frac1{20}\sum_{j=2}^{21}C_{rjt}+u_{rt},\qquad
Y_{r1t}(a)=B_{rt}+a\tau,\quad a\in\{0,1\}.
```

```math
Y_{rt}=Y_{r1t}(A_t)
=\frac1{20}\sum_{j=2}^{21}C_{rjt}+u_{rt}+A_t\tau,
\qquad \tau\in\{0,1\}.
```

B 是为定义潜在结局使用的代数简写；最后一式已将它展开，图的 Y 指处理单位观察结局。误差初值、递推和方程均在干预下保持相同，仅改变指定单位当期的 A。

| 符号或参数 | 含义与角色 | 定义、设置及输出 |
| --- | --- | --- |
| r、n | 面板索引与独立重复数 | 每个 r 形成一行；检查 n=128；n 不改变 J 或 T |
| j、J | 单位索引与对照数 | j=1 为处理单位；j=2,...,21 为 20 个对照；J=20 |
| t、T0、T*、T | 时间、处理前/后期数和总期数 | t=1,...,21；T0=20，T*=1，T=21 |
| F1、X1、z1 | 第一共同因子、图中别名及扰动 | F1=X1=z1，iid N(0,1)，不输出 |
| F2、X2、z2、b | 第二共同因子、图中别名、扰动及趋势 | F2=X2=bt+z2；z2 iid N(0,1)；b=0/1；不输出 |
| epsilon_j0、u_0 | 对照误差与处理残差初值 | 独立 N(0,1)，与后续抽样独立，不输出 |
| xi、v | 单位时间层面的 AR 标准创新 | 互相独立 N(0,1)；分别乘 sqrt(1-rho²)，不输出 |
| epsilon、rho_epsilon | 对照单位的 AR 误差与相关系数 | 平稳方差为 1；rho_epsilon=0 或 0.6；不输出 |
| u、rho_u | 等权代理残差与相关系数 | 平稳方差为 1；rho_u=rho_epsilon；不输出 |
| lambda1_j、lambda2_j | 固定截距与因子载荷 | 均等于 (j-1)/20，取 0.05,...,1，不随机抽样 |
| C、Y_jt（j≥2） | 可观察对照结局 | 实数；对应 y_j02_t01,...,y_j21_t21 |
| w_j | DiD 代理权重 | 固定 1/20，公开的比较器定义，无权重学习 oracle |
| A_t、a | 实施的处理指示与潜在干预值 | A_t=0（t≤20）或 1（t=21）；对照处理恒为 0；a∈{0,1} |
| B_t | 处理单位未处理基线 | 等权 C 加 u；代数简写，不输出 |
| Y、Y_1t | 处理单位观察结局 | 实数；对应 y_j01_t01,...,y_j01_t21 |
| Y_1t(a) | 处理单位潜在结局 | B_t+a*tau，不输出 |
| tau | 最后一期固定加性效应 | tau=0 为来源零假设，tau=1 为本地扩展，不作为方法输入 |
| panel_id | 行政索引 | 1,...,n；可观察整数，拟合时忽略 |

每个面板采用 PCG64(seed) 的 504 个标准正态数，顺序为 u0 (1)、epsilon 初值 (20)、F1 (21)、F2 中心扰动 (21)、xi (420，按对照再时间)、v (21)。相同 seed、config、n 重放相同表；只改变 tau 时保留所有原始抽样。为支持当前数值接口采用宽表编码，不改变面板依赖。协变量维数与有效协变量维数均为 0；本设计没有非线性响应或处理效应异质性，也不将重复结局数量称为高维混杂。

## Data-generating process and estimand

- **Estimand.** 单一处理单位的末期政策效应。对固定处理单位 j=1、T=21，
  theta_T=Y_1T(1)-Y_1T(0)=tau，在每条生成路径上成立；因而对独立面板分布求期望仍为 tau。对比为该单位末期受处理与不受处理，单位与结局相同，处理前效应为零。此处不把它替换为一般人群 ATT。
- **Truth check.** 对相同 B_T，(B_T+tau)-B_T=tau，因此 truth.py 返回 value=tau、estimated_error=0。真值不依赖 MC、样本均值、拟合结果或有限样本 DiD 估计，容差为 1e-10。默认场景真值为 0，另外四个本地效应场景真值为 1。

独立核验从公开方程出发，以有限卷积
x_t=rho^t*x_0+sqrt(1-rho²)*sum_{s=1}^t rho^(t-s)*z_s
重建全部结局，与生成器的递推算法比较（5 个面板，seed=104729，误差阈值 2e-12）。配对 tau=0/1 检查只影响处理单位末期；核验观察残差恰为 u_t+A_t*tau。参考实现不复用生成器的 AR 或参数辅助函数，但共享 PCG64 和明确的抽样顺序，该共享范围在 verify.py 中说明。

可观察 DiD 基线是 tauhat=R_21-mean(R_1,...,R_20)，其中 R_t=Y_1t-mean_j(C_jt)。在本机制下 R_t=u_t+A_t*tau，因此 E(tauhat)=tau。令系数向量 a_D=(-1/20,...,-1/20,1)，残差协方差矩阵 Sigma_st=rho_u^|s-t|，则 Var(tauhat)=a_D' Sigma a_D。独立标量形式为：

```math
V=1+\frac{T_0+2\sum_{h=1}^{T_0-1}(T_0-h)\rho_u^h}{T_0^2}
-\frac{2}{T_0}\sum_{h=1}^{T_0}\rho_u^h.
```

这里 h 是正整数滞后，V 是单个面板 DiD 的方差；rho=0 时 V=1.05，rho=0.6 时 V≈1.031256169767。两种公式互相核对。verify.py 另外使用 4096 个独立面板、seed=8675309 检查观察 DiD 均值和方差、残差方差及滞后协方差、对照结局均值和协方差，容许偏差为 8 个对应高斯标准误。这些是生成机制诊断，不能据此宣称某个区间方法达到了覆盖率。

## Benchmark comparison

- **Output and comparator.** 下述完整推断比较为计划，本地交付已实现生成与真值核验。点估计基线为上述处理前拟合均值差的 DiD。推断比较可采用原文第 2.3.1 节的 DiD 反事实代理结合 conformal 残差检验：对每个候选效应先从处理单位末期减去该值，在全 T 个零假设填补时期上拟合 DiD 截距，再按原文第 2.2 节使用全部 T=21 个循环移动置换和 S=末期残差绝对值，p=置换统计量不小于观察统计量的比例；在 alpha=0.1 下拒绝 p≤0.1。拟合零假设时的全期截距不能与点估计的处理前截距混用。还可比较原文的 canonical SC 与 constrained Lasso（K=1）代理，使用相同的零假设填补、观察输入和置换规则。返回点估计、零效应检验 p 值、通过检验反演的 90% 效应区间/集合及运行状态。不得向方法传入 u、rho 或其他 oracle 信息；1/J 等权是 DiD 本身的定义。
- **Scoring and replication.** 每场景预定尝试 5000 个完整面板。按 (b,rho)=(0,0),(0,0.6),(1,0),(1,0.6) 编号 s=0,...,3，第 r=1,...,5000 次使用 seed=20261203+10000*s+r、n=1；tau=0/1 成对共享 seed。所有方法使用同一面板；独立地对每个面板推断，禁止跨重复合并数据来获得人为缩小的区间。点估计报告 bias、RMSE；检验报告零场景 size 与非零场景 power；区间报告名义 90% coverage、长度及 Monte Carlo 标准误。先分别报告四个来源零场景和四个本地扩展，再在各组内等权汇总，避免把多个场景记为多个机制。

区间反演是后续比较中的数值步骤，计划从 [-8,8]、步长 0.01 开始，对触边接受区间向外倍增并细化端点至 0.001；达到预设最大范围 [-128,128] 仍触边时标记为边界未解，不把网格端点当作有限置信界。接受集合不连通时保留全部分量，覆盖按集合成员关系判断，长度为各分量长度之和。该网格规则为本地比较计划，不归为原文默认设置。

所有尝试保留状态。异常、无效 p 值、未收敛、NaN 与空缺均记失败，报告失败率；bias/RMSE 同时报成功样本数。主 size/power 以全部尝试数为分母，失败不计拒绝，并另外报告成功样本条件下的拒绝率；主覆盖率以全部尝试数为分母，失败按未覆盖计，另外报告成功条件覆盖。长度只对成功有效集合计算并明确分母；空接受集合记覆盖失败、长度 0，无界集合长度记无穷并单列，不静默删除。当前 ZIP 不包含这些拟合方法或宣称其比较已经完成。

## Materials and access

- **Public materials.** 期刊 DOI、固定版本作者稿见上；本地 PDF 位于 paper/D09_Chernozhukov2021_JASA_ConformalInference_DiD.pdf。贡献文件夹和 ZIP 提供 collection.json、card.md、config.json、schema.csv、generator.py、truth.py、verify.py、requirements.txt 与 checks/report.json、checks/sample.json。ZIP 另带学生包生成的 MANIFEST.json，记录完整文件哈希。来源论文仅引用，不在 ZIP 中再分发；不复制第三方代码或真实数据。新代码为 AI 辅助独立实现，未替用户指定额外的公开分发许可。
- **Reproduction and protected materials.** Python 3.12.14、numpy==2.3.5 为本地核验环境。requirements.txt 固定 NumPy，贡献代码仅需 Python>=3.10 及该依赖。没有保密参数、外部训练数据或 API 依赖；完整参数、抽样顺序、种子、真值程序和小样本证据均本地交付。checks/sample.json 每场景保存 n=128 检查中的前 8 行，不是完整的正式评测数据集。重新生成需先准备依赖，再从 task2 根目录运行：

~~~bash
python3 DGP_学生参考包/collect.py check DGP/D8/did-chernozhukov-2021-equal-weight-ar1-v1 --run --n 128 --seed 1729
python3 DGP_学生参考包/collect.py pack DGP/D8/did-chernozhukov-2021-equal-weight-ar1-v1 --out DGP/D8/did-chernozhukov-2021-equal-weight-ar1-v1.zip
~~~

已有同名 ZIP 时 pack 会拒绝覆盖，应换一个输出路径重打包。独立运行某个场景时，可在贡献目录下导入 generate、truth、verify，并从 config.json 选择该场景对象；无需手动填写参数。方法端在评测中只接收观察面板和固定设计标签。

本次仅完成本地贡献、proposal、核验与打包，没有创建 GitHub 分支、提交、PR 或远端上传。学生包通过状态只表示本地格式、重放与所列核验成功；完整推断比较尚未执行。
