# NumPy 学习笔记

> 来源：Cursor Agent 对话整理  
> 项目：`f:\cursor project\numpy`  
> 最后更新：2026-05-29

---

## 目录

- [1. 基础概念](#1-基础概念)
- [2. 随机画布与统计量](#2-随机画布与统计量)
- [3. 对象方法 vs 模块函数](#3-对象方法-vs-模块函数)
- [4. 皮尔逊相关系数](#4-皮尔逊相关系数)
- [5. 数组创建](#5-数组创建)
- [6. arange 与 reshape](#6-arange-与-reshape)
- [7. 二维/多维数组切片](#7-二维多维数组切片)
- [8. Jupyter 与运行环境](#8-jupyter-与运行环境)
- [9. 代码片段汇总](#9-代码片段汇总)
- [10. 易错点与问答](#10-易错点与问答)
- [11. 待复习](#11-待复习)

---

## 1. 基础概念

### 1.1 `import numpy as np` 里的 `np` 是什么？

**一句话：** `np` 是 `numpy` 的别名，不是固定关键字，写成 `as np` 是约定俗成。

**要点：**
- `import numpy` → 导入包
- `as np` → 起短名字，后面写 `np.array()` 而不是 `numpy.array()`
- 可以改成别的名字（如 `import numpy as x`），但不建议，因为大家约定都用 `np`

**相关代码：**

```python
import numpy as np

arr = np.array([1, 2, 3])
# 等价于 numpy.array([1, 2, 3])
```

---

## 2. 随机画布与统计量

### 2.1 创建 10×10 随机画布

**代码：**

```python
import numpy as np

canvas = np.random.randint(0, 256, (10, 10), dtype=np.uint8)
```

| 部分 | 含义 |
|------|------|
| `np.random.randint` | 生成随机整数 |
| `0, 256` | 范围 0～255（上界 256 不包含） |
| `(10, 10)` | 10 行 × 10 列 |
| `dtype=np.uint8` | 无符号 8 位整数，适合 0～255 的像素值 |

### 2.2 基本属性

```python
canvas.shape   # (10, 10) 形状
canvas.size    # 100 元素个数
canvas.dtype   # uint8 数据类型
```

### 2.3 描述性统计

```python
canvas.min()           # 最小值
canvas.max()           # 最大值
canvas.mean()          # 平均值
np.median(canvas)      # 中位数
canvas.std()           # 标准差
canvas.var()           # 方差
```

### 2.4 众数（出现最多的值）

```python
vals, counts = np.unique(canvas, return_counts=True)
mode = vals[counts.argmax()]
```

- `np.unique`：得到每个不同数值及其出现次数
- `counts.argmax()`：出现次数最多的下标
- `vals[...]`：该下标对应的值

### 2.5 偏度（skewness）

```python
flat = canvas.astype(np.float64).ravel()
m, s = flat.mean(), flat.std()
skewness = 0.0 if s == 0 else np.mean(((flat - m) / s) ** 3)
```

| 步骤 | 含义 |
|------|------|
| `astype(np.float64)` | 转浮点，避免整数运算问题 |
| `ravel()` | 展平成一维 |
| `((flat - m) / s) ** 3` | 标准化后的立方 |
| `s == 0` 时返回 0.0 | 全部相同则偏度为 0 |

偏度描述分布是否左偏、右偏或对称。

### 2.6 corrcoef 与 cov 对 10×10 画布的含义

```python
np.corrcoef(canvas)   # 10×10 相关矩阵（默认每行是一个变量）
np.cov(canvas)        # 10×10 协方差矩阵
```

随机像素之间通常没有真实规律，这些结果更像练 API，业务含义有限。

---

## 3. 对象方法 vs 模块函数

### 3.1 核心结论

- `canvas.min()` 是 **数组对象的方法**
- `np.corrcoef(canvas)` 是 **numpy 模块的函数**
- 不是"简单用 `.xxx`，复杂用 `np.xxx`"，而是 **NumPy 作者给哪些功能做了对象方法、哪些只做了模块函数**

### 3.2 对比表

| 写法 | 例子 | 说明 |
|------|------|------|
| 对象方法 | `.min()`, `.max()`, `.mean()`, `.std()` | 对数组做简单归约统计 |
| 模块函数 | `np.median()`, `np.unique()`, `np.corrcoef()`, `np.cov()` | 没有对应的 `.xxx()` 方法 |

### 3.3 mean() vs corrcoef() 在算什么

**`canvas.mean()`**：100 个元素压成 **1 个数**（整体平均水平）

**`np.corrcoef(canvas)`**：默认把 **每一行** 当作一个变量（10 个数），算行与行之间的相关 → 得到 **10×10 矩阵**

```
mean:     100 个数 → 1 个数
corrcoef: 10 行当作 10 条曲线 → 两两比较 → 10×10 矩阵
```

---

## 4. 皮尔逊相关系数

### 4.1 公式

设有 n 对数据 (x₁,y₁), (x₂,y₂), …, (xₙ,yₙ)：

\[
r = \frac{\sum_{i=1}^{n}(x_i - \bar{x})(y_i - \bar{y})}
{\sqrt{\sum_{i=1}^{n}(x_i - \bar{x})^2} \cdot \sqrt{\sum_{i=1}^{n}(y_i - \bar{y})^2}}
\]

用协方差和标准差表示：

\[
r = \frac{\mathrm{Cov}(X,Y)}{s_X \cdot s_Y}
\]

### 4.2 取值与含义

| r 的范围 | 含义 |
|----------|------|
| r = 1 | 完全正线性相关 |
| r = 0 | 无线性相关（可能有其他关系） |
| r = -1 | 完全负线性相关 |
| 一般 | -1 ≤ r ≤ 1 |

### 4.3 手算小例子

x = [1, 2, 3]，y = [2, 4, 6]（Y 是 X 的 2 倍）→ r = 1

```python
import numpy as np

x = np.array([1, 2, 3])
y = np.array([2, 4, 6])

r = np.corrcoef(x, y)[0, 1]  # 1.0
```

### 4.4 协方差 vs 相关系数

| | 特点 |
|---|------|
| 协方差 Cov(X,Y) | 有量纲，随数据尺度变 |
| 相关系数 r | 无量纲，固定在 -1～1 |

---

## 5. 数组创建

```python
import numpy as np

np.zeros((5, 5))      # 5×5 全 0（默认浮点）
np.ones((5, 5))       # 5×5 全 1
np.eye(5)             # 5×5 单位矩阵（对角线为 1）
np.full((5, 5), 10)   # 5×5 全是 10
np.empty((5, 5))      # 5×5 未初始化（内存垃圾值，不是 0）
```

`print(f"\n", np.zeros((5,5)))` 中：
- `f"\n"`：先换行再打印，输出更易读
- `print(参数1, 参数2)`：多个参数默认用空格隔开

---

## 6. arange 与 reshape

### 6.1 代码

```python
data = np.arange(10, 46).reshape(6, 6)
```

### 6.2 分步理解

**第一步 `np.arange(10, 46)`**：生成 [10, 11, 12, …, 45]，共 36 个数（左闭右开）

**第二步 `.reshape(6, 6)`**：排成 6 行 × 6 列

```
[[10 11 12 13 14 15]
 [16 17 18 19 20 21]
 [22 23 24 25 26 27]
 [28 29 30 31 32 33]
 [34 35 36 37 38 39]
 [40 41 42 43 44 45]]
```

元素个数必须匹配：36 个数才能 reshape 成 6×6。

---

## 7. 二维/多维数组切片

### 7.1 核心语法

```python
data[行切片, 列切片]
```

**左闭右开**：`2:4` 取下标 2 和 3，不含 4。

### 7.2 一维回顾

```python
a[1:4]    # 下标 1,2,3
a[::2]    # 每隔 2 个取一个
a[-1]     # 最后一个
```

格式：`数组[起点 : 终点 : 步长]`

### 7.3 四个切片练习（基于 6×6 的 data）

```python
import numpy as np

data = np.arange(10, 46).reshape(6, 6)

# 任务 1：中间 2×2（第 2～3 行，第 2～3 列，索引从 0 开始）
center_zone = data[2:4, 2:4]
# [[24 25]
#  [30 31]]

# 任务 2：第一行前 4 个元素
first_row_part = data[0, :4]
# [10 11 12 13]

# 任务 3：最后一列
last_column = data[:, -1]
# [15 21 27 33 39 45]

# 任务 4：隔行隔列采样
downsampled = data[::2, ::2]
# [[10 12 14]
#  [22 24 26]
#  [34 36 38]]
```

### 7.4 更多写法速查

| 代码 | 取什么 | 结果形状 |
|------|--------|----------|
| `data[0, 0]` | 单个数 | 标量 |
| `data[0]` | 第 0 整行 | `(6,)` 一维 |
| `data[:, 0]` | 第 0 整列 | `(6,)` 一维 |
| `data[1, 1:3]` | 第 2 行，第 2～3 列 | `[17 18]` |
| `data[1, -3:-1]` | 第 2 行，倒数第 3～2 列 | 依 data 而定 |
| `data[::-1]` | 行颠倒（上下翻转） | `(6, 6)` |
| `data[:, ::-1]` | 列颠倒（左右翻转） | `(6, 6)` |

### 7.5 单个下标 vs 切片：形状区别

```python
data[0]       # 形状 (6,)   一维，维度被压掉
data[0:1]     # 形状 (1, 6) 仍是二维
```

### 7.6 三维及更高维

```python
cube = np.arange(24).reshape(2, 3, 4)  # 2层 × 3行 × 4列

cube[0, :, :]       # 第 0 层整块 → (3, 4)
cube[:, 1, :]       # 所有层第 1 行 → (2, 4)
cube[1, 2, 3]       # 一个数
cube[0:1, 1:3, ::2] # 各维独立切片
```

N 维数组有 N 个用逗号分隔的切片：`arr[维0, 维1, 维2, ...]`

### 7.7 切片是视图，不是复制

```python
part = data[2:4, 2:4]
part[0, 0] = 999  # data 里对应位置也会变！
```

要独立副本：`part = data[2:4, 2:4].copy()`

### 7.8 记忆口诀

1. **逗号分维度**：`行, 列`
2. **左闭右开**：`2:4` 只要 2 和 3
3. **冒号表全部**：`:` = 这一维全要
4. **负数从后数**：`-1` = 最后一个
5. **双冒号跳步**：`::2` = 每隔 2 个取 1 个

---

## 8. Jupyter 与运行环境

### 8.1 `# %%` 代码单元

`# %%` 是单元分隔符，可单独运行某一段代码：

| 操作 | 作用 |
|------|------|
| 点击 Run Cell | 只运行当前 `# %%` 到下一个 `# %%` 之间的代码 |
| Ctrl + Enter | 运行当前单元 |
| Shift + Enter | 运行当前单元并跳到下一单元 |

**注意：** 单独跑后面单元前，要先跑过 `import numpy as np`，否则会 `NameError: name 'np' is not defined`。

### 8.2 选择 Python 解释器

1. 点 Cursor **左下角** 的 `Python x.x.x`
2. 或 **Ctrl+Shift+P** → `Python: Select Interpreter`
3. 选装了 NumPy 的环境

验证：

```powershell
python -c "import numpy; print(numpy.__version__)"
```

### 8.3 交互窗口卡在 "Connecting..."

Jupyter 交互窗口需要 `ipykernel`：

```powershell
python -m pip install ipykernel
```

装完后 **Restart 内核** 或重启 Cursor，再 Run Cell。

### 8.4 赋值不显示结果

```python
first_row_part = data[1, 1:3]  # 不会显示，只是赋值
```

要看到结果：

```python
print(first_row_part)
# 或单元格最后一行写：
first_row_part
```

有 `print()` 才会在界面显示；绿勾 ✓ 表示已成功运行。

---

## 9. 代码片段汇总

### 9.1 导入与创建

```python
import numpy as np

canvas = np.random.randint(0, 256, (10, 10), dtype=np.uint8)
data = np.arange(10, 46).reshape(6, 6)

np.zeros((5, 5))
np.ones((5, 5))
np.eye(5)
np.full((5, 5), 10)
```

### 9.2 统计

```python
canvas.mean()
canvas.min()
canvas.max()
canvas.std()
np.median(canvas)
np.corrcoef(canvas)
np.cov(canvas)
```

### 9.3 切片

```python
data[2:4, 2:4]    # 子矩阵
data[0, :4]       # 一行的一部分
data[:, -1]       # 最后一列
data[::2, ::2]    # 隔行隔列
data[1, 1:3]      # 第 2 行，第 2～3 列
```

---

## 10. 易错点与问答

### Q1：为什么 `mean()` 用 `canvas.mean()`，而 `corrcoef` 用 `np.corrcoef()`？

**答：** `min/max/mean` 等是数组自带的常用方法；`corrcoef/cov/median/unique` 等只提供了模块函数 `np.xxx()`。是 API 设计不同，不是语法规定。

### Q2：`data[1, 1:3]` 有语法错误吗？

**答：** 没有。意思是第 2 行、列下标 1 和 2，结果 `[17 18]`。若 `data` 未定义会 `NameError`，但不是 SyntaxError。

### Q3：Jupyter 里赋值为什么不显示结果？

**答：** 赋值语句不产生输出。加 `print()` 或把变量名放在单元格最后一行。

### Q4：`reshape` 元素个数不对会怎样？

**答：** 报错 `ValueError: cannot reshape array of size X into shape (Y,Z)`。

### Q5：`np.empty` 是全 0 吗？

**答：** 不是。`empty` 不初始化，内容是内存里的随机值；要全 0 用 `np.zeros`。

### Q6：文件名 `numpy as np.py` 有什么问题？

**答：** 带空格，在 Windows 上可能造成路径/导入麻烦，建议改成 `numpy_demo.py`。

---

## 11. 待复习

- [ ] 相关系数公式手算一遍（x=[1,2,3], y=[2,4,6]）
- [ ] `corrcoef` 默认按行还是按列？`rowvar=False` 时呢？
- [ ] 切片 `2:4` 左闭右开再练 3 题
- [ ] `data[0]` 和 `data[0:1]` 形状区别
- [ ] 视图 vs 副本：改 `part[0,0]` 会不会影响原数组
- [ ] `np.empty` 和 `np.zeros` 的区别

---
## 12. 说明
以后有新对话内容，可以按文末 「附录：从对话整理笔记的步骤」 继续往这个文件里追加，或拆成多个 notes/ 子文件。若要我把某一块再展开或改成更短的速查版，可以说一下。

## 附录：从对话整理笔记的步骤

1. 复制 Agent 的 **文字讲解** → 贴进对应小节
2. 复制讲解里的 **代码** → 贴进配套代码块
3. 用 **自己的话** 写 1～3 句「核心结论」
4. 有疑问的 → 记到「易错点与问答」
5. 更新文首「最后更新」日期
