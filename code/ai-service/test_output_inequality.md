# 不等式有几种形式 知识点学习文档

## 1. 概述

本文档整合了本地知识库、网络搜索与思维导图，为 **不等式有几种形式** 提供完整的学习参考。

## 2. 本地知识库（RAG）

## 构造函数 (来源: 导数)

### 构造函数

| 序号  | 模型  | 构造函数  |
|:-:|:-:|:-:|
| $1$  | $f'(x)>k\ (k\neq 0)$  | $g(x)=f(x)-kx+b$  |
| $2$  | $xf'(x)\pm nf(x)>0$  | $g(x)=x^{\pm n}f(x)$  |
| $3$  | $f'(x)+\ln a\cdot f(x)>0$  | $g(x)=a^xf(x)$  |
| $4$  | $\displaystyle\frac{f'(x)}{f(x)}>0$  | $g(x)=\ln \|f(x)\|$  |

这 $4$ 种模型是基本要掌握的，其他的一般可以盯出来。

## 极值点偏移

左偏：图像左陡右缓，$f(x_1)=f(x_2)\implies x_1+x_2>2x_0$

右偏：图像左缓右陡，$f(x_1)=f(x_2)\implies x_1+x_2<2x_0$

4 种题型：$x_1+x_2>2x_0,x_1+x_2<2x_0,x_1x_2<x_0^2,x_1x_2>x_0^2$

3 种方法：

1. 差值 / 比值代换，令 $t=x_2-x_1>0$ 或 $\displaystyle t=\frac{x_2}{x_1}>1$，把其他的量都以 $t$ 表示。
2. 对均不等式：$$\red{\boxed{\sqrt{x_1x_2}<\frac{x_1-x_2}{\ln x_1-\ln x_2}<\frac{x_1+x_2}{2}}}\ \ \ \ \ \ \ \ \ \ x_1>x_2>0$$
3. 构造对称“差函数”：$F(x)=f(x)-f(2x_0-x)$ 或 $\displaystyle F(x)=f(x)-f\left(\frac{x_0^2}{x}\right)$

- 对均不等式证明：

左边：令 $\displaystyle t=\frac{x_1}{x_2},x_1=tx_2$，原式化为 $\displaystyle\sqrt{tx_1x_2}<\frac{tx_2-x_2}{\ln(tx_2)-\ln x_2}\implies \sqrt{t}<\frac{t-1}{\ln t}$，只要证明 $\displaystyle f(t)=\ln t-\frac{t-1}{\sqrt{t}}<0$ 即可。$\displaystyle f'(t)=-\frac{(\sqrt{t}-1)^2}{2t\sqrt{t}}<0,f(t)<f(1)=0$.

右边：令 $\displaystyle t=\frac{x_1}{x_2},x_1=tx_2$，原式化为 $\displaystyle\frac{tx_2-x_2}{\ln(tx_2)-\ln x_2}<\frac{tx_2+x_2}{2}\implies \frac{t-1}{\ln t}<\frac{t+1}{2}$，只要证明 $\displaystyle g(t)=\ln t-\frac{2(t-1)}{t+1}>0$ 即可。$\displaystyle g'(t)=\frac{(t-1)^2}{t(t+1)^2}>0,g(t)>g(1)=0$.

---

例 1：$f(x)=e^x-ax$ 有两个零点 $x_1,x_2$，证明 $x_1+x_2>2$.

1. 差值代换：$x_1>x_2,t=x_1-x_2>0,x_1=x_2+t,\displaystyle\because\begin{cases}e^{x_1}=ax_1\\e^{x_2}=ax_2\end{cases}\\\therefore\begin{cases}a(x_1+x_2)=e^{x_1}+e^{x_2}\\a(x_1-x_2)=e^{x_1}-e^{x_2}\end{cases}\implies x_1+x_2=\frac{(x_1-x_2)(e^{x_1}+e^{x_2})}{e^{x_1}-e^{x_2}}=\frac{(x_1-x_2)(e^{x_1-x_2}+1)}{e^{x_1-x_2}-1}=\frac{t(e^t+1)}{e^t-1}$

只要证 $\displaystyle\frac{t(e^t+1)}{e^t-1}>2$ 即可，导两次可证，亦可用不等式 $\displaystyle t>\frac{2(e^t-1)}{e^t+1}$ 得到。

2. 比值代换：$\displaystyle x_1>x_2,t=\frac{x_1}{x_2}>1,x_1=tx_2,\displaystyle\because\frac{e^{x_1}}{x_1}=\frac{e^{x_2}}{x_2},\therefore x_1=\frac{t\ln t}{t-1},x_2=\frac{\ln t}{t-1}\\x_1+x_2=\frac{(t+1)\ln t}{t-1}$，只要证 $\displaystyle\frac{(t+1)\ln t}{t-1}>2$ 即可。

3. 对均不等式：由 $\begin{cases}e^{x_1}=ax_1\\e^{x_2}=ax_2\end{cases}$ 得 $\begin{cases}x_1=\ln a+\ln x_1\\x_2=\ln a+\ln x_2\end{cases}$ 得 $x_1-x_2=\ln x_1-\ln x_2$.

4. 构造差函数：$\displaystyle f(x)=0\implies a=\frac{e^x}{x}=g(x),g(x_1)=g(x_2),g'(x)=\frac{(x-1)e^x}{x^2}$

$g(x)$ 在 $(0,1)\downarrow(1,+\infty)\uparrow$，设 $0<x_1<1<x_2$，则 

$$x_1+x_2>2\iff x_2>2-x_1>1\iff g(x_2)>g(2-x_1)\iff g(x_1)>g(2-x_1)$$

$h(x)=g(x)-g(2-x)\ (0<x<1),h'(x)=g'(x)+g'(2-x)<0$

$h(x)$ 在 $(0,1)\downarrow,h(x)>h(1)=0$，即 $g(x_1)>g(2-x_1)$ 恒成立。

练 1：证明 $x_1+x_2<2\ln a,0<x_1x_2<1$.

---

例 2：$f(x)=\ln x-ax$ 有两个零点 $x_1,x_2(x_1<x_2)$，证明 $\displaystyle \frac{2}{a}<x_1+x_2<\frac{2}{a^2e}$.

解：首先 $\displaystyle a\in\left(0,\frac{1}{e}\right)$，然后

$$\begin{cases}\ln x_1=ax_1\\\ln x_2=ax_2\end{cases}\implies \ln x_2-\ln x_1=a(x_2-x_1)\implies\frac{1}{a}=\frac{x_2-x_1}{\ln x_2-\ln x_1}<\frac{x_1+x_2}{2}$$

令 $\boxed{F(x)=e\ln^2x-2x}$ 为单调减函数，

$$F(x_1)>F(x_2)\iff e(\ln x_1+\ln x_2)(\ln x_2-\ln x_1)<2(x_2-x_1)\\\implies\frac{2}{a}>e(\ln x_1+\ln x_2)=ea(x_1+x_2)\implies x_1+x_2<\frac{2}{a^2e}$$

练 2：证明 $x_1x_2>e^2$. 更难的：证明 $\displaystyle x_1+x_2>\frac{10}{3a}-\frac{4e}{3}>\frac{3}{a}-e>\frac{2}{a}$.

---

（ 切线夹 + 极值点偏移 ）例 3：【2021 I 卷 T22】已知函数 $f(x)=x(1-\ln x)$.

$(1)$ 讨论 $f(x)$ 的单调性。

$(2)$ 设 $a,b$ 是两个不相等的正数，且 $b\ln a-a\ln b=a-b$，证明：$\displaystyle 2<\frac{1}{a}+\frac{1}{b}<e$.

解：$(1)\ f'(x)=-\ln x,f(x)$ 在 $(0,1)\uparrow,(1,+\infty)\downarrow$

$(2)$ $b\ln a-a\ln b=a-b\implies\displaystyle\frac{1}{a}\left(1-\ln\frac{1}{a}\right)=\frac{1}{b}\left(1-\ln\frac{1}{b}\right)\iff f\left(\frac{1}{a}\right)=f\left(\frac{1}{b}\right)$

显然，题目转化为 $g(x)=x\ln x-x-m$ 有两个零点 $x_1,x_2$，证明 $2<x_1+x_2<e$。

设 $x_1>x_2$，令 $\displaystyle \boxed{h(x)=x\ln x-\frac{x^2}{2}},h'(x)=\ln x+1-x\leq 0\implies h(x_1)<h(x_2)$。

$$x_1\ln x_1-\frac{x_1^2}{2}<x_2\ln x_2-\frac{x_2^2}{2}\implies x_1\ln x_1-x_2\ln 
...

> 以上内容来自本地高中数学知识库，共检索 3 篇相关文档。


## 4. 网络资源 — 概念讲解

不等式有四种基本形式：大于、小于、大于等于、小于等于。它们用于表示两个数之间的不等关系。不等式的基本性质包括加减同数不变、乘除同负数反向。

参考资料：

1. [不等式 - 数学理解型学习](https://math.learnm.org?mc=%E4%B8%8D%E7%AD%89%E5%BC%8F)
   - 摘要：定义和含义. 不等式，指的是，表示两个表达式之间不相等关系的一种形式。 它可以表达为如下的几类形式: 大于，记作" > "; 小于，记作" < "; 大于等于，记作" ≥ "; 小于等于，
2. [不等式（代数公式）_百度百科](https://baike.baidu.com/item/%E4%B8%8D%E7%AD%89%E5%BC%8F/91125)
   - 摘要：# 不等式. 用符号“>”“<”表示大小关系的式子，叫作不等式。用“≠”表示不等关系的式子也是不等式。. 一般地，用纯粹的大于号“>”、小于号“<”表示大小关系的式子，叫作不等式。用“≠”表示不等关系的式子也是不等式。. ：含有一个未知数(即一元),并且未知数的次数是1次(即一次)的不等式。如3-. ## 基本性质. ①不等式性质1：不等式的两边同时加上（或减去）同一个数（或式子），不等号的方向不变；. ③不等式性质3：不等式的两边同时乘（或除以）同一个负数，不等号的方向变。. ## 常用定理. ①不等式F（x）< G（x）与不等式 G（x）>F（x）同解。. ②如果不等式F（x） < G（x）的定义域被解析式H（ x ）的定义域所包含，那么不等式 F（x）. H（x）的定义域所包含，并且H（x）>0，那么不等式F(x)H（x）G（x）同解。. ④不等式F（x）G（x）>0与不等式同解；不等式F（x）G（x）. ## 定理口诀. ## 注意事项. 上表示出来，数轴上的点把数轴分成若干段，如果数轴的某一段上面表示解集的线的条数与不等式的个数一样，那么这段就是不等式组的解集。有几个就要几个。. 在确定一元二次不等式时，a>0，Δ=b^2-4ac>0时，不等式解集可用". ## 证明方法. ①作差比较法：根据a-b>0↔a>b，欲证a>b，只需证a-b>0；. <1，则a<b。运用商比法的一般步骤是：作商→变形→判断商式与1的大小关系→下结论. 由于“分析法”证题书写不是太方便，所以有时我们可以利用分析法寻找证题的途径，然后用“综合法”进行表述。. ### 数学归纳法. 证明不等式时，首先假设要证明的命题的反面成立，把它作为条件和其他条件结合在一起，利用已知定义、定理、公理等基本原理逐步推证出一个与命题的条件或已证明的定理或公认的简单事实相矛盾的结论，以此说明原假设的结论不成立，从而肯定原命题的结论成立的方法称为. ,i=1,2,3,...,n中至少一方全为零。. 1.设xi∈R,yi>0 (i=1,2,…,n)则，当且仅当bi=l\*ai (i=1,2,3,…,n)时取等号。. 2.设ai，bi同号且不为零(i=1,2,…,n)，则，当且仅当b1=b2=…=bn时取等。. ①Cauchy不等式的形式化写法就是：记两列数分别是ai, bi，则有 (∑ai^2) \* (∑bi^2) ≥ (∑ai \* bi)^2. 我们令 f(x) = ∑(ai + x \* bi)^2 = (∑bi^2) \* x^2 + 2 \* (∑ai \* bi) \* x + (∑ai^2) 则我们知道恒有 f(x) ≥ 0. 无实根或只有一个实根的条件，就有 Δ = 4 \* (∑ai \* bi)^2 - 4 \* (∑ai^2) \* (∑bi^2) ≤ 0. ②用向量来证。m=(a1,a2......an) n=(b1,b2......bn) mn=a1b1+a2b2+......+anbn=(a1^+a2^+......+an^)^1/2乘以(b1^+b2^+......+bn^)^1/2乘以cosX． 因为cosX小于等于1，所以：a1b1+a2b2+......+anbn小于等于a1^+a2^+......+an^)^1/2乘以(b1^+b2^+......+bn^)^1/2 ，这就证明了不等式． 柯西不等式的证明方法还有很多种，这里只取两种较常用的证法。. 例（巧拆常数）：设a、b、c 为正数且各不相等。 求证： 2/(a+b)+2/(b+c)+2/(c+a)>9/(a+b+c). ∵a 、b 、c 均为正数 ∴为证结论正确只需证：2(a+b+c)[1/(a+b)+1/(b+c)+1/(c+a)]>9 而2(a+b+c)=(a+b)+(a+c)+(c+b) 又 9=(1+1+1)(1+1+1). 2(a+b+c)[1/(a+b)+1/(b+c)+1/(c+a)]=[(a+b)+(a+c)+(b+c)][1/(a+b)+1/(b+c)+1/(c+a)]≥(1+1+1)(1+1+1)=9 又 a、b 、c 各不相等，故等号不能成立 ∴原不等式成立。. 对于两组有序的实数x1≤x2≤…≤xn，y1≤y2≤…≤yn，设yi1，yi2，…，yin是后一组的任意一个排列，记S=x1yn+x2yn-1+…+xny1，M=x1yi1+x2yi2+…+xnyin，L=x1y1+x2y2+…+xnyn，那么恒有S≤M≤L。. 当且仅当x1=x2=……=xn且y1=y2=……yn时，等号成立。. 若a>b，c=d，则ac>bd(假，因为c，d符号不定). 若a+c>c+b，则a>b；(真). R且a>b，比较a³-b³与ab²-a²b的大小。(≥). 设a>b，n是偶数且n∈N\*，试比较an+bn与an-1b+abn-1的大小。. 说明：本例条件是a>b，与正值不等式乘方性质相比在于缺少了a，b为正值这一条件，为此我们必须对a，b的取值情况加以分类讨论。因为a>b，可由三种情况(1)a>b≥0；(2)a≥0>b；(3)0>a>b。由此得到总有an+bn>an-1b+abn-1。通过本例可以开始渗透分类讨论的数学思想。. 同济大学数学系，苏志平著 ．高等数学： 高等教育出版社，2014. 苏州：苏州大学出版社, 2019.09:42. 北京：金盾出版社, 2015.05.P45.](/wikiui/Main/referencepic? lemmaTitle=不等式&lemmaId=91125&uuid=tN9OON4qXYRP&versionId=775016891). ## 科普中国. ### 本词条认证专家为. ©2026 Baidu 使用百度前必读 | 百科协议 | 隐私政策 | 百度百科合作平台 | 京ICP证030173号.
3. [高三数学复习知识点-不等式 - 知乎专栏](https://zhuanlan.zhihu.com/p/370005781)
   - 摘要：不等式的基本概念. （1） 不等（等）号的定义：a-b>0<=>a>b;a-b=0<=>a=b;a-b<0<=>a<b. （2） 不等式的分类：绝对不等式；条件不等式；矛盾不等式. （3） 同向不等式与异向不等式.
4. [不等式 - 維基百科，自由嘅百科全書](https://zh-yue.wikipedia.org/wiki/%E4%B8%8D%E7%AD%89%E5%BC%8F)
   - 摘要：* 5 「正正得正，正負得負，負正得正，負負得正」. # 不等式. **不等式**（英文：inequality），通俗講法叫**唔等如**或者**唔等於**，係數學上一個基本概念，喺任何數學領域入面都會出現或者用到，最常見嘅就係數學分析。不等式係嚟自於實數嘅三叉性質，但係佢推廣去好多其他地方。. * {\displaystyle a>b}，{\displaystyle a}大過{\displaystyle b}。. * {\displaystyle a\geq b}，{\displaystyle a}大過或者等於{\displaystyle b}。. 考慮{\displaystyle \mathrm {P} }係{\displaystyle \mathbb {R} }嘅一個子集，{\displaystyle \mathrm {P} }係一個整實數嘅子集，然後{\displaystyle \mathrm {P} }符合以下三項特性：. * 如果{\displaystyle a,b\in \mathrm {P} }，咁樣{\displaystyle a+b\in \mathrm {P} }。. * 如果{\displaystyle a,b\in \mathrm {P} }，咁樣{\displaystyle a\times b\in \mathrm {P} }。. + {\displaystyle a\in \mathrm {P} }. * 如果{\displaystyle a-b\in \mathrm {P} }，就可以寫做{\displaystyle a>b}或者{\displaystyle b<a}。. * 如果{\displaystyle a-b\in \mathrm {P} \cup \{0\}}，就可以寫做{\displaystyle a\geq b}或者{\displaystyle b\leq a}。. 喺邏輯上，{\displaystyle 1\leq 2}係合理無錯嘅。. * 如果{\displaystyle a>b}，咁{\displaystyle a+c>b+c}。. * 如果{\displaystyle a>b}同埋{\displaystyle c>0}，咁{\displaystyle ca>cb}。. 假設{\displaystyle a>b}同埋{\displaystyle b>c}，咁樣{\displaystyle a-b\in \mathrm {P} }同埋{\displaystyle b-c\in \mathrm {P} }。. 假設{\displaystyle a>b}，咁樣{\displaystyle a-b\in \mathrm {P} }。. 假設{\displaystyle a>b}同埋{\displaystyle c>0}，咁樣{\displaystyle a-b\in \mathrm {P} }同埋{\displaystyle c\in \mathrm {P} }。. 用常理得知{\displaystyle ca-cb=c(a-b)}，利用三叉性質得知，{\displaystyle ca-cb\in \mathrm {P} }。. 用常理得知{\displaystyle (-c)a-(-c)b=(-c)(a-b)}，利用三叉性質得知，{\displaystyle (-c)a-(-c)b\in \mathrm {P} =cb-ca\in \mathrm {P} }。. 如果{\displaystyle a\in \mathbb {R} }同埋{\displaystyle a\neq 0}，咁{\displaystyle a^{2}>0}. 利用三叉性質得知，所有唔等於零嘅數字都係{\displaystyle a\in \mathrm {P} }或者{\displaystyle -a\in \mathrm {P} }。. 「正正得正，正負得負，負正得正，負負得正」其實係嚟自不等式，而且係可以證明。. 假設{\displaystyle ab>0}，咁即係話：. * {\displaystyle a>0}同埋{\displaystyle b>0}；或者. * {\displaystyle a<0}同埋{\displaystyle b<0}.
5. [高中数学/不等式与数列/数列与通项公式的概念 - 维基教科书](https://zh.wikibooks.org/wiki/%E9%AB%98%E4%B8%AD%E6%95%B0%E5%AD%A6/%E4%B8%8D%E7%AD%89%E5%BC%8F%E4%B8%8E%E6%95%B0%E5%88%97/%E6%95%B0%E5%88%97%E4%B8%8E%E9%80%9A%E9%A1%B9%E5%85%AC%E5%BC%8F%E7%9A%84%E6%A6%82%E5%BF%B5)
   - 摘要：具有分式形式的递推式有比较复杂的求解方法。但是有一类分式形式的递推式实际上等价于很容易求解的周期数列，因此经常会出现在不需要给出详细过程的选择题或填空题中。

## 5. 网络资源 — 视频推荐

以下是 Bilibili 等平台中与该知识点相关的讲解视频：

1. [五分钟讲解均值不等式典型题-乘1法/利用基本不等式求最小值](https://www.bilibili.com/video/BV1kV4y157mE)
   - 摘要：App. 求极值的8种数学方法| 二次函数、导数、三角函数变换、均值不等式、费马定理、罗尔定理、滑道平抛水平距离、斜面下滑最短时间、拉力最值、摩擦角.
2. [调和分析的hardy不等式的离散版本惊现！链接不同的数学](https://www.bilibili.com/video/BV1xT4y1g7mC)
   - 摘要：App. 按摩不等式: 去的越多，服务越差! Holder不等式解释了技师的决策原理. 代数几何太难，华师教授们集体采用的最高效学数学的. 2.9万 21. 08:29.
3. [基本不等式20种题型基础篇1-6题，一个视频全掌握，先学先会不学不会](https://www.bilibili.com/video/BV1op4y1F7Cv)
   - 摘要：基本不等式20种题型基础篇1-6题，一个视频全掌握，先学先会不学不会. 高中数学许安强. 相关推荐. 查看更多. 长郡中学高一压轴题，绝对值函数分类讨论去
4. [方程和不等式】【高中数学】【必修一】【人教版A版】【新教材讲解 ...](https://www.bilibili.com/video/BV1PG4y1t7mz)
   - 摘要：基本不等式19种方法（上集）. 【全190集】【高中数学】高一数学必修一同步全集 ... 数学必修一数学附高清完整版＋讲义!建议收藏！！ 3.1函数的概念及其表示:练习题
5. [初中数学:含参不等式讲解](https://www.bilibili.com/video/BV1x7411f7aJ)
   - 摘要：初中数学:含参不等式讲解. 初中数学吴老师. 相关推荐. 查看更多. 初中数学:不等式 ... 八下分式方程：有增根和无解是一个意思吗？ 八下：尺规作图如何作三角形的高

## 6. 网络资源 — 题目练习

There are several forms of inequalities in mathematics, including linear, quadratic, and absolute value inequalities. Common methods include solving directly and applying properties like the AM-GM inequality. Practice problems help master these techniques.

题目资料：

1. [数学解题思路最终版第二章不等式 - 知乎专栏](https://zhuanlan.zhihu.com/p/1907183988851873182)
   - 摘要：关于不等式的题目主要有2种类型，一种是直接解不等式，通常思路简单明了，只需要细心和耐心地分析计算即可，另一种是不等式的综合应用，通常具有一定难度，需要
2. [高中数学/不等式与数列/常用不等式补充 - 维基教科书](https://zh.wikibooks.org/wiki/%E9%AB%98%E4%B8%AD%E6%95%B0%E5%AD%A6/%E4%B8%8D%E7%AD%89%E5%BC%8F%E4%B8%8E%E6%95%B0%E5%88%97/%E5%B8%B8%E7%94%A8%E4%B8%8D%E7%AD%89%E5%BC%8F%E8%A1%A5%E5%85%85)
   - 摘要：> 设{\displaystyle x_{1},x_{2},\ldots ,x_{n}}为{\displaystyle n}个正实数，称{\displaystyle \mathbf {A} _{n}={\frac {x_{1}+x_{2}+\cdots +x_{n}}{n}}}为它们的**算术平均数**（**arithmetic mean**），称![{\displaystyle \mathbf {G} _{n}={\sqrt[{n}]{x_{1}\cdot x_{2}\cdots x_{n}}}}](https://wikimedia.org/api/rest_v1/media/math/render/svg/0680c57ccadf5889f914dfe4d065858a0bea9dc2)为它们的**几何平均数**（**geometric mean**）。. Crystal Clear action edit 相关例题1： 已知0 < x < 1，求函数{\displaystyle f(x)=-x^{3}-x^{2}+x+1}的最大值。. {\displaystyle {\begin{array}{l}f(x)=-x^{2}(x+1)+(x+1)=(1-x^{2})(x+1)=(1-x)(1+x)^{2}\\=4\cdot (1-x)\cdot {\frac {1+x}{2}}\cdot {\frac {1+x}{2}}\leq 4((1-x)+{\frac {{\frac {x+1}{2}}+{\frac {x+1}{2}}}{3}})^{3}={\frac {32}{27}}\end{array}}}. 上式中的等号当且仅当{\displaystyle {\frac {x+1}{2}}=1-x}（即{\displaystyle x={\frac {1}{3}}}）时成立。. Crystal Clear action edit 相关例题2： 求函数{\displaystyle f(x)=x^{2}{\sqrt {1-x^{2}}}\quad (0<x<1)}的最大值。. {\displaystyle f(x)={\sqrt {x^{4}(1-x^{2})}}={\sqrt {4\cdot {\frac {x^{2}}{2}}\cdot {\frac {x^{2}}{2}}\cdot (1-x^{2})}}}. {\displaystyle {\frac {x^{2}}{2}}\cdot {\frac {x^{2}}{2}}\cdot (1-x^{2})\leq ({\frac {{\frac {x^{2}}{2}}+{\frac {x^{2}}{2}}+(1-x^{2})}{3}})^{3}={\frac {1}{27}}}. 上式中的等号当且仅当{\displaystyle {\frac {x^{2}}{2}}=(1-x^{2})}（即{\displaystyle x={\frac {\sqrt {6}}{3}}}）时成立。. 所以{\displaystyle f(x)\leq {\sqrt {4\cdot {\frac {1}{27}}}}={\frac {2{\sqrt {3}}}{9}}}，即{\displaystyle f(x)_{max}=f({\frac {\sqrt {6}}{3}})={\frac {2{\sqrt {3}}}{9}}}。. {\displaystyle f(x)\leq ({\frac {2x+(2+x)+3(2-x)}{3}})^{3}={\frac {8^{3}}{27}}}. ![{\displaystyle {\begin{array}{l}\left\{{\begin{array}{l}a^{3}+1^{3}+1^{3}\geq 3{\sqrt[{3}]{a^{3}\cdot 1^{3}\cdot 1^{3}}}=3a\\b^{3}+1^{3}+1^{3}\geq 3{\sqrt[{3}]{a^{3}\cdot 1^{3}\cdot 1^{3}}}=3b\end{array}}\right.\\\Rightarrow a^{3}+b^{3}+4=(a^{3}+1^{3}+1^{3})+(b^{3}+1^{3}+1^{3})\geq 3a+3b=3(a+b)\\\Rightarrow {\frac {a^{3}+b^{3}+4}{3}}\geq a+b\quad \Rightarrow \quad {\frac {2+4}{3}}\geq a+b\quad \Rightarrow \quad a+b\leq 2\end{array}}}](https://wikimedia.org/api/rest_v1/media/math/render/svg/1604262df34f288aadff068c9213c30b068210d9). {\displaystyle {\begin{array}{l}\left\{{\begin{array}{l}1\cdot a\cdot a\leq {\frac {1^{3}+a^{3}+a^{3}}{3}}\\1\cdot b\cdot b\leq {\frac {1^{3}+b^{3}+b^{3}}{3}}\\1\cdot a\cdot b\leq {\frac {1^{3}+a^{3}+b^{3}}{3}}\end{array}}\right.\\\Rightarrow a^{2}+b^{2}+5ab\leq {\frac {1+a^{3}+a^{3}}{3}}+{\frac {1+b^{3}+b^{3}}{3}}+5\cdot {\frac {1+a^{3}+b^{3}}{3}}={\frac {7+7(x^{3}+y^{3})}{3}}\end{array}}}. {\displaystyle {\sqrt {\frac {a^{2}+b^{2}+c^{2}}{3}}}\geq {\frac {a+b+c}{3}}={\frac {1}{3}}}. (1){\displaystyle {\frac {1}{a}}+{\frac {1}{b}}+{\frac {1}{c}}\geq 3{\sqrt {3}}}.
3. [[PDF] 一元一次不等式的應用](https://www.naer.edu.tw/upload/1/16/doc/864/%E5%B7%AE%E5%8C%96%E6%87%89%E7%94%A8%E7%94%9F.pdf)
   - 摘要：一元一次不等式的 應用 單元 1 1 1不等式的加法與減法 解一元一次方程式 x＋5＝7 時，利用等量公理在等號兩邊同時減 5，得 x＝2；在不等 式中，是否也能用同樣的方法運算呢？ 一元一次不等式的運算規則 1 請把下列表格的空格填上： 原不等式 任務 新的不等式 不等號的方向 （填 「變」 或 「不變」 ） 5＞3 不等號兩邊同時 「加 7 」 12＞10 不變 －4＞－6 不等號兩邊同時 「加 7 」 4≧－6 不等號兩邊同時 「加 7 」 3＜5 不等號兩邊同時 「加 7 」 －6＜－4 不等號兩邊同時 「加 7 」 －6≦4 不等號兩邊同時 「加 7 」 原不等式 任務 新的不等式 不等號的方向 （填 「變」 或 「不變」 ） 5＞3 不等號兩邊同時 「減 2 」 3＞1 不變 －4＞－6 不等號兩邊同時 「減 2 」 4≧－6 不等號兩邊同時 「減 2 」 3＜5 不等號兩邊同時 「減 2 」 －6＜－4 不等號兩邊同時 「減 2 」 －6≦4 不等號兩邊同時 「減 2 」 任務 6 2 討論 1從上列表格，你觀察到什麼？ 21 如果 x＞3，在不等號兩邊同時加一個數字 c，則 x＋c＞3＋c 是對的嗎？請舉例說明。 2 如果 x＜3，在不等號兩邊同時加一個數字 c，則 x＋c＜3＋c 是對的嗎？請舉例說明。 31如果 x≧3，在不等號兩邊同時加一個數字 c，結果會如何？請舉例說明。 2如果 x≦3，在不等號兩邊同時加一個數字 c，結果會如何？請舉例說明。 4如果 a＞b 在不等號兩邊同時減一個數字 c，結果會如何？請舉例說明。 7 3 一元一次不等式的運算規則和一元一次方程式的運算規則很類似；當不等式為 x＞3 時，很容易可以看出只要大於 3 的數都是 x＞3 這個不等式的解；不等式的形式為 2x＋1＞ 3 時，便不容易看出它的解，若能將 2x＋1＞3 整理成 x＞a 的形式，就可以解決不等式的問題。 在數線上，以右為正向，則愈右邊的點代表的數就愈大，如圖一，可知 a＞b。 將 a、b 同時向右移動 c 單位長，移動後 a＋c 仍然在 b＋c 的右邊，如圖二，可知 a＋c＞b＋c。 同理，將 a、b 同時向左移動 c 單位長， 移動後 a－c 仍然在 b－c 的右邊，如圖三， 可知 a－c＞b－c。 例如：7＞5，在不等式兩邊同時加 3→7＋3＞5＋3→10＞8； 7＞5，在不等式兩邊同時減 3→7－3＞5－3→4＞2。 小試身手 1 在 中填上＞、＜、≧或≦。 13＋5 2＋5 23＋ （－5） 2＋ （－5） 2 在 中填上＞、＜、≧或≦。 1若 x＋4＜5，則 （x＋4） －4 5－4 2若 3x－2≧5，則 （3x－2） ＋2 5＋2 8 4 2不等式的乘法與除法 在解一元一次方程式 3x＝7 時，利用等量公理在等號兩邊同時乘 1 3 ， 得到 x＝ 7 3 ；在不等式中，是否也能用同樣的方法運算呢？ 請把下列表格的空格填上 ： 原不等式 任務 新的不等式 不等號的方向 （填 「變」 或 「不變」 ） 5＞3 不等號兩邊同時 「乘 7 」 35＞21 不變 －4＞－6 不等號兩邊同時 「乘 7 」 4≧－6 不等號兩邊同時 「乘 7 」 3＜5 不等號兩邊同時 「乘 7 」 －6＜－4 不等號兩邊同時 「乘 7 」 －6≦4 不等號兩邊同時 「乘 7 」 原不等式 任務 新的不等式 不等號的方向 （填 「變」 或 「不變」 ） 5＞3 不等號兩邊同時 「乘－3 」 －4＞－6 不等號兩邊同時 「乘－3 」 4≧－6 不等號兩邊同時 「乘－3 」 3＜5 不等號兩邊同時 「乘－3 」 －6＜－4 不等號兩邊同時 「乘－3 」 －6≦4 不等號兩邊同時 「乘－3 」 任務 9 5 討論 1從上列表格，你觀察到什麼？ 21 如果 x＞3，在不等號兩邊同時乘一個正數 c，則 x×c＞3×c 是對的嗎？請舉例說明。 2 如果 x＞3，在不等號兩邊同時乘一個負數 c，則 x×c＞3×c 是對的嗎？ 請舉例說 明。 31 如果 x≦3，在不等號兩邊同時乘一個正數 c，結果會如何？請舉例說明。 2 如果 x≦3，在不等號兩邊同時乘一個負數 c，結果會如何？請舉例說明。 4如果 a＞b，在不等號兩邊同時乘一個數字 c，結果會如何？請舉例說明。 10 6 前文提過，若能將不等式整理成 x＞a 的形式，就很容易看出不等式的解；從完成表格 過程中，知道一元一次不等式與方程式的不同在於：當不等式兩邊同時乘正數時，不等號 的方向是不變的；但當不等式兩邊同乘負數時，不等號的方向要改變。 例如：求一元一次不等式 3x＞－9
4. [2024高考数学基本不等式的应用重点难点和经典题型_北京高考在线](https://www.gaokzx.com/gk/gaokao/121976.html)
   - 摘要：# 2024高考数学基本不等式的应用重点难点和经典题型. 2024-05-09 16:28|编辑: 张老师|阅读: 2576. 基本不等式可以说是高中生的噩梦之一了，虽然公式比较简单，但是它形式多样，变化多端，让人捉摸不透。. 怎么能更好地掌握基本不等式呢？首先同学们明白“基本不等式”中“基本”的含义吗？认识“基本”二字，是理解“基本不等式”的前提。不等式反映了实数的两种基本运算（即加法和乘法）所引出的大小变化规律，从代数推理和几何直观上都能得到良好理解。. 而“基本不等式”是实际问题当中处理最大（小）值问题的有力工具。并且在高考中，不等式与推理证明又密不可分，分值又比较高，所以不等式这一定理同学们非常有必要学好！. ## 一、基本练习题型. ## 二、经典题型和解题方法. 题型二 常量代换法求最值(乘“1”法). ## 三、解题技巧总结. (1)拼凑的技巧，以整式为基础，注意利用系数的变化以及等式中常数的调整，做到等价变形．. 2、“常量代换法”常用于“已知ax＋by＝m(a，b，x，y均为正数)，求＋的最小值”和“已知＋＝1(a，b，x，y均为正数)，求x＋y的最小值”两种类型．基本步骤为：. (1)将已知条件变形为“表达式＝常数”的形式；. (3)把等于1的表达式与要求最值的表达式相乘(除)，进而变形为“定积的和”或“定和的积”的形式；. 声明：本文由北京高考在线团队（官方微信公众号：bjgkzx）排版编辑，内容来源于网络，如有侵权，请及时联系管理员删除。.
5. [[PDF] 不等式之基本解題方法](https://www.math.sinica.edu.tw/media/pdf/d312/31204.pdf)
   - 摘要：. ., tn < 1, 滿足t1 + t2 + · · · + tn = 1, 則 f(t1a1 + t2a2 + · · · + tnan) ≤t1f(a1) + t2f(a2) + · · · + tnf(an), (2.6) 不等式之基本解題方法 45 如果f 為一嚴格凸函數, 則(2.6) 等號成立若且唯若a1 = a2 = · · · = an。 若f(x) 為凹函數, 則會滿足(2.6) 中將不等號變號之不等式。最常見的詹森不等式是, 若 f(x) 為凸函數且t1 = t2 = · · · = tn = 1/n, 有 f a1 + a2 + · · · + an n  ≤f(a1) + f(a2) + · · · + f(an) n , (2.7) 同理, 若f(x) 為凹函數, 則滿足(2.7) 中將不等號變號之不等式。 例2.7: 對一三角形ABC中, 求證 sin A + sin B + sin C ≤3 √ 3 2 .

## 7. 学习建议

- 先阅读「本地知识库」部分掌握核心定义与公式；
- 对照「思维导图」建立知识框架；
- 观看「视频推荐」中的讲解加深理解；
- 完成「题目练习」中的例题检验掌握程度。
