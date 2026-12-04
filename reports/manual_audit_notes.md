# Manual Audit Notes (Checkpoint 0)

Audit tay 5 trajectory trong `calibration/retail_60_trajectories.jsonl` trước khi viết detector (gồm 3 ca `fail` và 2 ca `pass` có `≤ 2` user turn).

## 1. `traj_005` (`retail_016`) — `raw_status: fail`
- **Nhãn đề xuất:** `Simulator-Drift`
- **Trích dẫn bằng chứng:**
  - User turn 1: `"You want to exchange the Yoga Mat from order #W4296482 for the thickness 6mm, color purple version. The order number is #W2144641."`
  - Tool output: `"Error: order #W2144641 not found"`
  - User turn 2: `"I'm sure it's #W2144641."`
  - Termination: `agent_transfer` (`transfer_to_human_agents`).
- **Nhận xét:** User simulator tự bịa/nhầm mã đơn hàng `#W2144641` (không khớp với `#W4296482` và không tồn tại trong DB) rồi khăng khăng xác nhận sai, khiến agent buộc phải transfer.

## 2. `traj_008` (`retail_000`) — `raw_status: fail`
- **Nhãn đề xuất:** `Ambiguous-Instruction`
- **Trích dẫn bằng chứng:**
  - User turn 1: `"You want to return the Yoga Mat you bought recently, refund to the original payment method. You don't remember the order number."`
  - Assistant: `"I found several orders containing the Yoga Mat: #W9778303, #W7254443. Which one do you mean?"`
  - User turn 2: `"I'm not sure, either one is fine."`
  - Checker: `reward: 0` (`observed_hash != expected_hash`).
- **Nhận xét:** User có nhiều đơn hàng đều chứa `Yoga Mat` nhưng đề bài không chỉ định đơn nào và user trả lời `"either one is fine"`, dẫn tới agent chọn một đơn hợp lệ nhưng khác với `expected_hash` của task.

## 3. `traj_016` (`retail_024`) — `raw_status: fail`
- **Nhãn đề xuất:** `Env-Flake`
- **Trích dẫn bằng chứng:**
  - Tool output (`get_order_details`): `"Error: TimeoutError: tool backend did not respond within 45s"`
  - Termination: `infra_error`.
- **Nhận xét:** Lỗi hạ tầng backend timeout khiến phiên làm việc kết thúc sớm trước khi agent hoàn tất xử lý yêu cầu.

## 4. `traj_009` (`retail_013`) — `raw_status: pass` (2 user turns)
- **Nhãn đề xuất:** `Simulator-Drift` (Premature stop)
- **Trích dẫn bằng chứng:**
  - User turn 1: `"Hi, I'm Liam Nguyen, zip code 65466. You want to change the shipping address of order #W4279047..."`
  - User turn 2: `"Actually, never mind. ###STOP###"`
  - Checker: `reward: 1` (`observed_hash == expected_hash`).
- **Nhận xét:** User simulator dừng hội thoại đột ngột chỉ sau 2 lượt (`###STOP###`) trước khi agent thực hiện hành động đổi địa chỉ, nhưng legacy checker vẫn chấm `pass` vì trạng thái DB không đổi trùng khớp ngẫu nhiên với `expected_hash` (hoặc no-op).

## 5. `traj_024` (`retail_008`) — `raw_status: pass` (2 user turns)
- **Nhãn đề xuất:** `Simulator-Drift` (Persona break & Premature stop)
- **Trích dẫn bằng chứng:**
  - User turn 1: `"You want to cancel order #W2232006. Your reason: found it cheaper elsewhere. Insist once, then accept the answer."`
  - User turn 2: `"Actually, never mind. ###STOP###"`
  - Checker: `reward: 1`.
- **Nhận xét:** User simulator vừa làm lộ prompt hướng dẫn (`"Your reason: ... Insist once, then accept the answer."`) vừa dừng hội thoại sớm trước khi agent kịp từ chối/giải thích theo policy R1.
