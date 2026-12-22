# REFERENCES — Nguồn và giấy phép

> Ngày truy cập: 2026-12-20 cho mọi mục, trừ khi ghi khác.
> Cách đọc: "Đọc trực tiếp" là đã tải và đọc nội dung (HTML, abstract hoặc phần liên quan). "Qua tìm kiếm" là chỉ thấy trong kết quả tìm kiếm, chưa mở nguồn gốc.

## A. Nguồn chính thức

| ID | Nguồn | Trạng thái | Dùng cho |
|---|---|---|---|
| S1 | https://vnptai.io/sovereign-intelligence-now | Đọc trực tiếp (HTML) | Toàn bộ thể lệ 2026 (`COMPETITION.md`) |
| S2 | https://hackathon.vnptai.io/ | Đọc trực tiếp; chỉ có form đăng nhập | Portal |
| S3 | https://vnptai.io/age-of-ainicorns | Đọc trực tiếp (HTML) | Thể lệ mùa 2025 |

## B. Báo chí về mùa 2025

| ID | Nguồn | Trạng thái | Nội dung dùng |
|---|---|---|---|
| S4 | https://daibieunhandan.vn/tim-ra-quan-quan-duong-dua-ai-ty-dong-vnpt-ai-hackathon-2025-10402372.html | Qua tìm kiếm | Đội đạt giải Track 2 năm 2025 |
| S5 | https://vtv.vn/chinh-thuc-khai-man-age-of-ainicorns-cong-dong-ai-viet-buoc-vao-duong-dua-thuc-chien-100251209161208128.htm | Qua tìm kiếm | Mô tả chung Track 2 năm 2025 |
| S6 | https://mst.gov.vn/khoi-dong-duong-dua-ai-thuc-chien-cho-nha-phat-trien-viet-197251125084141893.htm | Qua tìm kiếm | Mô tả chung Track 2 năm 2025 |

## C. Paper (arXiv)

Tất cả đã đọc abstract qua arXiv API. Với P13 và P14, đã đọc thêm các phần liên quan trong bản HTML.

| ID | arXiv | Tên | Dùng cho |
|---|---|---|---|
| P1 | 2210.03629 | ReAct: Synergizing Reasoning and Acting in Language Models | Vòng lặp agent |
| P2 | 2405.15793 | SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering | ACI |
| P3 | 2402.01030 | Executable Code Actions Elicit Better LLM Agents (CodeAct) | Code action |
| P4 | 2407.01489 | Agentless: Demystifying LLM-based Software Engineering Agents | Pipeline cố định làm baseline |
| P5 | 2305.04091 | Plan-and-Solve Prompting | Lập kế hoạch |
| P6 | 2303.11366 | Reflexion: Language Agents with Verbal Reinforcement Learning | Tự phản tư (cần phản hồi bên ngoài) |
| P7 | 2310.01798 | Large Language Models Cannot Self-Correct Reasoning Yet | Giới hạn của tự sửa |
| P8 | 2404.06474 | Autonomous Evaluation and Refinement of Digital Agents | LLM evaluator |
| P9 | 2503.13657 | Why Do Multi-Agent LLM Systems Fail? | Rủi ro multi-agent |
| P10 | 2305.05176 | FrugalGPT | Cascade, routing |
| P11 | 2307.03172 | Lost in the Middle: How Language Models Use Long Contexts | Vị trí thông tin trong context |
| P12 | 2508.21433 | The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization | Quản lý context |
| P13 | 2601.11868 | Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces | Định dạng task, phân loại lỗi, token so với thành công |
| P14 | 2604.25850 | Agentic Harness Engineering: Observability-Driven Automatic Evolution of Coding-Agent Harnesses | Ablation thành phần harness, regression blindness |
| P15 | 2606.09498 | Self-Harness: Harnesses That Improve Themselves | Harness đặc thù theo model |
| P16 | 2605.23950 | Stop Comparing LLM Agents Without Disclosing the Harness | Vai trò của harness |
| P17 | 2606.20683 | From Question Answering to Task Completion: A Survey on Agent System and Harness Design | Khung sáu trách nhiệm của harness |
| P18 | 2404.07972 | OSWorld | Computer use, đánh giá theo thực thi |
| P19 | 2506.16042 | OSWorld-Human: Benchmarking the Efficiency of Computer-Use Agents | Bước thừa, độ trễ |
| P20 | 2510.02250 | Scaling Agents for Computer Use (Behavior Judge) | Best-of-N |
| P21 | 2307.13854 | WebArena | Web agent, đánh giá theo chức năng |
| P22 | 2401.13649 | VisualWebArena | Web agent đa phương thức |
| P23 | 2310.11441 | Set-of-Mark Prompting | Định vị phần tử bằng ảnh |
| P24 | 2410.05243 | Navigating the Digital World as Humans Do: Universal Visual Grounding for GUI Agents (UGround) | Định vị phần tử GUI |
| P25 | 2406.13352 | AgentDojo | Prompt injection |
| P26 | 2506.08837 | Design Patterns for Securing LLM Agents against Prompt Injections | Prompt injection |
| P27 | 2503.18813 | Defeating Prompt Injections by Design (CaMeL) | Prompt injection |
| P28 | 2406.12045 | τ-bench | pass^k |
| P29 | 2511.14136 | Beyond Accuracy: A Multi-Dimensional Framework for Evaluating Enterprise Agentic AI Systems (CLEAR) | Độ tin cậy qua nhiều lượt, chi phí |
| P30 | 2407.16741 | OpenHands | Nền tảng agent |
| P31 | 2510.04618 | Agentic Context Engineering (ACE) | Playbook tiến hoá |

