# 初跑夹具修正

首轮6个方法运行，46个已记录子例，0 failure、1 error；报错仅为 `test_existing_patch_engine` 把带CRLF的字符串传给要求已拆行内容的既有 `apply_patches` 接口，276行 exact anchor 因夹具多出的行尾不等。

移除夹具行尾后重跑，正式引擎、候选四条 expected/replacement 均未为此改变。最终结果另见 `test-results.json`；本注保留初跑事实，不把夹具失败冒作真实安装失败或隐去。
