# OLMoE 多階段時間–VA 實驗

以 OLMoE-1B-7B-0924-Instruct Q4_K_M、llama.cpp CPU-only mmap、6 threads 執行一個連續工作階段。DAMON、IBS 和 idle page tracking 各自重播一次相同 workload，每次使用單一推論程序。兩張熱圖橫軸從 Load 開始，縱軸按虛擬位址排序、拿掉未畫出的位址間隙，區段高度按實際位元組數排列。虛線是七個主要階段的起點，點線是各互動從 prefill 轉入 decode 的時間。

| 主要階段 | Prefill tokens | Decode steps | KV cache 行為 |
|---|---:|---:|---|
| Load | — | — | 初始化模型、KV cache 與 compute buffers |
| QA 1、QA 2、QA 3 | 各 384 | 各 96 | 每輪清除前一輪的 KV 狀態 |
| Long Context | 2,816 | 160 | 新建長上下文 |
| Follow-up 1、Follow-up 2 | 各 192 | 各 96 | 延續 Long Context 與前一輪的 KV 狀態 |

使用固定的 greedy decode 步數和合成 prompt。Load 量到模型和推論 context 初始化完成，當時 OS page cache 維持原狀。DAMON 在 Load 使用動態行程 VA 監控，之後切換到已確認的元件範圍。DAMON 圖裁掉 Load 結束至 QA 1 開始前的 0.984 秒監控切換空檔。後續圖上時間往前移 0.984 秒，原始 CSV 保留實測時間。

## 時間–VA 熱圖

![DAMON 完整工作階段](damon_session_time_va.png)

![IBS 完整工作階段](ibs_session_time_va.png)

DAMON 設為 5 ms／100 ms，顏色表示每個區域的抽樣命中百分比。IBS 使用 period 262144，顏色表示 100 ms × 至多 16 MiB VA bin 內的每秒資料位址樣本數。兩張圖各使用該次行程的真實 VA，ASLR 會使位址不同。

兩種方法都看到 Long Context prefill 期間，權重區反覆出現向較高位址移動的活動帶。KV cache 在 Long Context prefill 出現斜向活動帶，在隨後的 decode 和兩輪 Follow-up decode 出現較持續的存取。權重區另有一條在多個 decode 階段持續出現的熱帶。

### Prefill 與 decode 起訖時間

單位為秒，各列以該次收集的 Load 起點為 0。圖上方兩條色帶標出相同區間，藍色為 prefill，綠色為 decode。DAMON 欄為裁掉切換空檔後的圖上時間，IBS 欄為該次實測時間。

| 階段 | DAMON Prefill | DAMON Decode | IBS Prefill | IBS Decode |
|---|---:|---:|---:|---:|
| QA 1 | 0.400–1.321 | 1.321–2.851 | 0.411–1.280 | 1.281–2.835 |
| QA 2 | 2.851–3.743 | 3.744–5.290 | 2.835–3.717 | 3.717–5.251 |
| QA 3 | 5.290–6.137 | 6.137–7.645 | 5.251–6.114 | 6.114–7.669 |
| Long Context | 7.649–15.035 | 15.035–18.948 | 7.674–15.735 | 15.736–20.061 |
| Follow-up 1 | 18.948–19.535 | 19.535–21.985 | 20.061–20.767 | 20.767–23.245 |
| Follow-up 2 | 21.986–22.578 | 22.578–25.088 | 23.245–23.851 | 23.852–26.456 |

## 輸入 token 怎麼組

每輪用 OLMoE 的 tokenizer 分別編碼三段，再串接 token IDs。第一段是角色標記，第二段是內文，第三段固定保留完整問題與 assistant 角色標記。

```text
"<|user|>\n" + 內文 token IDs + "\nQuestion: {問題}\n<|assistant|>\n"
```

符號表示 token 序列的串接。Follow-up 的 user 標記前會再加換行，直接接在現有序列後。短內文以**循環重複內文 token**補足指定長度，長內文超出預算時取前段，問題和角色標記仍完整保留。角色標記和問題都算在 prefill token 數內。

| 階段 | 內文與問題 | 精確的 token 工作量 |
|---|---|---|
| QA 1 | 內文解釋 minor 和 major page fault，要求舉例比較兩者 | 384 個新輸入，96 個生成 |
| QA 2 | 內文描述河川測站及氣象紀錄，詢問如何對齊日誌與驗證缺漏 | 384 個新輸入，96 個生成 |
| QA 3 | 內文比較 moving average 和 prefix sum，要求比較做法並給虛擬碼 | 384 個新輸入，96 個生成 |
| Long Context | 合成 100 筆實驗紀錄，主題輪替包含 page cache、NUMA、working set、routing、writeback 和 TLB。取能放進預算的前段，最後要求摘要設計並找出兩項混雜因素 | 2,816 個新輸入，160 個生成 |
| Follow-up 1 | 引用前面的實驗紀錄與回答，詢問如何區分分頁與 CPU cache 的影響 | 在既有 2,976 個 token 後加入 192 個新輸入，生成 96 個 |
| Follow-up 2 | 延續前面的討論，要求挑兩個報告指標並解釋分母 | 在既有 3,264 個 token 後加入 192 個新輸入，生成 96 個 |

前三輪 QA 與 Long Context 各自清空 KV 的序列狀態。Long Context 的 prefill 分成 5 批 512 加 1 批 256 個 token。Decode 每一步取目前 logits 的 greedy token 再餵回模型，並抑制終止 token 以固定量測步數。兩輪 Follow-up 均在原序列追加 token，最後序列長度為 3,552，低於 4,096 的 context 上限。[Workload 原始碼](../../../exp7_moe_access/session_workload.cpp)

## 元件範圍

下列是 DAMON 行程的 VA。GGUF 權重範圍取自該 PID 的映射，三個 backend buffer 由 ggml 配置 hook 取得指標及長度，收集器核對它們落在行程映射內且在實驗中維持原位。

| 元件 | 起始 VA | 結束 VA（不含） | 大小 |
|---|---|---|---:|
| Model weights（CPU_Mapped） | 0x7f5fca5b3000 | 0x7f60c5652000 | 3.92 GiB |
| KV cache（CPU） | 0x7f5faa5b2040 | 0x7f5fca5b2040 | 512 MiB |
| Compute buffer（CPU） | 0x7f5fa4a7e040 | 0x7f5fa87a0840 | 61.13 MiB |
| Logits buffer（CPU） | 0x555cf52a9840 | 0x555cf52daa40 | 0.19 MiB |

Idle page tracking 逐一量測 12 個 prefill/decode 子階段的 GGUF 常駐頁覆蓋，分母只含可追蹤且維持相同 PFN 的頁面。此測法需要在子階段邊界暫停以標記和讀回 bitmap，結果在獨立的 CSV。Load 前模型映射尚未建立，故這次 idle 量測從 QA 1 開始。

[各收集器的元件 VA CSV](component_va.csv) · [階段時間與 token 數](phase_timing.csv) · [Idle 各子階段覆蓋](idle_phase_coverage.csv) · [重跑命令](../../../exp7_moe_access/README.md)
