# Python 基础知识

## 数据类型

Python 有多种内置数据类型，包括：

### 数值类型
- **整数 (int)**: 例如 1, 2, 100, -5
- **浮点数 (float)**: 例如 3.14, 2.0, -0.5
- **复数 (complex)**: 例如 3+4j

### 序列类型
- **字符串 (str)**: 文本数据，例如 "hello", 'world'
- **列表 (list)**: 可变序列，例如 [1, 2, 3]
- **元组 (tuple)**: 不可变序列，例如 (1, 2, 3)

### 映射类型
- **字典 (dict)**: 键值对集合，例如 {"name": "Alice", "age": 30}

### 集合类型
- **集合 (set)**: 无序不重复元素集，例如 {1, 2, 3}

### 布尔类型
- **布尔值 (bool)**: True 或 False

## 列表推导式

列表推导式是 Python 中一种简洁的创建列表的方法。

### 基本语法

```python
[expression for item in iterable if condition]
```

### 示例

创建一个包含 1 到 10 的平方数的列表：

```python
squares = [x**2 for x in range(1, 11)]
# 结果: [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
```

过滤偶数：

```python
evens = [x for x in range(20) if x % 2 == 0]
# 结果: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18]
```

## 文件操作

Python 提供了多种方式来读写文件。

### 读取文件

#### 方法 1: 使用 open() 和 read()

```python
# 读取整个文件
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()
    print(content)
```

#### 方法 2: 逐行读取

```python
# 逐行读取
with open('file.txt', 'r', encoding='utf-8') as f:
    for line in f:
        print(line.strip())
```

#### 方法 3: 读取所有行到列表

```python
# 读取所有行
with open('file.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()
```

### 写入文件

```python
# 写入文件（覆盖）
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write('Hello, World!\n')
    f.write('This is a new line.')

# 追加到文件
with open('output.txt', 'a', encoding='utf-8') as f:
    f.write('\nAppended line.')
```

### 文件模式

- `'r'`: 只读模式（默认）
- `'w'`: 写入模式（覆盖）
- `'a'`: 追加模式
- `'r+'`: 读写模式
- `'b'`: 二进制模式，例如 `'rb'`, `'wb'`

## 函数定义

### 基本函数

```python
def greet(name):
    """向某人问候"""
    return f"Hello, {name}!"

# 调用函数
message = greet("Alice")
print(message)  # 输出: Hello, Alice!
```

### 带默认参数的函数

```python
def power(base, exponent=2):
    """计算幂"""
    return base ** exponent

print(power(3))      # 输出: 9 (3^2)
print(power(3, 3))   # 输出: 27 (3^3)
```

### 可变参数

```python
def sum_all(*args):
    """求和所有参数"""
    return sum(args)

print(sum_all(1, 2, 3))        # 输出: 6
print(sum_all(1, 2, 3, 4, 5))  # 输出: 15
```

### 关键字参数

```python
def create_profile(**kwargs):
    """创建用户资料"""
    return kwargs

profile = create_profile(name="Bob", age=25, city="Beijing")
print(profile)  # 输出: {'name': 'Bob', 'age': 25, 'city': 'Beijing'}
```

## 异常处理

Python 使用 try-except 块来处理异常。

### 基本语法

```python
try:
    # 可能引发异常的代码
    result = 10 / 0
except ZeroDivisionError:
    # 处理特定异常
    print("不能除以零！")
```

### 捕获多个异常

```python
try:
    value = int("abc")
except (ValueError, TypeError) as e:
    print(f"转换错误: {e}")
```

### finally 子句

```python
try:
    f = open('file.txt', 'r')
    content = f.read()
except FileNotFoundError:
    print("文件不存在")
finally:
    # 无论是否发生异常都会执行
    if 'f' in locals():
        f.close()
```

## 类和对象

Python 是面向对象的编程语言。

### 定义类

```python
class Dog:
    """狗类"""

    def __init__(self, name, age):
        """初始化方法"""
        self.name = name
        self.age = age

    def bark(self):
        """狗叫方法"""
        return f"{self.name} says: Woof!"

    def get_age(self):
        """获取年龄"""
        return f"{self.name} is {self.age} years old."
```

### 创建对象

```python
# 创建实例
my_dog = Dog("Buddy", 3)

# 调用方法
print(my_dog.bark())       # 输出: Buddy says: Woof!
print(my_dog.get_age())    # 输出: Buddy is 3 years old.
```

### 继承

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        pass

class Cat(Animal):
    def speak(self):
        return f"{self.name} says: Meow!"

my_cat = Cat("Whiskers")
print(my_cat.speak())  # 输出: Whiskers says: Meow!
```
