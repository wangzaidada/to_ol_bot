"""
Markdown支持测试脚本
"""

from utils import markdown_to_html

# 测试Markdown内容
test_md = """# 测试标题

## 二级标题

这是一个**粗体**文本，还有*斜体*文本。

### 列表测试
- 列表项1
- 列表项2
- 列表项3

### 链接测试
[访问百度](https://www.baidu.com)

### 代码块
```python
def hello():
    print("Hello World!")
```

### 行内代码
使用 `print()` 函数输出内容。

## 表格测试

| 列1 | 列2 | 列3 |
| --- | --- | --- |
| 数据1 | 数据2 | 数据3 |
| 数据4 | 数据5 | 数据6 |

"""

print("=" * 60)
print("📝 Markdown转HTML测试")
print("=" * 60)

print("\n🔄 转换中...")
html = markdown_to_html(test_md)

print("\n✅ 转换完成！HTML结果：")
print("-" * 60)
print(html)
print("-" * 60)

print("\n💡 支持的Markdown语法：")
print("  • # 标题1, ## 标题2, ### 标题3")
print("  • **粗体文本**")
print("  • *斜体文本*")
print("  • - 列表项 或 * 列表项")
print("  • [链接文本](URL)")
print("  • ```代码块```")
print("  • `行内代码`")

print("\n✨ 现在邮件中的AI分析可以使用Markdown语法了！")
print("=" * 60)