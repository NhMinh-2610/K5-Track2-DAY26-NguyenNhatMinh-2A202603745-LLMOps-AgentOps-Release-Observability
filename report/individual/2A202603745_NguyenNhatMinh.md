# Báo cáo cá nhân · Day26 Release gate — Nguyễn Nhật Minh

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Nguyễn Nhật Minh
- MSSV (trùng `student.yaml`): `2A202603745`
- Email:
- Link repository: [Day26 LLMOps & AgentOps](https://github.com/NhMinh-2610/K5-Track2-DAY26-NguyenNhatMinh-2A202603745-LLMOps-AgentOps-Release-Observability)
- Dataset version (in ra khi chạy `eval`): `ds-c59e28a9ac`
- Hệ điều hành / Python: Windows, Python 3.11
- MSSV xác định bộ 20 ticket và loại hotfix. Mock model và judge dùng seed gắn với ticket nên có thể tái lập metric khi giữ cùng dataset và bundle. [Baseline](../../submission/reports/eval-v1-baseline.json), [log sinh hotfix](../../submission/evidence/cp5-make-fault.txt)

## 2. CP1 — Trace agent ADK

- Trace Example 1 (span tool), Example 2 (tên/tag/metadata), Example 3 (span từng agent), Example 4 (score), mỗi trace ghi trace id + ảnh hoặc link:
  - Example 1 có span `say_hello`. `b1ef049e1c90c34509ae60a6d91a2dd3`. [Ảnh span tool](../../submission/evidence/cp1-trace-example1.jpg)
  - Example 2 có tên `hello-agent-request`, hai tag `google-adk`, `cookbook` và metadata `example = named-trace`. `f0695e413c74045e763dbdd0dd2111c1`. [Ảnh tag và metadata](../../submission/evidence/cp1-trace-named.jpg)
  - Example 3 có hai agent `researcher` và `writer`. `3eac626be6adde6161140c19809993f9`. [Ảnh workflow](../../submission/evidence/cp1-trace-pipeline.jpg)
  - Example 4 có score `user-feedback = 1` kiểu `NUMERIC`. `ff57bc101d673b4d79ed46707fd48c1f`. [Ảnh score](../../submission/evidence/cp1-trace-score.jpg), [log CP1](../../submission/evidence/cp1-console.txt)
- Example 2 duyệt `run_async()` trong khối `propagate_attributes()` để giữ context OpenTelemetry khi tạo span. `run()` đi qua luồng nền và ADK 2.16.1 có sao chép context sang luồng đó. Cách bất đồng bộ giữ luồng truyền context trực tiếp. [Ảnh Example 2](../../submission/evidence/cp1-trace-named.jpg)

## 3. CP2 — Release unit và baseline

- Digest v1 là `sha256:417e8368e80dc27a`. [Report baseline](../../submission/reports/eval-v1-baseline.json)
- Digest băm JSON chuẩn hóa của `model`, `params`, `prompt` và `tools` vì chúng quyết định hành vi của bundle. Thay đổi các trường mô tả như `name` hoặc `description` giữ nguyên digest. [Định nghĩa bundle](../../src/lab/bundle.py)
- Baseline có 20 ticket. Score 75%, category 85%, priority 70%, escalate 70%, JSON hợp lệ 100%, lỗi tool 0%, p95 1057 ms và chi phí 0,000065 USD/ticket.
- Priority và escalate cùng đạt 70%. T001 và T054 trả `escalate=true`, trong khi nhãn chuẩn là `false`. Trace T001 (`d3888abff651ba796e818c8c91546a3c`), trace T054 (`33d226f4ceb12cc7f5dec2e2db2349a9`). [Danh sách lọc theo v1](../../submission/evidence/cp2-langfuse-filter-v1.jpg), [ảnh T001](../../submission/evidence/cp2-baseline-T001.jpg), [ảnh T054](../../submission/evidence/cp2-baseline-T054.jpg)
- Trong bản sao thử nghiệm, đổi temperature từ 0.2 lên 0.4 sau khi đăng ký v1 làm digest đổi. CLI dừng trước khi eval vì digest hiện tại lệch digest trong registry. Ràng buộc này bảo đảm nhãn phiên bản luôn trỏ đến đúng cấu hình đã được đánh giá. [Log kiểm tra](../../submission/evidence/cp2-immutable-v1.txt)

## 4. CP3 — Eval gate

- Gate trả `INCONCLUSIVE` khi so baseline với `eval --bundle release/bundles/v1.yaml --limit 10`. Candidate có 10 mẫu, policy yêu cầu 15. [Log gate](../../submission/evidence/cp3-gate-inconclusive.txt)
- Lần thử `scratch/v1-temp.yaml` trả `FAIL`. Tăng temperature lên 1.0 làm score giảm từ 75% còn 63,3%. Check `score_drop` vượt giới hạn 2 điểm phần trăm. [Log thử temperature](../../submission/evidence/cp3-gate-scratch.txt)
- `INCONCLUSIVE` nghĩa là bằng chứng chưa đủ, như lần chỉ có 10 mẫu so với yêu cầu 15. `FAIL` nghĩa là bằng chứng đủ và ít nhất một check vi phạm. Cả hai đều chưa đủ điều kiện phát hành. [Log gate](../../submission/evidence/cp3-gate-inconclusive.txt)
- `score_drop` đo phần chất lượng mất đi so với bundle đang phục vụ. Hotfix đạt score 80% nhưng đã giảm 5 điểm phần trăm so với v2, trong khi policy chỉ cho phép giảm 2 điểm phần trăm. [Gate hotfix](../../submission/reports/rel-aa3abf6b43-gate.json)

## 5. CP4 — Candidate và phát hành

- Prompt v2 bổ sung tiêu chí P1/P2/P3 và điều kiện cho `escalate=true`. Cả priority và escalate tăng từ 70% lên 85% trên cùng tập 20 ticket. [Bundle v2](../../release/bundles/v2.yaml)
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | 75% | 85% |
| category / priority / escalate | 85% / 70% / 70% | 85% / 85% / 85% |
| p95 latency | 1057 ms | 1086 ms |
| cost / item | 0,000065 USD | 0,000076 USD |

- p95 tăng khoảng 2,7% so với trần tăng 30%. Chi phí mỗi ticket tăng khoảng 16,9% so với trần tăng 100%. [Gate v2](../../submission/reports/rel-b2ae5d1a88-gate.json)
- Release `rel-0aeaa77bc9` dừng với judge coverage 70%. Release `rel-b2ae5d1a88` đưa v2 lên production với coverage 100%. [Gate PAUSED](../../submission/reports/rel-0aeaa77bc9-gate.json), [Gate PASS](../../submission/reports/rel-b2ae5d1a88-gate.json)
- Check `eval-gate` xanh. [PR #1](https://github.com/NhMinh-2610/K5-Track2-DAY26-NguyenNhatMinh-2A202603745-LLMOps-AgentOps-Release-Observability/pull/1), [ảnh check xanh](../../submission/evidence/cp4-pr-green.jpg), [log GitHub](../../submission/evidence/github-pr-1-eval-gate.txt)
- Với T039, v1 trả `P2` và v2 trả đúng nhãn chuẩn `P1`. Trace v1 (`61cb27dd0c7037a0911a9dd9857a23b6`), trace v2 (`73582a90384e994aacbf88cb0286549a`). [Ảnh v1](../../submission/evidence/cp4-T039-v1.jpg), [ảnh v2](../../submission/evidence/cp4-T039-v2.jpg)

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:
  - 20:02:20 (UTC+7), `blocked` · `rel-aa3abf6b43`.
  - 20:02:36 (UTC+7), `override-promoted` · `rel-f40e0b8c21`. Lần eval sau override cho score 80%. [Report production v3](../../submission/reports/eval-v3-hotfix-production.json)
  - 20:02:46 (UTC+7), `rolled-back` về v2 · `rel-8b7ed78c81`. [Audit](../../release/audit_log.jsonl)
- Hotfix tăng `params.temperature` từ 0.2 lên 1.0. [Diff](../../submission/evidence/cp5-hotfix-diff.txt)
- Hotfix sai cả category lẫn priority với T039 và sai escalate với T054. Score giảm 5 điểm phần trăm, vượt giới hạn 2 điểm phần trăm của gate. Trace T039 (`d2adeddd5c9b977139b4a426b7a4153c`), trace T054 (`7e7e5bd69bab73dc197e0b3b9f8cba94`). [Ảnh T039](../../submission/evidence/cp5-trace-hotfix-1.jpg), [ảnh T054](../../submission/evidence/cp5-trace-hotfix-2.jpg), [Gate FAIL](../../submission/reports/rel-aa3abf6b43-gate.json)
- Hai ngưỡng tuyệt đối đều đạt. JSON hợp lệ là 100% so với tối thiểu 95%, tỷ lệ lỗi tool là 0% so với tối đa 5%. Chỉ check tương đối `score_drop` phát hiện hồi quy này. [Gate hotfix](../../submission/reports/rel-aa3abf6b43-gate.json)
- **Override:** reason, ticket. Override nên được kiểm soát thế nào:
  - Audit ghi `emergency-promotion-v1`, lý do `Mo phong phe duyet khan cap trong lab`, ticket `INC-26`.
  - Quy trình đề xuất giới hạn quyền override, yêu cầu người phê duyệt và ticket, đồng thời xác định sẵn phiên bản rollback. Với `INC-26`, theo dõi score ngay sau khi dời nhãn sang v3 để phát hiện hồi quy.
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
  - CLI rollback về v2 với ticket `INC-26` mất 3,324 giây. [Log rollback](../../submission/evidence/cp5-rollback.txt)
  - Rollback cần bundle v2 còn trong registry, lý do và ticket. CLI chỉ đổi nhãn production sang digest đã có nên bỏ được thời gian build, triển khai và eval lại.
- Phòng ngừa bằng cách bắt buộc check `eval-gate` trước khi merge, gồm các thay đổi tham số như temperature. Cảnh báo khi score giảm quá 2 điểm phần trăm so với baseline sau override.
- Check `eval-gate` đỏ. [PR #2](https://github.com/NhMinh-2610/K5-Track2-DAY26-NguyenNhatMinh-2A202603745-LLMOps-AgentOps-Release-Observability/pull/2), [ảnh check đỏ](../../submission/evidence/cp5-pr-red.jpg), [log GitHub](../../submission/evidence/github-pr-2-eval-gate.txt)

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ:
  - Test giữ cohort của session đang mở khi tăng tỷ lệ rollout và kiểm tra abort vẫn giữ cohort session cũ trong lúc drain. Hash chỉ giữ nguyên bucket. Nếu so lại bucket với tỷ lệ mới ở mỗi lượt, session có thể đổi cohort. [Test canary](../../tests/test_my_canary.py)
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất:
  - PSI là 0,2766 (`drift`). Cùng digest v2, score từ 85% còn 83,3% và JSON hợp lệ từ 100% còn 90% trên tập cao điểm. [Log drift](../../submission/evidence/b2-drift.txt), [Report cao điểm](../../submission/reports/eval-v2-peak.json)
  - Khi vận hành, theo dõi PSI từ 0,1 và cảnh báo nếu PSI trên 0,2 lặp lại qua hai cửa sổ đủ mẫu. Ưu tiên điều tra khi metric đầu ra cũng vượt ngưỡng, như JSON hợp lệ 90% dưới mức 95% trong lab.

## 8. Khó khăn và cách xử lý

- Gemini trả 429 ở Example 4 do giới hạn 5 yêu cầu/phút. Lần chạy lại giãn 14 giây giữa các yêu cầu đã hoàn tất. [Log quota](../../submission/evidence/cp1-gemini-rate-limit.txt)

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: [ADK Python Workflow](https://github.com/google/adk-python/blob/main/docs/guides/workflow/workflow/index.md), [Langfuse Python SDK](https://python.reference.langfuse.com/langfuse).
- Công cụ AI đã dùng: Codex hỗ trợ đọc đặc tả, gợi ý triển khai và cấu hình candidate, chạy kiểm thử và trace, chụp bằng chứng và soạn ghi chú kỹ thuật dựa trên kết quả chạy.
