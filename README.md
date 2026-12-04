# Lab 20 — Replicate Benchmark Slice & Đóng băng Baseline (C-M1)

> **Hình thức: bài cá nhân dành cho lớp L3A và L3B.** Mỗi học viên tự hoàn thành và tự nộp một repo. Các từ “nhóm”, “team” và tham số `--team` bên dưới là tên gốc của bài và chương trình; trong bài cá nhân, dùng họ tên không dấu hoặc mã học viên cho `--team`. Dữ liệu peer audit đã được cung cấp sẵn, không yêu cầu lập nhóm.
>
> **Tên bài:** Advanced Agent Evaluation & Benchmarking. **Hạn nộp:** 23:59 cùng ngày làm lab (giờ Việt Nam). Đọc [SUBMISSION.md](SUBMISSION.md), [RUBRIC.md](RUBRIC.md), [CHECKPOINTS.md](CHECKPOINTS.md) và [RULES.md](RULES.md) trước khi làm.

**Mục tiêu:** kiểm tra độ tin cậy của benchmark, phân tích khoảng cách giữa các cấu hình agent, tính baseline và đóng băng cấu hình để tái lập. Chuẩn bị Python, môi trường ảo và các thư viện trong `requirements.lock`; bài chạy offline. Thời lượng làm bài chưa được đề gốc xác định, theo thông báo của lớp.

Tài liệu tham chiếu: *Phase 2 Day 5 Advanced Agent Evaluation & Benchmarking Lab*.

## Cài đặt

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.lock
cp .env.example .env
```

## Cấu trúc

```
benchmarks/tau2_bench_lite/   Benchmark retail đã pin (PIN.json) — không chỉnh sửa
agent_harness/                Harness của nhóm (PIN.json) — không chỉnh sửa trước khi đóng băng C-M1
eval_runner/                  Runner đánh giá
lab20/                        Mã nguồn của nhóm
config/                       Guardrails, model registry, pricing, audit rules, fix leverage, sprint plan
slices/                       Task IDs, reference score, SHA256SUMS
calibration/                  60 trajectories, peer audit, simulator health log
reports/, runs/               Đầu ra
```

## Nhiệm vụ

Hoàn thành các khối `TODO` theo đặc tả trong docstring của từng hàm. Tìm trong code bằng tên TODO, ví dụ
`grep -rn "TODO(Block 1.4" lab20`.

**Pre-flight**

| TODO | File | Nội dung |
|---|---|---|
| Pre-flight 1 – budget cap | `eval_runner/runner.py` | hard cap: stop before an attempt if spent >= max_budget_usd or spent + max_attempt_usd > max_budget_usd |
| Pre-flight 2 – reset database | `eval_runner/runner.py` | every attempt (retries included) starts from a fresh DB with its own clock |
| Pre-flight 3 – pilot check | `lab20/preflight.py` | implement the pilot checks listed in the docstring |
| Pre-flight 4 – fallback rule | `lab20/preflight.py` | decide whether to switch to BFCL multi-turn |

**Block 1 — Audit**

| TODO | File | Nội dung |
|---|---|---|
| Block 1.1 – policy rules | `lab20/policy_rules.py` | encode rules R0-R4 of policy.md |
| Block 1.2 – successful write calls | `lab20/audit.py` | keep write calls whose logged result is not an error |
| Block 1.3 – replay end state | `lab20/audit.py` | replay the successful writes on a fresh env and hash the DB |
| Block 1.4 – golden answer check | `lab20/audit.py` | validate the golden answer against the policy and the task intents |
| Block 1.5 – Env-Flake detector | `lab20/audit.py` | dirty initial DB, or infra error that caused a failure |
| Block 1.6 – Simulator-Drift detector | `lab20/audit.py` | unknown order id / persona break / premature stop |
| Block 1.7 – robust z-score | `lab20/audit.py` | modified z-score as defined in the docstring |
| Block 1.8 – triage | `lab20/audit.py` | assign priority 1-4 to every trajectory |
| Block 1.9 – strict re-check | `lab20/audit.py` | per-trajectory replay + Env-Flake + Simulator-Drift |
| Block 1.10 – ambiguity rule | `lab20/audit.py` | task-level Ambiguous-Instruction (rule 3) |
| Block 1.11 – final label | `lab20/audit.py` | apply the precedence, choose the action, write the evidence |
| Block 1.12 – Cohen's kappa | `lab20/audit.py` | agreement between the two auditors |
| Block 1.13 – adjudication | `lab20/audit.py` | merge the teammate's labels with the adjudication rule |
| Block 1.14 – exclusion log | `lab20/audit.py` | one entry per excluded task |

**Block 2 — OFAT**

| TODO | File | Nội dung |
|---|---|---|
| Block 2.1 – OFAT plan | `lab20/ofat.py` | switch one factor at a time, in FACTORS order |
| Block 2.2 – validate plan | `lab20/ofat.py` | detect confounded or incomplete plans |
| Block 2.3 – final attempts | `lab20/ofat.py` | keep the last attempt of every (task, trial) |
| Block 2.4 – run OFAT | `lab20/ofat.py` | run the 4 configs and prove they cover the same (task, trial) pairs |
| Block 2.5 – attribution table | `lab20/ofat.py` | pass counts, deltas, gap, reference and residual rows |
| Block 2.6 – commentary | `lab20/ofat.py` | one paragraph naming the largest layer as priority #1 |

**Block 3 — Baseline & Manifest**

| TODO | File | Nội dung |
|---|---|---|
| Block 3.1 – pass^k | `lab20/metrics.py` | unbiased estimator C(c,k)/C(n,k) |
| Block 3.2 – per-task counts | `lab20/metrics.py` | (passed trials, trials) per task from final attempts |
| Block 3.3 – bootstrap CI | `lab20/metrics.py` | exactly the procedure in the docstring |
| Block 3.4 – Wilson CI | `lab20/metrics.py` | Wilson score interval |
| Block 3.5 – agent cost | `lab20/metrics.py` | price one attempt of the target agent |
| Block 3.6 – simulator cost | `lab20/metrics.py` | price one attempt of the user simulator |
| Block 3.7 – unit economics | `lab20/metrics.py` | cost and latency per solved task, P50/P95, eval overhead |
| Block 3.8 – failure rules: infra & simulator | `lab20/failures.py` | rules 5a and 4 |
| Block 3.9 – failure rule: tool error | `lab20/failures.py` | rule 2 (unrecovered tool error) |
| Block 3.10 – failure rule: policy | `lab20/failures.py` | rule 1 (replay, check before applying each write) |
| Block 3.11 – failure rules: truncation & state | `lab20/failures.py` | rule 5b, rule 3, else Other |
| Block 3.12 – prioritisation | `lab20/failures.py` | Frequency x Fix-Leverage ranking |
| Block 3.13 – budget cap N21-N23 | `lab20/manifest.py` | round up to the cent without float noise |
| Block 3.14 – build manifest | `lab20/manifest.py` | fill every field; refuse an unpinned benchmark or a wrong lockfile |
| Block 3.15 – validate manifest | `lab20/manifest.py` | Gate 4 checks listed in the docstring |

Trước khi viết detector cho Block 1, mỗi thành viên đọc tay tối thiểu 5 trajectory (ít nhất 2 ca FAIL và 1 ca
PASS có ≤ 2 user turn) và ghi vào `reports/manual_audit_notes.md`: `trajectory_id`, nhãn, trích dẫn bằng chứng.

## Chạy

```bash
pytest                                       # public tests
python -m lab20 preflight                    # pin, checksum, lockfile, guardrails, pilot 3 tasks, fallback
python -m lab20 audit                        # Block 1
python -m lab20 ofat                         # Block 2
python -m lab20 baseline                     # Block 3
python -m lab20 manifest --team <ten_nhom>   # baseline_manifest.yaml
python -m lab20 report                       # report_individual.md
python -m lab20 all --team <ten_nhom>        # toàn bộ
```

Runner có thể gọi trực tiếp:

```bash
python -m eval_runner --benchmark tau2-bench-retail --task-ids slices/retail_dev_task_ids.json \
  --n-trials 1 --max-budget-usd 2.00 --output-dir runs/<ten_run> \
  [--limit N] [--harness team|ref] [--simulator local|ref] [--model team|ref]
