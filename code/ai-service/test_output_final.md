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

$$x_1\ln x_1-\frac{x_1^2}{2}<x_2\ln x_2-\frac{x_2^2}{2}\implies x_1\ln x_1-x_2\ln 
...

## 思维导图

```mermaid
mindmap
  root((不等式有几种形式))
    定义
      题型分类
      条件转化
      结论比较
      构造证明
    公式
      差值代换
      比值代换
      对均不等式
      切线夹逼
    方法
      构造函数
      极值偏移
      差函数法
      单调性判定
    应用
      导数不等式
      零点分析
      极值点偏移
      参数求证
    典型模型
      f'大于k
      xf'加nf
      指数型构造
      对数型构造
    重点结论
      左偏判定
      右偏判定
      对称差函数
      四类题型
```

## 概念讲解

不等式有四种基本形式：大于、小于、大于等于、小于等于。它们用于表示两个数之间的不等关系。不等式的基本性质包括加减同数不变、乘除同负数反向。
