#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan Vietnamese (vi-VN) text for WP:AISIGNS tells, translation calques, and locale bugs.

Author: Mr Dương - Basancorp
Version: 1.0.0
License: MIT
Zero external dependencies (Python 3.9+ standard library only).

Usage:
    python3 check_ai_tells.py draft.md
    python3 check_ai_tells.py draft.md --fix-nfc
    python3 check_ai_tells.py draft.md --strict --json
    cat draft.txt | python3 check_ai_tells.py -
"""
from __future__ import annotations

__author__ = "Mr Dương - Basancorp"
__version__ = "1.0.0"

import argparse
import json
import pathlib
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass
from typing import Iterable, List, Sequence, Tuple

ERROR = "error"
WARN = "warning"


@dataclass
class Finding:
    rule: str
    severity: str
    file: str
    line: int
    message: str
    hint: str = ""

    def format_text(self) -> str:
        tag = "ERROR" if self.severity == ERROR else "WARN "
        out = f"{self.file}:{self.line}: [{tag}] {self.rule} - {self.message}"
        if self.hint:
            out += f"\n    -> Gợi ý: {self.hint}"
        return out


# --------------------------------------------------------------------------- #
# Rule pattern definitions
# --------------------------------------------------------------------------- #

PhraseRule = Tuple[str, str, re.Pattern[str], str, str]


def _compile_rules(raw: Sequence[Tuple[str, str, str, str, str]]) -> List[PhraseRule]:
    return [
        (code, sev, re.compile(pat, re.IGNORECASE), msg, hint)
        for code, sev, pat, msg, hint in raw
    ]


PHRASE_RULES: List[PhraseRule] = _compile_rules([
    # Chatbot artifacts
    (
        "AISIGN_ARTIFACT",
        ERROR,
        r"\b(chắc chắn rồi[!.,]?\s*dưới đây là|dưới đây là bài viết|hy vọng bài viết này giúp ích|tính đến thời điểm cập nhật)\b",
        "Sót câu hội thoại mở/kết của trợ lý ảo (chatbot artifact).",
        "Xoá bỏ hoàn toàn câu dẫn của chatbot, đi thẳng vào nội dung bài viết.",
    ),
    # Brochure / inflated significance buzzwords (WP:AISIGNS)
    (
        "AISIGN_BUZZWORD",
        WARN,
        r"\b(trong bối cảnh kỷ nguyên số|bức tranh toàn cảnh|bức tranh đa sắc|minh chứng sống động|"
        r"đóng vai trò vô cùng then chốt|cột mốc mang tính bước ngoặt|ngọn hải đăng dẫn lối|"
        r"đào sâu vào bản chất|hệ sinh thái toàn diện|mở ra một chương mới)\b",
        "Từ vựng thổi phồng / sáo ngữ đặc trưng của AI (WP:AISIGNS).",
        "Thay bằng sự kiện, con số hoặc tác động thực tế, bỏ lối văn tờ rơi vĩ mô.",
    ),
    # Trailing editorializing clauses
    (
        "AISIGN_TAIL",
        WARN,
        r",\s*(qua đó khẳng định|từ đó phản ánh|góp phần khẳng định|góp phần tô điểm|đánh dấu một cột mốc)\b",
        "Đuôi câu bình luận rỗng (dịch từ mệnh đề -ing kiểu highlighting/underscoring).",
        "Chấm hết câu ngay sau dữ kiện; nếu hệ quả quan trọng thì tách thành câu riêng kèm dẫn chứng.",
    ),
    # Vague attribution / weasel words
    (
        "AISIGN_WEASEL",
        WARN,
        r"\b(các chuyên gia nhận định rằng|nhiều nhà quan sát cho rằng|một số nhà phê bình cho rằng|"
        r"không thể phủ nhận rằng|điều quan trọng cần lưu ý là)\b",
        "Ngôn từ quy chụp nguồn mơ hồ / rào đón sáo rỗng (weasel words).",
        "Nêu đích danh tên người/báo cáo/năm công bố, hoặc nhận thẳng là góc nhìn của người viết.",
    ),
    # Fence-sitting / formulaic endings
    (
        "AISIGN_OUTRO",
        WARN,
        r"\b(thách thức và triển vọng|tóm lại,\s*mặc dù|tựu trung lại,|hứa hẹn sẽ mở ra)\b",
        "Kết bài 'huề cả làng' kiểu văn mẫu AI.",
        "Kết thúc gọn ở luận điểm sắc nhất, một việc nhỏ thử được ngay, hoặc một giới hạn thực tế.",
    ),
    # Machine-translation calques (EN -> VI)
    (
        "CAL001",
        ERROR,
        r"\b(nhấp vào đây để học thêm|học thêm ngay|lời chào tốt nhất|hy vọng email này tìm thấy bạn|"
        r"theo lên vào tuần|giải pháp một cửa|triển khai đến sản xuất|triển khai đến môi trường sản xuất|"
        r"chúng ta cung cấp|cao cấp căn hộ)\b",
        "Cụm từ dịch thô từng chữ từ tiếng Anh (calque).",
        "Đổi sang tiếng Việt tự nhiên (VD: 'Tìm hiểu thêm', 'Trân trọng', 'Giải pháp trọn gói', 'deploy lên production', 'Chúng tôi cung cấp').",
    ),
    (
        "CAL002",
        WARN,
        r"\bđược\s+(thiết kế|xây dựng|phát triển|biên soạn|viết|tạo ra|tối ưu hoá|tối ưu hóa|tin tưởng)\s+bởi\b",
        "Cấu trúc bị động kiểu tiếng Anh ('được ... bởi ...').",
        "Đổi thành 'do [tác nhân] + động từ' hoặc chuyển sang câu chủ động.",
    ),
    # Regulated superlatives & finance claims
    (
        "LAW001",
        WARN,
        r"\b(số 1 việt nam|tốt nhất thị trường|nhanh nhất thị trường|duy nhất tại|bán chạy nhất thị trường|"
        r"cam kết lợi nhuận|đảm bảo sinh lời|đầu tư không rủi ro)\b",
        "Từ ngữ quảng cáo tuyệt đối / cam kết tài chính nhạy cảm pháp lý (Luật Quảng cáo / Luật Chứng khoán).",
        "Thay bằng số liệu thực tế kiểm chứng được (VD: 'được 10.000 khách hàng sử dụng') hoặc gắn chú thích <!-- proof: ... -->.",
    ),
])

OLD_TONE_RE = re.compile(
    r"\b(hòa|hóa|xóa|khỏe|thủy|tùy|hủy|ngụy|tòa|lõa|thỏa)\b", re.IGNORECASE
)
NEW_TONE_RE = re.compile(
    r"\b(hoà|hoá|xoá|khoẻ|thuỷ|tuỳ|huỷ|nguỵ|toà|loã|thoả)\b", re.IGNORECASE
)

FORMAL_PRONOUN_RE = re.compile(r"\b(quý khách|quý vị|quý phụ huynh)\b", re.IGNORECASE)
CASUAL_PRONOUN_RE = re.compile(r"\b(bạn|mình|bọn mình|cả nhà|tụi mình)\b", re.IGNORECASE)

NEG_PARALLEL_RE = re.compile(r"không\s+(?:chỉ|đơn thuần)\s+[^.!?\n]{2,90}?\bmà\s+còn\b", re.IGNORECASE)
BOLD_COLON_BULLET_RE = re.compile(r"^\s*[-*+]\s+\*\*[^*\n]{2,50}?:\*\*\s+\S+")

COMMA_THOUSANDS_RE = re.compile(r"\b\d{1,3}(?:,\d{3})+\b")
DOT_DECIMAL_SCALE_RE = re.compile(r"\b\d+\.\d+\s*(?:tỷ|triệu|nghìn|ngàn|%)\b", re.IGNORECASE)
ASCII_SQM_RE = re.compile(r"\b\d+\s*(?:triệu/|nghìn/|₫/|vnd/)?m2\b", re.IGNORECASE)
PLUS84_ZERO_RE = re.compile(r"\+84[\s.-]*0\d")
US_DATE_RE = re.compile(r"\b(0?[1-9]|1[0-2])/(1[3-9]|2\d|3[01])/(20\d\d)\b")


# --------------------------------------------------------------------------- #
# Core scanner
# --------------------------------------------------------------------------- #

def _strip_code_fences(lines: Sequence[str]) -> List[Tuple[int, str]]:
    """Yield (1-based line_number, line_text) outside fenced code blocks."""
    prose: List[Tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            prose.append((idx, line))
    return prose


def scan_text(text: str, filename: str) -> List[Finding]:
    if "<!-- vtn-disable: all -->" in text:
        return []

    findings: List[Finding] = []
    lines = text.splitlines()

    # 1. NFC check across full file
    for idx, line in enumerate(lines, start=1):
        if unicodedata.normalize("NFC", line) != line:
            findings.append(
                Finding(
                    "NFC001",
                    ERROR,
                    filename,
                    idx,
                    "Phát hiện ký tự tiếng Việt dạng tổ hợp NFD (gây vỡ font và sai độ dài chuỗi).",
                    "Chạy lại script với cờ --fix-nfc để tự động chuẩn hoá sang Unicode NFC.",
                )
            )
            break

    prose = _strip_code_fences(lines)
    prose_joined = "\n".join(line for _, line in prose)

    # 2. Tone-mark consistency (kiểu mới vs kiểu cũ)
    old_hits = [(ln, m.group(0)) for ln, line in prose for m in OLD_TONE_RE.finditer(line)]
    new_hits = [(ln, m.group(0)) for ln, line in prose for m in NEW_TONE_RE.finditer(line)]
    if old_hits and new_hits:
        findings.append(
            Finding(
                "TONE001",
                ERROR,
                filename,
                old_hits[0][0],
                f"Trộn lẫn hai kiểu bỏ dấu thanh trong cùng văn bản (VD: '{old_hits[0][1]}' và '{new_hits[0][1]}').",
                "Thống nhất một kiểu xuyên suốt bài (mặc định ưu tiên kiểu mới: hoà, hoá, xoá, thuỷ, khoẻ).",
            )
        )

    # 3. Register / pronoun mixing
    formal_hits = [(ln, m.group(0)) for ln, line in prose for m in FORMAL_PRONOUN_RE.finditer(line)]
    casual_hits = [(ln, m.group(0)) for ln, line in prose for m in CASUAL_PRONOUN_RE.finditer(line)]
    if formal_hits and casual_hits:
        findings.append(
            Finding(
                "PRO001",
                ERROR,
                filename,
                casual_hits[0][0],
                f"Pha trộn xưng hô trang trọng ('{formal_hits[0][1]}') với xưng hô thân mật ('{casual_hits[0][1]}').",
                "Chọn đúng một hệ xưng hô phù hợp đối tượng độc giả và giữ nguyên từ đầu đến cuối.",
            )
        )

    # 4. Line-by-line phrase & locale checks
    em_dash_lines: List[int] = []
    em_dash_total = 0
    consecutive_bold_bullets = 0
    reported_bullet_block = False

    for ln, line in prose:
        if "<!-- vtn-disable-line -->" in line:
            continue

        # Bold-colon bullet streak detector
        if BOLD_COLON_BULLET_RE.match(line):
            consecutive_bold_bullets += 1
            if consecutive_bold_bullets >= 3 and not reported_bullet_block:
                findings.append(
                    Finding(
                        "AISIGN_BULLET",
                        WARN,
                        filename,
                        ln,
                        "Chuỗi ≥3 gạch đầu dòng theo khuôn '- **Tiêu đề:** Giải thích...' đặc trưng của chatbot.",
                        "Chuyển bớt thành đoạn văn xuôi tự nhiên hoặc bỏ thói quen in đậm cụm đầu + dấu hai chấm ở mọi dòng.",
                    )
                )
                reported_bullet_block = True
        elif line.strip():
            consecutive_bold_bullets = 0
            reported_bullet_block = False

        dash_in_line = line.count("—")
        if dash_in_line:
            em_dash_lines.append(ln)
            em_dash_total += dash_in_line

        for code, sev, regex, msg, hint in PHRASE_RULES:
            if code == "LAW001" and "<!-- proof:" in line:
                continue
            match = regex.search(line)
            if match:
                findings.append(
                    Finding(code, sev, filename, ln, f"{msg} (gặp: '{match.group(0)}')", hint)
                )

        # Locale number / date checks
        if m := COMMA_THOUSANDS_RE.search(line):
            findings.append(
                Finding(
                    "NUM001",
                    WARN,
                    filename,
                    ln,
                    f"Phân cách hàng nghìn kiểu Mỹ bằng dấu phẩy ('{m.group(0)}').",
                    "Tiếng Việt dùng dấu chấm phân cách hàng nghìn (VD: 2.500.000) hoặc rút gọn '2,5 triệu'.",
                )
            )
        if m := DOT_DECIMAL_SCALE_RE.search(line):
            findings.append(
                Finding(
                    "NUM002",
                    WARN,
                    filename,
                    ln,
                    f"Dùng dấu chấm cho số thập phân tiếng Việt ('{m.group(0)}').",
                    "Đổi dấu chấm thập phân thành dấu phẩy (VD: '2,5 tỷ', '3,5%').",
                )
            )
        if m := ASCII_SQM_RE.search(line):
            findings.append(
                Finding(
                    "NUM003",
                    WARN,
                    filename,
                    ln,
                    f"Viết tắt diện tích dạng ASCII ('{m.group(0)}').",
                    "Dùng ký tự số mũ chuẩn Unicode: 'm²'.",
                )
            )
        if m := PLUS84_ZERO_RE.search(line):
            findings.append(
                Finding(
                    "PHONE001",
                    WARN,
                    filename,
                    ln,
                    f"Thừa chữ số 0 sau mã quốc gia +84 ('{m.group(0)}').",
                    "Bỏ số 0 ở đầu khi dùng +84 (VD: '+84 912 345 678').",
                )
            )
        if m := US_DATE_RE.search(line):
            findings.append(
                Finding(
                    "DATE001",
                    WARN,
                    filename,
                    ln,
                    f"Định dạng ngày tháng kiểu Mỹ MM/dd/yyyy ('{m.group(0)}').",
                    "Đổi sang chuẩn ngày/tháng/năm của Việt Nam: dd/MM/yyyy.",
                )
            )

    # 5. Document-level density checks (Em dashes & Negative parallelisms)
    if em_dash_total >= 2:
        findings.append(
            Finding(
                "AISIGN_EMDASH",
                WARN,
                filename,
                em_dash_lines[0],
                f"Xuất hiện {em_dash_total} dấu gạch ngang dài '—' (em dash) trong văn bản.",
                "Tiếng Việt tự nhiên ít dùng '—' để chêm ý; hãy thay bằng dấu phẩy, ngoặc đơn hoặc tách câu.",
            )
        )

    neg_matches = list(NEG_PARALLEL_RE.finditer(prose_joined))
    if len(neg_matches) >= 2:
        first_line = 1
        for ln, line in prose:
            if "không chỉ" in line.lower() or "không đơn thuần" in line.lower():
                first_line = ln
                break
        findings.append(
            Finding(
                "AISIGN_PARALLEL",
                WARN,
                filename,
                first_line,
                f"Lặp lại cấu trúc 'không chỉ... mà còn...' {len(neg_matches)} lần trong cùng bài.",
                "Giữ tối đa 1 lần cho bài dài; đổi các câu còn lại sang câu khẳng định trực tiếp.",
            )
        )

    return sorted(findings, key=lambda f: f.line)


# --------------------------------------------------------------------------- #
# CLI Entrypoint
# --------------------------------------------------------------------------- #

def _iter_targets(paths: Sequence[str]) -> Iterable[Tuple[str, str, pathlib.Path | None]]:
    for raw in paths:
        if raw == "-":
            yield ("<stdin>", sys.stdin.read(), None)
            continue
        p = pathlib.Path(raw)
        if p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in {".md", ".txt", ".mdx", ".html"}:
                    yield (str(child), child.read_text(encoding="utf-8"), child)
        elif p.is_file():
            yield (str(p), p.read_text(encoding="utf-8"), p)
        else:
            print(f"Không tìm thấy đường dẫn: {raw}", file=sys.stderr)
            sys.exit(2)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Quét dấu hiệu văn mẫu AI (WP:AISIGNS), lỗi dịch thô và chuẩn tiếng Việt (vi-VN). Tác giả: Mr Dương - Basancorp."
    )
    parser.add_argument(
        "-V", "--version", action="version", version=f"viet-tu-nhien check_ai_tells {__version__} (Mr Dương - Basancorp)"
    )
    parser.add_argument("paths", nargs="+", help="Đường dẫn file/thư mục cần kiểm tra, hoặc '-' để đọc từ stdin.")
    parser.add_argument("--fix-nfc", action="store_true", help="Tự động chuẩn hoá Unicode NFC ngay trên file.")
    parser.add_argument("--strict", action="store_true", help="Trả mã lỗi 1 ngay cả khi chỉ có cảnh báo (warning).")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON.")
    args = parser.parse_args(argv)

    all_findings: List[Finding] = []
    fixed_files: List[str] = []

    for label, content, file_path in _iter_targets(args.paths):
        if args.fix_nfc and file_path is not None:
            normalized = unicodedata.normalize("NFC", content)
            if normalized != content:
                file_path.write_text(normalized, encoding="utf-8")
                content = normalized
                fixed_files.append(label)
        all_findings.extend(scan_text(content, label))

    if args.json:
        payload = {
            "fixed_nfc": fixed_files,
            "count": len(all_findings),
            "findings": [asdict(f) for f in all_findings],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for fixed in fixed_files:
            print(f"[FIXED] Đã chuẩn hoá Unicode NFC cho: {fixed}")
        if not all_findings:
            print("OK: Không phát hiện lỗi dịch thô hay cụm văn mẫu AI đặc trưng.")
        else:
            for item in all_findings:
                print(item.format_text())
            err_count = sum(1 for f in all_findings if f.severity == ERROR)
            warn_count = len(all_findings) - err_count
            print(f"\nTổng kết: {err_count} lỗi (error), {warn_count} cảnh báo (warning).")

    has_error = any(f.severity == ERROR for f in all_findings)
    if has_error or (args.strict and all_findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