```

## Định dạng log (`runs/*/results.jsonl`)

Mỗi dòng là một **attempt**; retry là dòng riêng với cùng `task_id`, `trial` và `attempt` tăng dần.

| Trường | Mô tả |
|---|---|
| `status` | `pass`, `fail`, `error` (attempt bị hủy do 429, sẽ được retry) |
| `termination_reason` | `user_stop`, `agent_transfer`, `max_turns`, `infra_error`, `rate_limited` |
| `config.target_model`, `config.user_simulator` | alias của model |
| `agent_tokens` | `input` (đã bao gồm `cached_input`), `cached_input`, `output` |
| `sim_tokens` | `input`, `output` của user simulator |
| `wall_clock_sec` | thời gian của attempt |
| `initial_db_hash`, `final_db_hash` | strict end-state hash |
| `messages` | hội thoại `user` / `assistant` (`tool_calls`) / `tool` |

File calibration có thêm `trajectory_id`, `raw_status` và `checker` (kết quả của checker legacy v0.2.4).

## Nộp bài

Commit và nộp trước 23:59 cùng ngày làm lab (giờ Việt Nam):

```
baseline_manifest.yaml
report_individual.md               # điền các mục TEAM NOTE
reports/audit_60_trajectories.csv
reports/ofat_attribution.csv
reports/waterfall_gap.png
reports/failure_breakdown.csv
reports/manual_audit_notes.md
runs/
```

## Chấm điểm

| Gate | Trọng số | Tiêu chí |
|---|---|---|
| 1. Audit Validity | 25% | Nhãn và action của 60 trajectory (−1 điểm mỗi nhãn sai), bằng chứng, exclusion log |
| 2. OFAT Attribution | 25% | Runs 0–3 trên cùng task set, tổng Δ bằng gap, waterfall, nhận xét ưu tiên #1 |
| 3. Baseline Metrics | 25% | pass^1, pass^k kèm CI và metadata, cost/latency per solved task, eval overhead, 5-bucket (Other ≤ 15%) |
| 4. Frozen Manifest | 25% | Hợp lệ; đủ commit SHA, harness release, prompt hash, snapshot ID, k, n, budget cap, lockfile |

Kết quả được so với lời giải tham chiếu; public tests chỉ kiểm tra một phần. Khi nghiệm thu, TA sẽ hỏi trực tiếp
về các trajectory và số liệu trong báo cáo của nhóm.
