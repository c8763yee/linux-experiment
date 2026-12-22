# MoE LLM 的 CPU 記憶體存取實驗

| 結果 | 報告 |
|---|---|
| OLMoE prefill／decode，四種量測設定共 24 次 | [初次矩陣](../results/exp7_moe_access/REPORT.md) |
| Load、QA、Long Context 與 Follow-up 的位址與配置 | [多階段工作階段](../results/exp7_moe_access/session/REPORT.md) |
| Linux v6.17 `vmscan.c` 長上下文、選路與 IBS 歸因 | [首輪](../results/exp7_moe_access/vmscan/REPORT.md) · [完整重跑](../results/exp7_moe_access/vmscan_rerun/REPORT.md) |
| BioMistral-7B／OLMoE-1B-7B RSS 與各元件駐留量 | [Dense／MoE 比較](../results/exp7_moe_access/dense_vs_moe_memory/REPORT.md) |
| Linux v6.17 defconfig 編譯的存取型態與頁面熱度 | [Kernel 編譯](../results/exp7_moe_access/kbuild/REPORT.md) |

自回歸 MoE LLM 也有 prefill 與 decode。Prefill 批次處理輸入 token，建立 KV cache 並產生下一個 token 的 logits。Decode 重用 KV cache，逐步取樣並把生成 token 送回模型。OLMoE 的 16 層各有 64 個 experts，每個 token 在各層選 8 個。兩個階段都會做 routing。整段期間的頁面覆蓋率、位址樣本集中程度，以及 100 ms 級的區域活動是不同的觀測量。[OLMoE 設定](https://huggingface.co/allenai/OLMoE-1B-7B-0924/raw/main/config.json)

## 模型

| 用途 | 模型 | 選擇依據 |
|---|---|---|
| 本次實測 | Ai2 OLMoE-1B-7B-0924-Instruct Q4_K_M | 7B 總參數、約 1B 每 token 啟用，官方 GGUF 4,213,512,672 bytes。量化權重可由本機 CPU 以 mmap 推論。[官方 GGUF](https://huggingface.co/allenai/OLMoE-1B-7B-0924-Instruct-GGUF/blob/main/olmoe-1b-7b-0924-instruct-q4_k_m.gguf) · [論文](https://proceedings.iclr.cc/paper_files/paper/2025/file/9b224ace8963c9385ad5e2b5c9039b97-Paper-Conference.pdf) |
| Dense／MoE RSS 實測 | BioMistral-7B Q4_K_M | 相同工作負載與 token 預算下的兩模型個案比較。 [實測](../results/exp7_moe_access/dense_vs_moe_memory/REPORT.md) |
| 跨架構候選 | Qwen1.5-MoE-A2.7B | 14.3B 總參數、2.7B 啟用，適合在足夠的 RAM 下用同一套方法檢查結論能否外推。[模型卡](https://huggingface.co/Qwen/Qwen1.5-MoE-A2.7B) · [GGUF](https://huggingface.co/tensorblock/Qwen1.5-MoE-A2.7B-GGUF) |
| Exp 5 的 dense 模型 | Qwen3-8B Q8_0 | 用於 CPU mmap 的回收策略比較，工作負載與 Exp 7 不同。[Exp 5](../analysis/CHECKPOINT4_EXP5.md) |

## 實驗設計

- AMD Ryzen 7 7800X3D、Linux 7.3.7-arch1-1、perf 7.3.8。llama.cpp commit `97069ff6c4a307cdcb02bd8952a8b5808d405bdb`。CPU-only，關閉權重 repack，使用 GGUF mmap。推論 6 threads 綁到實體核心 0–5；收集器程序綁 CPU 6。以一個序列、4096 context、512 batch、256 microbatch 執行。
- 每次使用固定 512-token 輸入並先完成一次暖機 prefill。量測 prefill 時重置 KV 狀態，將同一 512-token prompt 跑四次，共 2048 tokens。量測 decode 前先執行 32 步暖機 decode，再固定量 192 步 greedy decode，以便重播同一批 token 工作。
- 每個 phase 採無監控 baseline、idle page tracking、IBS、DAMON 四組，共 8 種設定，各 3 次，合計 24 次。每輪按固定亂數種子打散順序，每次啟動新推論程序。把權重位址轉成 GGUF 檔案 offset，每 64 MiB 彙總。
- Idle page tracking 以同一 PID 的 `pagemap` 找 GGUF 常駐頁，標記前用 `kpageflags` 篩選 LRU folio，對 compound folio 只標記 head PFN。視窗後比對 PFN，剔除不常駐、失去資格或 PFN 改變的頁面。以仍可追蹤的映射頁數為分母，大型 folio 內的頁共用狀態。核心 bitmap 會看到共用該 folio 的其他程序的存取。[Kernel idle page tracking](https://docs.kernel.org/admin-guide/mm/idle_page_tracking.html)
- IBS 採 `perf record -e ibs_op// -c 262144 -d --raw-samples -p PID`。`ibs_op//` 使用 cycles 作為取樣觸發。依推論程序的可執行映射確認 sampled IP，依有效的 `addr` 欄位區分 GGUF、匿名與其他資料位址。GGUF samples 依實際 tensor offset 分到各層的 expert slices。這些是取樣事件，可能來自各級 cache；匿名映射包含 KV cache、暫存及其他配置。[perf-amd-ibs](https://man7.org/linux/man-pages/man1/perf-amd-ibs.1.html)
- DAMON 使用 `fvaddr` 對該 PID 的 GGUF 權重 VA 範圍設定 `sample_us=5000`、`aggr_us=100000`、`update_us=1000000`、256–1024 regions。以 `damon:damon_aggregated` 收集，依單調時鐘留下前後聚合邊界都在工作區間的視窗。命中率以區域與 bin 的重疊位元組加權，除以標稱 20 次取樣。區域大小會自動調整，單一取樣點代表整區，因此較窄的熱點可能被平滑。[DAMON 操作介面](https://docs.kernel.org/admin-guide/mm/damon/usage.html) · [DAMON 設計](https://docs.kernel.org/mm/damon/design.html)

## 重跑

需要 CPU 版 llama.cpp 的 headers 與已建好的函式庫、Python 3、perf、AMD IBS PMU、Linux 的 idle bitmap 與 DAMON sysfs/tracepoint。下列命令在 repo 根目錄執行，將 `llama` 換成實際 llama.cpp 來源路徑，將 `bins` 換成該版本的函式庫目錄。監控組用 root 取得介面權限，推論子程序以 sudo 之前的使用者執行。DAMON 收集結束後會清除它建立的 kdamond 設定。

```bash
llama=/var/tmp/mglru-loop/llama.cpp
bins="$llama/build/bin"
out=results/exp7_moe_access_rerun
work=.tmp/moe
model="$work/olmoe-1b-7b-0924-instruct-q4_k_m.gguf"
mkdir -p "$work" "$out/raw"

curl -fL -o "$model" \
  https://huggingface.co/allenai/OLMoE-1B-7B-0924-Instruct-GGUF/resolve/d7c44e1/olmoe-1b-7b-0924-instruct-q4_k_m.gguf
printf '%s  %s\n' '8c310f1435a1222338fd2d3d974975be9cd908180b644bab0c2a94da1ac32f3f' "$model" | sha256sum -c

c++ -O2 -std=c++17 -I "$llama/include" -I "$llama/ggml/include" \
  exp7_moe_access/workload.cpp -L "$bins" -Wl,-rpath,"$bins" -lllama -o "$work/workload"
c++ -O2 -std=c++17 -I "$llama/ggml/include" exp7_moe_access/tensors.cpp \
  -L "$bins" -Wl,-rpath,"$bins" -lggml-base -o "$work/tensors"
"$work/tensors" "$model" > "$out/tensors.csv"

sudo taskset -c 6 python3 exp7_moe_access/run_matrix.py "$out/raw" "$model" "$work/workload"
python3 -m venv "$work/plot-env"
"$work/plot-env/bin/python" -m pip install matplotlib
"$work/plot-env/bin/python" exp7_moe_access/analyze.py "$out"
"$work/plot-env/bin/python" exp7_moe_access/plot_time_va.py "$out"
```

實測表與圖位於 [results/exp7_moe_access](../results/exp7_moe_access/)。原始資料位於該目錄的 `raw/`，依 repo 既有規則由 Git 忽略。

## 多階段工作階段

[已完成的時間–VA 圖與原始結果](../results/exp7_moe_access/session/REPORT.md)使用 Load、三輪獨立 QA、一輪 Long Context、兩輪延續長上下文的 Follow-up。在每個收集器的同一推論程序內完成全部階段。模型權重 VA 取自行程 GGUF mmap，KV cache、compute 與 logits buffer 的精確 VA 由 ggml 配置 hook 記錄。

沿用前述 llama.cpp 路徑、模型和 Python 環境，在 repo 根目錄執行。

```bash
c++ -O2 -std=c++17 -rdynamic -I "$llama/include" -I "$llama/ggml/include" \
  exp7_moe_access/session_workload.cpp -L "$bins" -Wl,-rpath,"$bins" \
  -lllama -lggml-base -o "$work/session_workload"
session=results/exp7_moe_access_rerun/session
mkdir -p "$session/raw"
for method in damon ibs idle; do
  sudo taskset -c 6 python3 exp7_moe_access/session_collect.py \
    "$method" "$session/raw/$method" "$model" "$work/session_workload"
done
"$work/plot-env/bin/python" exp7_moe_access/session_plot.py "$session"
```

## vmscan.c 工作負載與 MoE 歸因

[vmscan.c 實測報告](../results/exp7_moe_access/vmscan/REPORT.md)包含首輪時間–VA 熱圖、每個 expert 的選路與 IBS 歸因，以及 mmap、backend buffer 配置和缺頁紀錄。以 Linux Git checkout 的 v6.17 tag 取得原始碼，保留實驗報告列出的固定 token 預算。這段使用上一節建好的 session_workload，並沿用初次實驗的 GGUF tensor 索引 CSV。

```bash
linux_repo=/mnt/shared/linux-kernel/linux-git
session=results/exp7_moe_access_rerun/vmscan
mkdir -p "$session/raw"
git -C "$linux_repo" show v6.17:mm/vmscan.c > "$work/vmscan-6.17.c"
python3 exp7_moe_access/prepare_vmscan.py "$work/vmscan-6.17.c" \
  "$work/vmscan-passage.txt" "$session/vmscan_source.json"

for method in damon ibs idle; do
  sudo taskset -c 6 python3 exp7_moe_access/session_collect.py \
    "$method" "$session/raw/$method" "$model" "$work/session_workload" \
    --long-context-source "$work/vmscan-passage.txt"
done
taskset -c 6 python3 exp7_moe_access/session_collect.py \
  router "$session/raw/router" "$model" "$work/session_workload" \
  --long-context-source "$work/vmscan-passage.txt"

"$work/plot-env/bin/python" exp7_moe_access/session_plot.py "$session"
"$work/plot-env/bin/python" exp7_moe_access/vmscan_diagnostics.py \
  "$session" "$out/tensors.csv"
```

完整重跑沿用本節方法。路由、IBS、DAMON 與 idle 覆蓋率各以自己的樣本或頁面集合為分母。 [完整重跑報告](../results/exp7_moe_access/vmscan_rerun/REPORT.md)

## Dense 與 MoE 的程序 RSS

[BioMistral-7B 與 OLMoE-1B-7B 的實測報告](../results/exp7_moe_access/dense_vs_moe_memory/REPORT.md)沿用 vmscan.c 工作負載，對照 llama.cpp 程序 RSS、各元件的駐留頁面和配置容量。兩個模型各跑一次預熱檔案快取的會話。此結果描述指定配置的駐留量，受記憶體壓力時的 RSS 與重複會話變異仍待量測。報告包含各模型的 IBS、DAMON 時間–VA 熱圖，idle page tracking 長條圖，以及 RSS 時間序列。

## Kernel 編譯的記憶體存取

[Kernel 編譯實測報告](../results/exp7_moe_access/kbuild/REPORT.md)沿用 IBS 方法，觀察 Linux v6.17 defconfig 編譯的記憶體存取。編譯放在獨立 cgroup v2，`perf record -a -G` 只取樣該 cgroup 的任務，並加錄實體位址、資料 mmap 事件與資料來源。分析程式依 mmap、fork、exec 事件重建每個程序的 VMA，把樣本分成 stack、anon、檔案映射與核心存取三類，並以 4 KiB 頁統計熱度。

沿用前述 `linux_repo` 與 Python 環境，在 repo 根目錄執行。收集器會建立並在結束時移除 cgroup `exp7_kbuild`，O= 目錄必須尚未存在。

```bash
kbuild=.tmp/kbuild
out=results/exp7_moe_access_rerun/kbuild
mkdir -p "$kbuild/linux-6.17" "$out/raw"
git -C "$linux_repo" archive v6.17 | tar -x -C "$kbuild/linux-6.17"
# 不量測的暖機編譯：確認工具鏈並預熱檔案快取
make -C "$kbuild/linux-6.17" O="$PWD/$kbuild/warm" defconfig
taskset -c 0-5 make -C "$kbuild/linux-6.17" O="$PWD/$kbuild/warm" -j6

sudo taskset -c 6 python3 exp7_moe_access/kbuild_collect.py \
  "$out/raw/run1" "$kbuild/linux-6.17" "$kbuild/out-run1"
"$work/plot-env/bin/python" exp7_moe_access/kbuild_analyze.py "$out/raw/run1" "$out"
```
