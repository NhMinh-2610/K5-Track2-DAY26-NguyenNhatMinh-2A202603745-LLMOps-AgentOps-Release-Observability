# Báo cáo cá nhân · Day26 Release gate — Nguyễn Nhật Minh

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Nguyễn Nhật Minh
- MSSV (trùng `student.yaml`): `2A202603745`
- Email:
- Link repository: [Day26 LLMOps & AgentOps](https://github.com/NhMinh-2610/K5-Track2-DAY26-NguyenNhatMinh-2A202603745-LLMOps-AgentOps-Release-Observability)
- Dataset version (in ra khi chạy `eval`): `ds-c59e28a9ac`
- Hệ điều hành / Python: Windows, Python 3.11

## 2. CP1 — Trace agent ADK

- Trace Example 1 (span tool), Example 2 (tên/tag/metadata), Example 3 (span từng agent), Example 4 (score), mỗi trace ghi trace id + ảnh hoặc link:
  - Example 1 có span `say_hello`. `b1ef049e1c90c34509ae60a6d91a2dd3`
  - Example 2 có tên `hello-agent-request`. `f0695e413c74045e763dbdd0dd2111c1`
  - Example 3 có hai agent `researcher` và `writer`. `3eac626be6adde6161140c19809993f9`
  - Example 4 có score `user-feedback = 1` kiểu `NUMERIC`. `ff57bc101d673b4d79ed46707fd48c1f`, [log CP1](../../submission/evidence/cp1-console.txt)
- Vì sao Example 2 phải dùng `run_async()`:

## 3. CP2 — Release unit và baseline

- Digest v1 là `sha256:417e8368e80dc27a`. [Report baseline](../../submission/reports/eval-v1-baseline.json)
- Trường nào nằm trong digest, trường nào không, vì sao:
- Baseline có 20 ticket. Score 75%, category 85%, priority 70%, escalate 70%, JSON hợp lệ 100%, lỗi tool 0%, p95 1057 ms và chi phí 0,000065 USD/ticket.
- Priority và escalate cùng đạt 70%. T001 và T054 trả `escalate=true`, trong khi nhãn chuẩn là `false`. Trace T001 (`d3888abff651ba796e818c8c91546a3c`), Trace T054 (`33d226f4ceb12cc7f5dec2e2db2349a9`)
- Điều gì xảy ra khi sửa `v1.yaml` sau khi đã đăng ký, và vì sao như vậy là đúng:

## 4. CP3 — Eval gate

- Gate trả `INCONCLUSIVE` khi so baseline với `eval --bundle release/bundles/v1.yaml --limit 10`. Candidate có 10 mẫu, policy yêu cầu 15. [Log gate](../../submission/evidence/cp3-gate-inconclusive.txt)
- Lần thử `scratch/v1-temp.yaml` trả `FAIL`. Tăng temperature lên 1.0 làm score giảm từ 75% còn 63,3%. Check `score_drop` vượt giới hạn 2 điểm phần trăm. [Log thử temperature](../../submission/evidence/cp3-gate-scratch.txt)
- INCONCLUSIVE khác FAIL thế nào, vì sao không được coi là PASS:
- Vì sao `score_drop` so với baseline:

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2:
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | 75% | 85% |
| category / priority / escalate | 85% / 70% / 70% | 85% / 85% / 85% |
| p95 latency | 1057 ms | 1086 ms |
| cost / item | 0,000065 USD | 0,000076 USD |

- Đánh đổi cost/latency so với giới hạn trong policy:
- Release `rel-0aeaa77bc9` dừng với judge coverage 70%. Release `rel-b2ae5d1a88` đưa v2 lên production với coverage 100%. [Gate PAUSED](../../submission/reports/rel-0aeaa77bc9-gate.json), [Gate PASS](../../submission/reports/rel-b2ae5d1a88-gate.json)
- Check `eval-gate` xanh. [PR #1](https://github.com/NhMinh-2610/K5-Track2-DAY26-NguyenNhatMinh-2A202603745-LLMOps-AgentOps-Release-Observability/pull/1), [log GitHub](../../submission/evidence/github-pr-1-eval-gate.txt)
- Với T039, v1 trả `P2` và v2 trả đúng nhãn chuẩn `P1`. Trace v1 (`61cb27dd0c7037a0911a9dd9857a23b6`), Trace v2 (`73582a90384e994aacbf88cb0286549a`)

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:
  - 20:02:20 (UTC+7), `blocked` · `rel-aa3abf6b43`.
  - 20:02:36 (UTC+7), `override-promoted` · `rel-f40e0b8c21`. Lần eval sau override cho score 80%. [Report production v3](../../submission/reports/eval-v3-hotfix-production.json)
  - 20:02:46 (UTC+7), `rolled-back` về v2 · `rel-8b7ed78c81`. [Audit](../../release/audit_log.jsonl)
- Hotfix tăng `params.temperature` từ 0.2 lên 1.0. [Diff](../../submission/evidence/cp5-hotfix-diff.txt)
- Hotfix sai cả category lẫn priority với T039 và sai escalate với T054. Score giảm 5 điểm phần trăm, vượt giới hạn 2 điểm phần trăm của gate. Trace T039 (`d2adeddd5c9b977139b4a426b7a4153c`), Trace T054 (`7e7e5bd69bab73dc197e0b3b9f8cba94`), [Gate FAIL](../../submission/reports/rel-aa3abf6b43-gate.json)
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? (dẫn số):
- **Override:** reason, ticket. Override nên được kiểm soát thế nào:
  - Audit ghi `emergency-promotion-v1`, lý do `Mo phong phe duyet khan cap trong lab`, ticket `INC-26`.
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
  - CLI rollback về v2 với ticket `INC-26` mất 3,324 giây. [Log rollback](../../submission/evidence/cp5-rollback.txt)
- **Phòng ngừa:** bạn sẽ đổi gì trong policy/quy trình:
- Check `eval-gate` đỏ. [PR #2](https://github.com/NhMinh-2610/K5-Track2-DAY26-NguyenNhatMinh-2A202603745-LLMOps-AgentOps-Release-Observability/pull/2), [log GitHub](../../submission/evidence/github-pr-2-eval-gate.txt)

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ:
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất:
  - PSI là 0,2766 (`drift`). Cùng digest v2, score từ 85% còn 83,3% và JSON hợp lệ từ 100% còn 90% trên tập cao điểm. [Log drift](../../submission/evidence/b2-drift.txt), [Report cao điểm](../../submission/reports/eval-v2-peak.json)

## 8. Khó khăn và cách xử lý

- Gemini trả 429 ở Example 4 do giới hạn 5 yêu cầu/phút. Lần chạy lại giãn 14 giây giữa các yêu cầu đã hoàn tất. [Log quota](../../submission/evidence/cp1-gemini-rate-limit.txt)

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: [ADK Python Workflow](https://github.com/google/adk-python/blob/main/docs/guides/workflow/workflow/index.md), [Langfuse Python SDK](https://python.reference.langfuse.com/langfuse).
- Công cụ AI đã dùng: Codex hỗ trợ đọc đặc tả, gợi ý triển khai và cấu hình candidate, chạy thử các checkpoint offline.
