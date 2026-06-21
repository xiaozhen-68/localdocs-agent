# Python 学习笔记

## 目录
1. [环境配置](#环境配置)
2. [基础语法](#基础语法)
3. [数据结构](#数据结构)
4. [函数与装饰器](#函数与装饰器)
5. [面向对象](#面向对象)
6. [常用模块](#常用模块)
7. [异步编程](#异步编程)

## 环境配置

### 虚拟环境
```bash
# 创建虚拟环境
python -m venv myenv

# 激活
# Windows
myenv\Scripts\activate
# Linux/Mac
source myenv/bin/activate

# 退出
deactivate
```

### 包管理
```bash
pip install package_name
pip install -r requirements.txt
pip freeze > requirements.txt
```

## 基础语法

### 变量与类型
```python
# 基本类型
name = "张三"           # str
age = 25                # int
height = 1.75           # float
is_student = True       # bool

# 类型转换
str(123)
int("456")
float("3.14")
```

### 控制流
```python
# if-elif-else
if age >= 18:
    print("成年人")
elif age >= 12:
    print("青少年")
else:
    print("儿童")

# for 循环
for i in range(5):
    print(i)

# while 循环
count = 0
while count < 5:
    print(count)
    count += 1
```

## 数据结构

### 列表 (List)
```python
fruits = ["apple", "banana", "orange"]
fruits.append("grape")
fruits.remove("banana")
fruits[0]  # 索引访问
fruits[-1]  # 负索引
fruits[1:3]  # 切片

# 列表推导式
squares = [x**2 for x in range(10)]
evens = [x for x in range(10) if x % 2 == 0]
```

### 字典 (Dictionary)
```python
person = {
    "name": "张三",
    "age": 25,
    "city": "北京"
}
person["email"] = "zhangsan@example.com"
person.get("name", "默认值")

# 字典遍历
for key, value in person.items():
    print(f"{key}: {value}")
```

### 集合 (Set)
```python
numbers = {1, 2, 3, 4, 5}
numbers.add(6)
numbers.remove(3)
set1 & set2  # 交集
set1 | set2  # 并集
```

## 函数与装饰器

### 函数定义
```python
def greet(name: str, greeting: str = "你好") -> str:
    """打招呼函数"""
    return f"{greeting}, {name}!"

# 调用
message = greet("张三")
print(message)  # 输出: 你好, 张三!
```

### *args 和 **kwargs
```python
def flexible(*args, **kwargs):
    print(args)    # 位置参数元组
    print(kwargs)  # 关键字参数字典

flexible(1, 2, 3, name="张三", age=25)
```

### 装饰器
```python
import functools
import time

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} 耗时: {end - start:.2f}秒")
        return result
    return wrapper

@timer
def slow_function():
    time.sleep(1)
    return "完成"
```

## 面向对象

### 类定义
```python
class Person:
    # 类属性
    species = "Homo sapiens"

    # 构造函数
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age

    # 实例方法
    def introduce(self) -> str:
        return f"我是{self.name}，今年{self.age}岁"

    # 类方法
    @classmethod
    def from_birth_year(cls, name: str, birth_year: int):
        age = 2024 - birth_year
        return cls(name, age)

    # 静态方法
    @staticmethod
    def is_adult(age: int) -> bool:
        return age >= 18

# 使用
person = Person("张三", 25)
print(person.introduce())
```

### 继承
```python
class Student(Person):
    def __init__(self, name: str, age: int, student_id: str):
        super().__init__(name, age)
        self.student_id = student_id

    def introduce(self) -> str:
        base = super().introduce()
        return f"{base}，学号: {self.student_id}"
```

## 常用模块

### os 模块
```python
import os

os.getcwd()           # 获取当前目录
os.listdir('.')       # 列出文件
os.path.exists('file')  # 检查文件存在
os.makedirs('dir', exist_ok=True)  # 创建目录
```

### json 模块
```python
import json

# 序列化
data = {"name": "张三", "age": 25}
json_str = json.dumps(data, ensure_ascii=False)

# 反序列化
parsed = json.loads(json_str)

# 文件操作
with open('data.json', 'w') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

### datetime 模块
```python
from datetime import datetime, timedelta

now = datetime.now()
formatted = now.strftime("%Y-%m-%d %H:%M:%S")
future = now + timedelta(days=7)
```

## 异步编程

### asyncio 基础
```python
import asyncio

async def fetch_data(url: str) -> dict:
    print(f"正在获取: {url}")
    await asyncio.sleep(1)  # 模拟网络延迟
    return {"url": url, "status": 200}

async def main():
    # 并发执行
    tasks = [
        fetch_data("http://api.example.com/users"),
        fetch_data("http://api.example.com/posts"),
    ]
    results = await asyncio.gather(*tasks)
    print(results)

# 运行
asyncio.run(main())
```

### aiohttp (异步 HTTP)
```python
import aiohttp
import asyncio

async def fetch(session, url):
    async with session.get(url) as response:
        return await response.text()

async def main():
    async with aiohttp.ClientSession() as session:
        html = await fetch(session, 'http://example.com')
        print(html[:100])

asyncio.run(main())
```
