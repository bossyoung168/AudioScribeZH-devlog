# 逐字稿比對工具

比對兩份 UTF-8 純文字，可用在初稿和校對稿的品質檢查。只需 Python 3.9 以上，不安裝套件、不上網、不修改輸入檔案。

## 執行

在本專案資料夾開啟終端機。Windows 有 Python Launcher 時，可把下列的 `python` 改成 `py`。

```sh
python transcript_diff.py example-reference.txt example-revision.txt
python -m unittest -v
```

換成自己的兩份文字檔即可。每行放一句或一段，兩份檔案盡量沿用同樣斷行。預設 JSON 只列行號、行數和提醒，不帶逐字稿；確定報告只在本機使用時，可加上 `--show-text` 顯示原句。不要把含原句的輸出貼到公開 Issue。

- `delete`：原稿有一段文字在校對稿中找不到對應行。
- `insert`：校對稿多出文字。
- `replace`：一段文字不同，可能包含旁邊的刪減或重新斷行。
- `negation_review`、`number_review`、`repeat_count_review`：優先核對否定詞、數字、重複次數。

這是按文字行做比對的小工具。相鄰改動可能合併在一個區塊；碰到改斷行、語序、同義轉寫、同音誤字或講者重疊，仍需人看上下文、聽原音。本工具不辨識語音、不替換原文，也不判定語意或模型準確率。提醒是詞形比對，不等於找出所有變義。

`example-*.txt` 都是自造句子。此公開工具以 MIT 授權發布；沒有公開既有錄音軟體或資料。
