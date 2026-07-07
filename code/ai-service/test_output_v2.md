# 不等式有几种形式 知识点学习文档

## 本地知识库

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

$$x_1\ln x_1-\frac{x_1^2}{2}<x_2\ln x_2-\frac{x_2^2}{2}\implies x_1\ln x_1-x_2\ln x_2<\frac{1}{2}(x_1+x_2)(x_1-x_2)$$

由已知 $x_1\ln x_1-x_2\ln x_2=x_1-x_2>1$，故 $x_1+x_2>2$。

令 $\displaystyle i(x)=x+f(x)=2x-x\ln x,i'(x)=1-\ln x$ 得 $i(x)<i(e)=e$ 得 $x_2+f(x_2)<e$.

因 $x_1\in(0,1)$，所以 $x_1<x_1(1-\ln x_1)=f(x_1)=f(x_2)$，所以 $x_1+x_2<f(x_2)+x_2<e$.

类似方框中的增强函数：

| 序号  | $f(x)$  | $f'(x)$  |
|:-:|:-:|:-:|
| $1$ | $\displaystyle x\ln x-\frac{x^2}{2}$  | $\displaystyle \ln x+1-x\leq 0$  |
| $2$ | $\displaystyle x\ln x+\ln x-2x$  | $\displaystyle \ln x-1+\frac{1}{x}\geq 0$  |
| $3$ | $\displaystyle \frac{1}{2}x^2\ln x+x-\frac{3x^2}{4}$  | $\displaystyle x\ln x-x+1\geq 0$  |
| $4$ | $\displaystyle e\ln^2x-2x$  | $\displaystyle \frac{2(e\ln x-x)}{x}\leq 0$  |
| $5$ | $\displaystyle ex-\ln x-ex\ln x$  | $\displaystyle -\frac{ex\ln x+1}{x}\leq 0$  |

练 3：已知 $x\ln x=m$ 有两根 $x_1,x_2$，证明 $\displaystyle x_1+x_2>\frac{2}{e}$.

练 4：已知 $\displaystyle x^2\ln x-\frac{x^2}{2}=m$ 有两根 $x_1,x_2$，证明 $\displaystyle x_1+x_2<2$.（ 增强函数 $3$ ）

练 5：已知 $x^2\ln x=m$ 有两根 $x_1,x_2$，证明 $\displaystyle x_1+x_2<\frac{2}{\sqrt{e}}$.

---

例 4：【ZJ 9+1 联盟】$x-\ln x=a$ 有两根 $x_1,x_2$，证明 $x_1+x_2>a+1$.

目标变成

$$(x_1+x_2)(x_1-x_2)>(a+1)(x_1-x_2)\iff x_1^2-(a+1)x_1>x_2^2-(a+1)x_2\\ \iff x_1(x_1-a-1)>x_2(x_2-a-1)\iff x_1(\ln x_1-1)>x_2(\ln x_2-1)$$

选用增强函数 $2$，令 $F(x)=x\ln x-x-(x-\ln x)=x\ln x+\ln x-2x$ 为单调增函数，由 $F(x_1)>F(x_2)$ 即得答案。

为什么这样构造 ？“极值点偏移”及其衍生问题的本质，就是在一个增强函数中拆分出两个或多个极值点相同的单峰子函数，对其中一个子函数赋予一个等式条件，要求证明另一个子函数的相关不等关系。这个母函数应满足如下要求：

1. 在定义域内单调

2. 导数有零点，且与子函数的极值点一致（ 这样能够保证增强函数在导数零点附近的增减趋势极其平缓，使不等式的精度达到最大 ）

我们随便出一题：

1. 确定一个常用不等式：$\displaystyle x^2\ln x\geq -\frac{1}{2e}\ \ \ \ (\ x=\frac{1}{\sqrt{e}}$ 取等 $)$
2. 适当变形构造函数：$\displaystyle F'(x)=\frac{2ex^2\ln x+1}{x^2}\geq 0$
3. 求原函数（ 增强函数 ）：$\displaystyle F(x)=2ex\ln x-2ex-\frac{1}{x}$
4. 在增强函数中剔除 $f(x)=2ex\ln x-ex$，极值点为 $\displaystyle x=\frac{1}{\sqrt{e}}$，$\displaystyle F(x)=2ex\ln x-ex-(ex+\frac{1}{x})$. 那么 $\displaystyle g(x)=ex+\frac{1}{x}$ 极值点也为 $\displaystyle x=\frac{1}{\sqrt{e}}$！
5. 给 $f(x)$ 赋予等式：$2x_1\ln x_1-x_1=2x_2\ln x_2-x_2$，由 $x_1
...

## 思维导图

```mermaid
mindmap
  root((不等式有几种形式))
    定义
      题型分类
      恒等变形
      条件转化
    性质
      左偏右偏
      对称结构
      极值点偏移
    公式
      四类构造式
      均值不等式
      差值比值式
    方法
      差值代换
      比值代换
      构造差函数
      增强函数法
    应用
      零点位置
      和差估计
      积和估计
      夹逼证明
    模型
      导函数加常数
      幂乘构造
      指数构造
      对数构造
```

## 概念讲解

不等式有四种基本形式：大于、小于、大于等于、小于等于。它们用于表示两个数之间的不等关系。不等式的基本性质包括加减同数不变、乘除同负数反向。