Đã xem abstract nhưng ít liên quan, không cần đọc lại: 2402.07456 (OS-Copilot), 2404.13501 (survey về bộ nhớ của agent), 2507.02554 (AI research agent cho MLE-bench), 2509.16941 (SWE-Bench Pro).

## D. Bài kỹ thuật

| ID | URL | Ngày đăng | Dùng cho |
|---|---|---|---|
| B1 | https://www.langchain.com/blog/improving-deep-agents-with-harness-engineering | 2026-02-17 | Harness engineering trên Terminal-Bench 2.0: self-verification, middleware, ngân sách suy luận |
| B2 | https://www.anthropic.com/engineering/building-effective-agents | — | Chọn giải pháp đơn giản nhất; routing; thiết kế tool chống lỗi |
| B3 | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | — | Context rot, just-in-time, compaction, ghi chú |
| B4 | https://www.anthropic.com/engineering/multi-agent-research-system | — | Chi phí token của multi-agent |
| B5 | https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus | — | KV-cache, context chỉ nối thêm, filesystem làm bộ nhớ, recitation |
| B6 | https://cognition.ai/blog/dont-build-multi-agents | — | Nguyên tắc chia sẻ context, agent một luồng |
| B7 | https://xlang.ai/blog/osworld-verified | — | Chất lượng task OSWorld, step budget |
| B8 | https://www.harborframework.com/docs/tasks | — | Định dạng task của Harbor |

Ngoài ra đã thấy qua tìm kiếm, chưa đọc: một bài dev.to về harness leaderboard. Không dùng làm căn cứ.

## E. Repository

License tra qua GitHub API ngày 2026-12-20. Với các repo API trả `NOASSERTION`, đã đọc trực tiếp file LICENSE.

| ID | Repository | License | Vai trò |
|---|---|---|---|
| G1 | xlang-ai/OSWorld | Apache-2.0 | Tham khảo |
| G2 | SWE-agent/SWE-agent | MIT | Tham khảo |
| G3 | SWE-agent/mini-swe-agent | MIT | Tham khảo thiết kế vòng lặp; lớp model mặc định dùng litellm |
| G4 | ServiceNow/BrowserGym | Apache-2.0 (file LICENSE; API trả NOASSERTION) | Tham khảo |
| G5 | web-arena-x/webarena | Apache-2.0 | Tham khảo |
| G6 | OpenHands/OpenHands | MIT (theo API; kiểm tra thư mục con nếu dùng mã) | Tham khảo |
| G7 | OpenHands/software-agent-sdk | MIT | Tham khảo |
| G8 | harbor-framework/terminal-bench-1 (trước đây là laude-institute/terminal-bench) | Apache-2.0 | Tham khảo định dạng task |
| G9 | harbor-framework/harbor | Apache-2.0 | Có thể dùng làm mẫu cho bộ task nội bộ |
| G10 | microsoft/playwright-python | Apache-2.0 | Dependency ứng viên cho công cụ web |
| G11 | microsoft/playwright-mcp | Apache-2.0 | Tham khảo thiết kế accessibility snapshot |
| G12 | browser-use/browser-use | MIT | Không đề xuất dùng |
| G13 | simular-ai/Agent-S | Apache-2.0 | Tham khảo cho GUI |
| G14 | langchain-ai/langgraph | MIT | Không đề xuất làm lõi |
| G15 | BerriAI/litellm | MIT, trừ thư mục `litellm/enterprise/` theo license riêng | Không đề xuất |
| G16 | sierra-research/tau-bench | MIT | Chỉ số pass^k |
| G17 | ethz-spylab/agentdojo | MIT | Ý tưởng cho test injection |
| G18 | pydantic/pydantic | MIT | Dependency ứng viên (tuỳ chọn) |

### Repo của các đội mùa 2025

Đọc README trực tiếp qua raw.githubusercontent.com. Tất cả đều không khai báo license, trừ ghi chú bên dưới. Chỉ đọc ý tưởng, **không chép mã**.

| ID | Repository | License |
|---|---|---|
| T1 | duongtruongbinh/vnpt-ai | Không có |
| T2 | baeGil/vnptAI-Hackathon-2025 | Không có |
| T3 | tb-tian/multi-domain-mcqa | Không có |
| T4 | dducwsxuaan/AI-agent-QA-VNPT-Hackathon | Không có |
| T5 | hdtruong802/VNPT-AI-HACKATHON-TRACK-2 | Không có |
| T6 | nguoimay1103/vnpt-ai-hackathon-solution | Không có |

Ghi chú: các repo phongtdd/VNPT_AI_Hackathon và LongsoftwareAI/VNPT-AI-Hackathon-2025---Team-1stars-submission có Apache-2.0 nhưng chưa đọc nội dung.

## F. Chính sách giấy phép cho mã nộp bài

Thể lệ yêu cầu ghi rõ license và tuân thủ điều khoản khi dùng mã nguồn mở (`COMPETITION.md` §10).

| Loại license | Chính sách |
|---|---|
| MIT, BSD, Apache-2.0, ISC | Được dùng. Ghi tên, phiên bản, license vào bảng dưới và vào tài liệu nộp bài. Apache-2.0: giữ NOTICE nếu có. |
| LGPL | Chỉ dùng dạng thư viện liên kết động. Ghi rõ. |
| GPL, AGPL | Tránh đưa vào image harness, vì nghĩa vụ phân phối khi BTC nhận image. Hỏi trước khi dùng. |
| Không có license | Không chép mã. Chỉ tham khảo ý tưởng. |
| Mã do model sinh ra trong lúc chạy | Không thuộc phạm vi bảng này |

Bảng dependency thực tế của harness (điền khi bắt đầu viết mã):

| Gói | Phiên bản | License | Lý do dùng | Ngày thêm |
|---|---|---|---|---|
| (chưa có) | | | | |
