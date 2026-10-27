# 本轮实际操作偏差

本job开始于2026-10-13 17:07（Asia/Shanghai）。早段Python导入未禁用字节码写入，在当前job之外的C归档目录生成了两个缓存文件，创建及最后写入时间均为17:09:24：

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013-counter/__pycache__/review_tools.cpython-313.pyc`
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013-counter/__pycache__/show_items.cpython-313.pyc`

这是对“只写自身job”的实际偏离，不能以缓存自动产生为由称完全没有job外写入。发现后读取均使用 `python -B`，本job读取器也设置 `sys.dont_write_bytecode=True`；未继续写入这些缓存。本轮不擅自删除或改写输入目录。

两文件不属于C锁定的20个输出。最后适用QA重新验证了C的20输出、57输入以及本A全部80输入锁，字节一致；准确P/C及其历史文学稿未被这些缓存改写。本说明仅记录副作用及边界，不改变本A的文学处分或冒称整包接受。
