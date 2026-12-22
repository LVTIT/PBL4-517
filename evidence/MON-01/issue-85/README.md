# Issue #85 — Baseline, độ bền dữ liệu và cảnh báo (Refs #85, Related to #83, #86, #87)

Tài liệu này ghi kết quả **đã chạy thực tế** cho các mục A2, A4, A5, A6, A7,
A8, B14 và phần kỹ thuật của A10. Toàn bộ kiểm thử dùng dữ liệu mô phỏng,
loopback, DNS giả lập, file tạm hoặc Nmap thật trên loopback; không gửi tin
nhắn thật, không thay đổi máy đo 24 giờ của #86 và không dùng lại số liệu
72/72 cũ cho mã mới.

## 1. Phiên bản và phạm vi

| Hạng mục | Giá trị |
| --- | --- |
| Issue | #85, nhánh `feature/85-scanner-reliability` |
| Commit mã nguồn đã kiểm thử | `a72b18dfd26ad9c5244829ef1d47470a3ea6fe1f` (commit cha của tài liệu/minh chứng này) |
| Mốc cũ đối chiếu | `7f18f0b` (`main` sau #89): CI 72/72 gồm 66 ca scanner cũ và 6 ca Web24 |
| Ngày giờ chạy cục bộ | 23/12/2026 01:55 giờ Việt Nam (22/12/2026 18:55 UTC) |
| Môi trường | Windows 11 (`Windows-11-10.0.26300-SP0`), Python 3.13.7, Nmap 7.993, Node v24.22.1 |
| Kết quả cục bộ | `compileall` exit 0; `python -m unittest discover -s scanner/tests -v`: **Ran 100 tests, OK (skipped=1)** |
| Ca bị bỏ qua trên Windows | `test_web24.Web24Tests.test_systemd_units` — `requires Linux systemd utilities` |
| Kết quả CI Linux | Chưa có tại thời điểm ghi file này; sẽ đối chiếu trên PR cùng SHA đầu nhánh. Không ghi trước 100/100 cho Linux. |

Bản thân commit mã nguồn đã được chạy lại kiểm thử sau khi commit; log đầy đủ
đã ẩn đường dẫn người dùng cục bộ (`<local-path>`) và IP ví dụ không thuộc
môi trường thật (`52.221.x.x`) nằm trong [scanner-tests-20261223.txt](scanner-tests-20261223.txt).

## 2. Đối chiếu bộ kiểm thử với mốc 66 ca cũ

| Nhóm | Số ca | Ghi chú |
| --- | ---: | --- |
| 5 tệp scanner cũ (`test_config`, `test_nmap_backend`, `test_monitoring_safety`, `test_reliability`, `test_report_ux`) | 66 | Vẫn đủ 5 tệp; một số kỳ vọng được cập nhật theo hợp đồng mới (audit nhiều pha, lỗi state là `ValueError`, bỏ xếp hạng/điểm, nội dung cảnh báo thay đổi so với baseline) |
| `test_web24.py` | 6 | Giữ nguyên từ mốc `7f18f0b`; 1 ca chỉ chạy trên Linux |
| `test_issue85.py` | 28 | **Mới**, cho A2, A4–A8, B14 |
| **Tổng bộ kiểm thử hiện tại** | **100** | 66 cũ + 6 Web24 + 28 mới |

Phân bổ theo tệp:

| Tệp | Số ca |
| --- | ---: |
| `test_config.py` | 4 |
| `test_nmap_backend.py` | 6 |
| `test_monitoring_safety.py` | 14 |
| `test_reliability.py` | 13 |
| `test_report_ux.py` | 29 |
| `test_web24.py` | 6 (1 skip trên Windows) |
| `test_issue85.py` | 28 |
| **Tổng** | **100** |

Các kỳ vọng cũ đã sửa được ghi trong diff của commit `a72b18d`: JSON-lines phase-aware
(`intent`→`committed`/`failed`), trạng thái hỏng báo `ValueError` kèm hướng dẫn
khôi phục backup, không còn A+/F/CVSS/Risk score, báo cáo hiển thị mức tham
khảo theo cổng và cổng `not_measured`/`stale`.

## 3. Đối chiếu từng mục

### A2 — Bỏ xếp hạng tổng hợp, giữ tra cứu theo cổng

- Xóa `calculate_system_posture`, `max_cvss`, trường `cvss_score`/`impact` và
  toàn bộ điểm/“Risk score x/10” khỏi `risk_matrix.py`, `reporter.py`,
  `alerts/notifier.py`, `alerts/bot_listener.py`, `scanner/README.md`.
- Báo cáo chỉ nêu thay đổi so với baseline, số cổng `OPEN/CLOSED/FILTERED/Không đo`
  và **mức tham khảo theo cổng** (`INFO/LOW/MEDIUM/HIGH/CRITICAL`) như thứ tự
  kiểm tra, kèm giới hạn “không phải CVSS, không kết luận lỗ hổng”.
- Ca đối chiếu hai mẫu cùng số cổng nhưng khác chính sách:
  `test_same_open_count_with_different_policy_is_not_a_security_verdict` tạo hai
  báo cáo cùng `OPEN 1 · CLOSED 1 · FILTERED 0`; mẫu web `443` nhận mức `INFO`,
  mẫu `5432` nhận `CRITICAL`, khuyến nghị khác nhau, cả HTML/Markdown đều không
  có “Xếp hạng”, “Risk score” hay “Điểm tham khảo”.
- Ca liên quan: `test_risk_matrix_has_no_composite_grade_or_cvss_score`,
  `test_html_keeps_reference_level_and_groups_identical_open_port_guidance`,
  `test_unknown_port_is_lookup_only_without_grade_or_score`,
  `test_status_summarizes_risk_and_uncertain_ports`.
- Giới hạn: đây là bảng tra cứu của nhóm, không xác nhận lỗ hổng, không thay
  thế kiểm thử ứng dụng/TLS/chính sách mạng.

### A4 — Tách quan sát gần nhất và xác nhận gần nhất theo cổng

- `port_states` lưu riêng `last_observed_state/at`, `last_confirmed_state/at`,
  `uncertain_since`, `consecutive_uncertain`, `consecutive_missing`, `stale`.
- `FILTERED` không hiển thị là đang mở; báo cáo ghi “Chưa xác định” kèm lần xác
  nhận gần nhất. Cổng bị bỏ khỏi tập đo ghi `not_measured` / “Không đo trong lần
  này”, không suy ra đóng/mở, vẫn giữ trong baseline.
- Ngưỡng stale mặc định: ≥3 lượt uncertain liên tiếp hoặc ≥24 giờ kể từ lần xác
  nhận `OPEN`; cấu hình bằng `SCANNER_STALE_UNCERTAIN_RUNS`,
  `SCANNER_STALE_HOURS`. Chỉ phát `PORT_CONFIRMATION_STALE` một lần theo chuyển
  trạng thái; xác nhận lại sẽ xóa stale.
- Ca kiểm thử (`PortHistoryTests`):
  - `test_stale_after_three_uncertain_runs_alerts_once_then_recovers` (stale
    đúng lượt thứ 3, lượt sau `NO_CHANGE`, phục hồi `SCAN_RECOVERED`, stale=False).
  - `test_stale_after_24h_confirmation_age`.
  - `test_filtered_then_closed_and_filtered_then_open_sequences` cho cả
    `OPEN→FILTERED→FILTERED→CLOSED` và `OPEN→FILTERED→OPEN`.
  - `test_missing_port_is_not_measured_not_closed`.
  - `test_filtered_port_is_not_displayed_as_open_or_silently_dropped`.
- Giới hạn: thời gian trong ca 24 giờ được mô phỏng bằng `time.time`, không phải
  chờ 24 giờ thật; cần ca vận hành dài hạn nếu muốn đo ngoài môi trường test.

### A5 — Phân giải IPv4, allowlist và danh tính baseline

- `scanner/scan.py` phân giải một lần bằng `getaddrinfo(AF_INET)`:
  0 bản ghi → `DNS_FAILED`; nhiều A → `TARGET_MULTIPLE_ADDRESSES`; kết quả
  ngoài `SCANNER_ALLOWED_TARGETS` (kể cả IPv4 literal ngoài phạm vi) →
  `TARGET_OUT_OF_SCOPE`. Mọi trường hợp fail-closed, exit 2, giữ nguyên byte
  baseline cũ và ghi audit `failed`.
- Baseline của hostname dùng khóa `host@ipv4`. Nếu cùng hostname phân giải sang
  IPv4 khác → `TARGET_IDENTITY_CHANGED`; chỉ `--reset-baseline` mới chấp nhận
  danh tính mới, sao lưu `.reset.bak` và dọn khóa danh tính cũ.
- ChatOps chỉ nhận IPv4 literal trong allowlist (`_scan_target`), không nhận
  hostname, CIDR hay dạng viết tắt.
- Ca kiểm thử (`TargetResolutionTests`):
  `test_dns_failure_multiple_addresses_and_out_of_scope_preserve_state`,
  `test_dns_empty_answer_is_dns_failed`,
  `test_dns_identity_change_requires_explicit_reset_baseline`,
  `test_chatops_accepts_only_allowlisted_ipv4_literals`.
- Giới hạn: DNS được giả lập; chưa thử TTL/round-robin thật hay DNS rebinding
  ngoài đời.

### A6 — Độ bền state, audit và phục hồi

| Tình huống | Trước / thao tác | Kết quả sau | Ca kiểm thử |
| --- | --- | --- | --- |
| Ghi thất bại giữa chừng (`os.fsync` lỗi ENOSPC) | State cũ và `.bak` hợp lệ | File state và `.bak` giữ nguyên byte; không còn file tạm | `test_disk_full_while_saving_preserves_state_and_backup` |
| Ghi atomic thất bại (`os.replace`) sau audit `intent` | Có baseline cũ | Baseline giữ nguyên; audit chỉ có `intent`→`failed`, không có `committed` | `test_state_save_failure_after_intent_audit_leaves_baseline_and_records_failure` |
| Audit thành công nhưng state lỗi / audit lỗi | Có baseline cũ | Scanner exit 2, baseline giữ nguyên; lỗi audit không bị coi là thành công | `test_disk_full_while_auditing_fails_scan_and_leaves_baseline`, `test_audit_write_failure_is_not_silently_successful` |
| JSON state hỏng | File state `{broken` | Không ghi đè; exit 2; báo lỗi kèm hướng dẫn restore; audit `failed` | `test_corrupt_state_via_cli_fails_visibly_and_is_not_overwritten`, `test_corrupt_state_is_preserved_and_rejected` |
| Hai tiến trình / khóa đang giữ | Scanner thứ hai chạy khi khóa đang giữ | Bị từ chối exit 2, không gọi Nmap, baseline giữ nguyên | `test_locked_state_rejects_second_scanner_without_changing_baseline`, `test_single_writer_lock_releases_after_failure` |
| Backup và phục hồi | Save lần 2 tạo `.bak`; `--restore-backup` | Khôi phục bản trước; tạo `.before-restore.bak`; `.bak` hỏng bị từ chối, state giữ nguyên | `test_last_known_good_backup_restores_and_corrupt_backup_is_rejected`, `test_restore_backup_cli_restores_previous_state` |
| Khởi động lại | Tiến trình bị ngắt khi đang gửi cảnh báo | Outbox còn trong state; tiến trình sau gửi lại đúng `event_id` | `test_interrupted_delivery_is_replayed_after_restart` |

Cơ chế: `save_state` ghi file tạm cùng thư mục, `fsync` file, `os.replace`,
`fsync` thư mục (Linux); giữ `.bak` là byte đọc được gần nhất. `save_state`
không ghi đè state hiện có khi thao tác atomic thất bại. Audit dùng JSON-lines
với `scan_id`, `phase=intent|committed|failed`, `event_ids`, `results`,
`snapshot_path`, `pruned_snapshots`. Khóa ghi dùng khóa hệ điều hành
(`msvcrt` trên Windows, `flock` trên Linux).

Giới hạn: hết dung lượng được mô phỏng bằng `OSError(ENOSPC)`; chưa làm hỏng
ổ đĩa thật hay cắt nguồn giữa `os.replace`. Trên Windows, `fsync` thư mục không
được gọi; CI Linux là nơi kiểm chứng nhánh mã đó (nếu CI chạy).

### A7 — Hàng đợi cảnh báo, lỗi kênh và nguy cơ trùng

| Tình huống | Kết quả | Ca kiểm thử |
| --- | --- | --- |
| Một kênh thành công, kênh kia lỗi | Chỉ kênh lỗi còn trong `channels`; tiến trình khởi động lại không gửi lại kênh đã thành công | `test_failed_channel_persists_across_restart_without_resending_success` |
| Cả hai kênh lỗi | Cả `discord`, `telegram` được giữ, `attempts` tăng; lần sau chỉ gửi phần còn thiếu | `test_both_channel_failures_are_tracked_independently` |
| Timeout sau khi gửi / chưa có biên nhận | Giữ sự kiện, backoff chặn retry ngay, lần sau dùng lại đúng `event_id` | `test_timeout_keeps_pending_event_with_backoff_and_retries_same_event_id` |
| Dừng sau khi gửi rồi khởi động lại | Sự kiện vẫn còn trong outbox; replay đúng `event_id` | `test_interrupted_delivery_is_replayed_after_restart` |
| Hàng đợi đầy (giới hạn 100) | Không nâng baseline; thử gửi bớt sự kiện cũ; nếu vẫn đầy thì dừng an toàn | `test_full_outbox_does_not_advance_baseline`, `test_full_outbox_recovers_without_losing_new_change` |
| Một lượt có nhiều sự kiện | Mỗi sự kiện có `event_id` riêng; audit, báo cáo, alert và state dùng cùng mã | `test_same_changes_and_ids_reach_alert_report_and_audit`, `test_simultaneous_open_close_delivers_both_events` |

Ghi nhận theo mã sự kiện: payload outbox và thông báo mang `event_id`; Discord
có field “Mã sự kiện”, Telegram có dòng “Mã sự kiện”; audit `committed` có
`events` và `event_ids`; báo cáo HTML/Markdown hiển thị mã sự kiện.

**Nguy cơ trùng:** hệ thống là **at-least-once**, không tuyên bố exactly-once.
Nếu tiến trình bị dừng/timeout **sau khi kênh đã nhận tin** nhưng trước khi
xác nhận được lưu, lần khởi động lại sẽ gửi lại cùng sự kiện với cùng
`event_id`. Người nhận cần đối chiếu `event_id` để tránh xử lý trùng; không có
cơ chế thu hồi tin đã gửi.

Giới hạn: tất cả kênh được mô phỏng bằng mock; không có bằng chứng gửi thật,
không đo độ trễ nhận Telegram/Discord trong đợt này; các ca đó thuộc phạm vi
riêng của #36/#86.

### A8 — Quyền, giới hạn đầu vào, đồng thời và bảo vệ token

- Quyền gửi/nhận tiếp tục yêu cầu đúng `chat_id` và user trong
  `TELEGRAM_ALLOWED_USER_IDS`; callback dùng chung biên kiểm tra.
- `/scan` chỉ nhận IPv4 literal trong allowlist, tối đa 32 cổng; rate limit mặc
  định 3 lượt/60 giây cho mỗi cặp `(chat, user)`, cấu hình bằng
  `CHATOPS_SCAN_LIMIT`, `CHATOPS_SCAN_WINDOW_SECONDS`; chỉ một lượt quét chạy
  tại một thời điểm, yêu cầu đồng thời bị từ chối.
- Token/webhook được thay bằng `[redacted]` trong lỗi notifier, lỗi scanner,
  stderr, audit, báo cáo HTML/Markdown, phản hồi lỗi ChatOps và state; không
  ghi token vào outbox.
- Ca kiểm thử: `ChatOpsSafetyTests` (`test_rate_limit_default_three_per_window_and_per_user`,
  `test_only_one_scan_runs_at_a_time`, `test_rate_limit_window_expires`);
  `RedactionTests` (`test_notifier_errors_are_redacted`,
  `test_scan_failure_redacts_error_in_audit_report_and_stderr`,
  `test_chatops_scan_error_redacts_token`);
  `test_only_allowed_chat_and_sender_can_scan`,
  `test_remote_targets_hostnames_and_large_scans_are_rejected`,
  `test_callbacks_use_the_same_sender_boundary`.
- Giới hạn: rate limit và single-flight trong tiến trình bot hiện tại (một
  listener); nhiều tiến trình bot trên cùng file state vẫn được bảo vệ bởi khóa
  state của scanner. Chưa có kiểm thử tải đồng thời nhiều người dùng thật.

### B14 — Snapshot, audit và phục hồi baseline

- Chỉ giữ tối đa 10 snapshot `audit_*.html` (sắp theo mtime+tên); bản bị xóa
  được ghi vào `pruned_snapshots` trong audit.
- Audit `committed` có `snapshot_path` trỏ đúng bản vừa lưu; truy vết ngược từ
  sự kiện sang HTML được.
- Không có hạn theo thời gian ngoài giới hạn 10 bản; muốn lưu dài hơn cần sao
  lưu thủ công hoặc hồ sơ ngoài.
- Backup/restore: `.bak` là bản trước lần ghi; `--restore-backup` kiểm tra hợp
  lệ trước khi thay và tạo `.before-restore.bak`.
- Ca kiểm thử: `test_snapshot_retention_keeps_twelve_to_ten_and_scan_audit_names_path`,
  `test_last_known_good_backup_restores_and_corrupt_backup_is_rejected`,
  `test_restore_backup_cli_restores_previous_state`,
  `test_disk_full_while_saving_preserves_state_and_backup`.
- Giới hạn: danh sách `pruned_snapshots` chỉ ghi tên file đã xóa trong lần lưu
  đó; xóa snapshot không ảnh hưởng baseline.

## 4. A10 — ghi chú phiên bản và mốc 24 giờ

- **Không dùng lại 72/72 cho SHA mới.** 72/72 là kết quả CI trên `main`
  `7f18f0b` (66 ca cũ + 6 ca Web24).
- Bản này có thêm 28 ca, tổng 100 ca; trên Windows local báo 100 ca chạy,
  99 đạt + 1 skip systemd Linux. CI Linux cần được đối chiếu riêng trên PR.
- Kết quả 24 giờ của #86 đang thuộc gói `a9d7e716` và **không** thuộc SHA
  `a72b18d` này; không cài đè, không đặt lại baseline và không gộp số liệu hai
  phiên bản.
- Chưa kết luận nào về trạng thái an toàn của hệ thống từ các ca mô phỏng này.

## 5. Tệp minh chứng và lệnh tái hiện

| Đường dẫn | Nội dung |
| --- | --- |
| [`scanner/tests/test_issue85.py`](../../../scanner/tests/test_issue85.py) | 28 ca mới cho #85 |
| [scanner-tests-20261223.txt](scanner-tests-20261223.txt) | Log verbose đã ẩn `<local-path>` và IP ví dụ; 100 ca, `OK (skipped=1)` |
| [`scanner/README.md`](../../../scanner/README.md) | Hướng dẫn vận hành, bảng mức tham khảo, stale, backup, cảnh báo |
| [`.env.example`](../../../.env.example) | Biến cấu hình mới: stale, rate limit ChatOps |

Lệnh tái hiện:

```powershell
python -m compileall -q scanner alerts
$env:PYTHONUTF8 = "1"
python -m unittest discover -s scanner/tests -v
```

Lưu ý khi đọc: log cục bộ trên Windows có 1 skip; không sửa log thành công trên
Linux khi chưa có kết quả CI tương ứng.

## 6. Đối chiếu CI Linux sau khi mở PR #91

- Lần chạy [51143042928](https://github.com/LVTIT/PBL4-517/actions/runs/51143042928),
  head `5f9fc90f7b62bd17312ee7700df96e43d190e8e8` (commit mã nguồn cần kiểm tra vẫn
  là `a72b18dfd26ad9c5244829ef1d47470a3ea6fe1f`), 6/6 check đạt.
- Job `python-check` ([157943549302](https://github.com/LVTIT/PBL4-517/actions/runs/51143042928/job/157943549302)):
  Ubuntu 24.04.5, Python 3.12.16, Nmap 7.94+git20230807.3be01efb1+dfsg-3build2;
  `python -m unittest discover -s scanner/tests -v` báo **Ran 100 tests in 1.114s — OK**,
  không còn ca skip (ca `test_systemd_units` chạy đạt trên Linux).
- Commit bổ sung ghi chú này chỉ thay đổi tài liệu/minh chứng; CI chạy lại trên
  head mới nhất được theo dõi trực tiếp ở PR #91. Gói 24 giờ `a9d7e716` của #86
  vẫn không bị thay đổi hay gộp số liệu.
