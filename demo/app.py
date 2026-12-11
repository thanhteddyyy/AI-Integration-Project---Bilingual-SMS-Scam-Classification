"""Gradio demo UI for the Bilingual SMS Scam Classification system.

Supports two modes automatically:
  1. Real pipeline mode (`ScamDetector`): loads trained `.joblib` models from
     `--artifacts`, `demo/models`, `demo_bundle/models`, or `artifacts/`.
  2. Mock preview mode (`MockScamDetector`): falls back automatically (or when
     `--mock` is passed) when trained models are not yet available locally,
     producing the exact `dict` schema of `ScamDetector.predict()`.

Usage:
  python demo/app.py
  python demo/app.py --artifacts demo_bundle/models
  python demo/app.py --mock
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parent
SRC_DIR = REPO_ROOT / "src"
for candidate in (APP_DIR, SRC_DIR):
    if candidate.exists() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from scam_baseline.data.clean import clean_text  # noqa: E402
from scam_baseline.data.masking import URL_RE, mask_vi  # noqa: E402
from scam_baseline.data.scam_types import EN_TIER2_GROUPS, VI_TIER2_GROUPS  # noqa: E402

REQUIRED_MODEL_FILES = (
    "bilingual/svm/model.joblib",
    "langid/model.joblib",
    "tier2_vi/final/model.joblib",
)
OPTIONAL_TIER2_EN_FILE = "tier2_en/final/model.joblib"
LOW_MARGIN_THRESHOLD = 0.3

LABEL_VI = {
    "legitimate": "Tin bình thường (ham)",
    "spam": "Tin rác / quảng cáo (spam)",
    "scam": "Tin lừa đảo (scam)",
}
TIER1_SHORT_VI = {
    "legitimate": "Bình thường",
    "spam": "Tin rác / QC",
    "scam": "Lừa đảo",
}
SCAM_TYPE_VI = {
    "banking_finance": "Mạo danh ngân hàng / ví điện tử",
    "gov_utility_services": "Mạo danh cơ quan nhà nước / điện, nước, nhà mạng",
    "delivery_logistics": "Mạo danh đơn vị giao hàng",
    "job_task_scam": "Việc làm ảo / làm nhiệm vụ",
    "investment": "Đầu tư / tiền ảo lừa đảo",
    "loan_debt": "Cho vay / đòi nợ lừa đảo",
    "prize_lottery": "Trúng thưởng / quà tặng giả",
    "social_impersonation": "Giả danh người thân / người quen",
    "other_scam": "Lừa đảo khác",
}
GROUP_VI = {
    "3.1_brand_authority_spoofing": "3.1 Giả mạo tổ chức",
    "3.2_financial_task": "3.2 Lừa đảo tài chính & việc làm ảo",
    "3.3_prize_lottery": "3.3 Trúng thưởng & quà giả",
    "extension_person_impersonation": "Mở rộng: giả danh cá nhân",
    "extension_other": "Mở rộng: khác",
}
ADVICE_VI = {
    "banking_finance": "Không bấm link, không cung cấp OTP/mật khẩu. Gọi tổng đài in trên thẻ hoặc mở app ngân hàng chính thức để kiểm tra.",
    "gov_utility_services": "Cơ quan nhà nước, điện lực, nhà mạng không gửi link yêu cầu nộp phạt hay cập nhật thông tin. Tra cứu trên VNeID / cổng dịch vụ công / app chính thức.",
    "delivery_logistics": "Kiểm tra đơn trên app mua sắm hoặc web chính thức của hãng vận chuyển; không trả phí qua link lạ.",
    "job_task_scam": "Việc 'nhẹ lương cao', làm nhiệm vụ phải nạp tiền trước là lừa đảo. Không chuyển tiền để 'kích hoạt' hay 'nhận hoa hồng'.",
    "investment": "Không tham gia sàn, nhóm 'kéo lợi nhuận' không được cấp phép; lợi nhuận cam kết cao là dấu hiệu lừa đảo.",
    "loan_debt": "Không nộp 'phí giải ngân/bảo hiểm khoản vay' trước. Bị đòi nợ đe dọa: lưu bằng chứng và báo công an.",
    "prize_lottery": "Không có giải thưởng nào bắt đóng phí trước. Không bấm link nhận thưởng.",
    "social_impersonation": "Gọi điện (gọi thoại/video) trực tiếp cho người thân để xác minh trước khi chuyển tiền.",
    "other_scam": "Không bấm link lạ, không chuyển tiền hay cung cấp thông tin cá nhân khi chưa xác minh.",
}
TRANSFER_REQUEST_RE = re.compile(
    r"(?i)(cho (?:em|anh|chị|chi|tao|tớ|to|mình|minh)?\s*mượn|cho\s+muon|mượn tạm|muon tam|vay tạm|vay tam|"
    r"chuyển (?:giúp|gấp|tạm|ngay|khoản gấp)|chuyen (?:giup|gap|tam|ngay)|ck (?:giúp|gấp|tạm)|"
    r"(?:tk|tài khoản|tai khoan) còn (?:đủ|tiền)|(?:tk|tài khoản|tai khoan) con (?:du|tien))"
)
TRANSFER_WARNING = (
    "Tin có yêu cầu chuyển/mượn tiền. Kể cả khi giống tin người quen, tài khoản người gửi có thể đã bị chiếm: "
    "hãy GỌI ĐIỆN xác minh trước khi chuyển."
)

EXAMPLE_MESSAGES: list[list[str]] = [
    ["Mai 8h họp nhóm ở thư viện nhé, nhớ mang laptop"],
    ["Flash sale! 50% off all shoes this weekend. Shop now at http://shoes.com. Reply STOP to opt out"],
    ["Vietcombank thong bao: Tai khoan cua quy khach bi tam khoa, vui long xac thuc tai vcb-xacminh.top"],
    ["Tuyen CTV lam viec tai nha, luong 500k-2tr/ngay, chi can dien thoai. Ket ban Zalo 0901234567"],
    ["USPS: your package is on hold due to an incomplete address. Update here: http://usps-redelivery.top"],
    ["Mẹ ơi con đang cấp cứu, chuyển giúp con 5 triệu vào STK 0123456789"],
    ["Your OTP is 482913. Do not share it with anyone."],
]
EXAMPLE_LABELS: list[str] = [
    "Họp nhóm ở thư viện",
    "Flash sale giảm giá 50%",
    "Thông báo khóa tài khoản ngân hàng",
    "Tuyển CTV làm việc tại nhà",
    "Thông báo giữ kiện hàng USPS",
    "Nhờ chuyển tiền gấp (người thân)",
    "Thông báo mã OTP ngân hàng",
]

_EN_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{6,}\d)(?!\w)")
_EN_EMAIL_RE = re.compile(r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b")
_EN_NUM_RE = re.compile(r"\b\d+(?:[.,]\d+)?\b")
_VI_CHARS_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)
_VI_NO_ACCENT_HINTS = (
    "tai khoan", "xac minh", "chuyen", "giup", "muon", "ngan hang", "ho so", "giai ngan",
    "thong bao", "trieu", "nghin", "phat nguoi", "hop nhom", "thu vien", "gui", "soan",
)


def _normalize_en_placeholders_fallback(text: str) -> str:
    text = URL_RE.sub("<URL>", str(text))
    text = _EN_EMAIL_RE.sub("<EMAIL>", text)
    text = _EN_PHONE_RE.sub("<PHONE>", text)
    return _EN_NUM_RE.sub("<NUMBER>", text)


def _detect_language_mock(cleaned: str) -> tuple[str, float]:
    lowered = cleaned.lower()
    if _VI_CHARS_RE.search(lowered) or any(h in lowered for h in _VI_NO_ACCENT_HINTS):
        return "vi", 0.99
    return "en", 0.98


def _is_official_qc_ham(lowered: str) -> bool:
    return ("[qc]" in lowered or "(qc)" in lowered) and ("tu choi" in lowered or "tc gui" in lowered)


class MockScamDetector:
    """Schema-identical heuristic mock used only when trained `.joblib` artifacts are missing."""

    tier2_en = True  # simulates full pipeline capability in preview mode

    def predict(self, text: str) -> dict[str, Any]:
        cleaned = clean_text(text)
        result: dict[str, Any] = {"input": text, "warnings": [], "notes": []}
        if not cleaned:
            result.update(label=None, notes=["Tin rỗng."])
            return result

        language, lang_conf = _detect_language_mock(cleaned)
        result["language"] = language
        result["language_confidence"] = lang_conf
        tier1_text = mask_vi(cleaned) if language == "vi" else _normalize_en_placeholders_fallback(cleaned)

        lowered = cleaned.lower()
        has_url = bool(URL_RE.search(cleaned))
        suspicious_tld = any(ext in lowered for ext in (".top", ".xyz", ".vip", ".cc", ".icu", "xacminh", "phatnguoi", "track-fix"))
        scores = {"legitimate": 0.42, "spam": -0.65, "scam": -0.78}
        top_words: list[tuple[str, float]] = []

        if _is_official_qc_ham(lowered):
            scores = {"legitimate": 1.15, "spam": -0.35, "scam": -1.40}
            top_words = [("tu choi", 0.41), ("qc", 0.36)]
        elif any(k in lowered for k in ("flash sale", "off all", "reply stop", "khong chinh chu", "mo ban", "chiet khau", "lai suat 0%", "sim so dep", "1900")) and not suspicious_tld:
            scores = {"legitimate": -0.25, "spam": 0.92, "scam": -0.45}
            top_words = [("sale", 0.39), ("reply stop", 0.28)]
        elif suspicious_tld or any(k in lowered for k in ("tam khoa", "phat nguoi", "phi bao hiem", "giai ngan", "trung thuong", "package is on hold", "your otp", "tuyen ctv", "xac minh tai")):
            scores = {"legitimate": -0.95, "spam": -0.42, "scam": 1.24}
            for w in ("xac minh", "tam khoa", "tuyen ctv", "zalo", "package", "hold", "otp"):
                if w in lowered:
                    top_words.append((w, 0.45))
            if has_url and not top_words:
                top_words.append(("url", 0.42))
        elif "cho muon" in lowered or "chuyen giup" in lowered or "mượn" in lowered or "chuyển giúp" in lowered:
            # Deliberately mirrors the real pipeline's documented limitation on personal-voice messages.
            scores = {"legitimate": 0.34, "spam": -0.58, "scam": 0.12}
            top_words = [("chuyen", 0.21), ("giup", 0.16)]
        else:
            top_words = [(w, 0.24) for w in tier1_text.split()[:3]]

        label = max(scores, key=scores.get)
        sorted_scores = sorted(scores.values(), reverse=True)
        margin = round(sorted_scores[0] - sorted_scores[1], 4)

        result.update(
            label=label,
            label_vi=LABEL_VI[label],
            label_scores=scores,
            label_margin=margin,
            tier1_text=tier1_text,
            tier1_top_words=top_words[:6],
            scam_type=None,
            scam_type_vi=None,
            scam_group=None,
            scam_group_vi=None,
            scam_type_scores=None,
            scam_type_margin=None,
            tier2_text=None,
            tier2_top_words=[],
            advice=None,
        )

        if label == "scam":
            groups = VI_TIER2_GROUPS if language == "vi" else EN_TIER2_GROUPS
            scam_type = "other_scam"
            t2_words: list[tuple[str, float]] = []
            if any(k in lowered for k in ("vietcombank", "vcb", "ngan hang", "bank", "tai khoan", "otp")):
                scam_type = "banking_finance"
                t2_words = [("tai khoan", 0.62), ("vietcombank", 0.55)]
            elif any(k in lowered for k in ("csgt", "phat nguoi", "cong an", "dien luc", "vneid", "irs", "tax")):
                scam_type = "gov_utility_services"
                t2_words = [("phat nguoi", 0.64), ("csgt", 0.58)]
            elif any(k in lowered for k in ("usps", "dhl", "giao hang", "package", "parcel", "don hang")):
                scam_type = "delivery_logistics"
                t2_words = [("package", 0.68), ("usps", 0.52)]
            elif any(k in lowered for k in ("tuyen ctv", "viec lam", "lam viec tai nha", "hoa hong")):
                scam_type = "job_task_scam"
                t2_words = [("tuyen ctv", 0.66), ("lam viec", 0.52)]
            elif language == "vi" and any(k in lowered for k in ("vay", "giai ngan", "bao hiem", "no")):
                scam_type = "loan_debt"
                t2_words = [("giai ngan", 0.61), ("vay", 0.54)]
            elif any(k in lowered for k in ("trung thuong", "won", "gift", "qua tang")):
                scam_type = "prize_lottery"
                t2_words = [("trung thuong", 0.59)]

            t2_scores = {cls_name: (-0.55 if cls_name != scam_type else 1.05) for cls_name in groups}
            group = groups[scam_type]
            result.update(
                scam_type=scam_type,
                scam_type_vi=SCAM_TYPE_VI[scam_type],
                scam_group=group,
                scam_group_vi=GROUP_VI[group],
                scam_type_scores=t2_scores,
                scam_type_margin=1.6,
                tier2_text=tier1_text,
                tier2_top_words=t2_words,
                advice=ADVICE_VI[scam_type],
            )

        if TRANSFER_REQUEST_RE.search(cleaned):
            result["warnings"].append(TRANSFER_WARNING)
        result["notes"].append("Chế độ xem trước (Mock): kết quả mô phỏng cấu trúc đầu ra, chưa nạp file .joblib thật.")
        return result


def resolve_artifacts_dir(explicit: str | Path | None = None) -> Path | None:
    """Locate a directory containing the 3 required trained model artifacts."""
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(Path(explicit))
    candidates.extend([
        APP_DIR / "models",
        APP_DIR / "demo_bundle" / "models",
        REPO_ROOT / "demo_bundle" / "models",
        REPO_ROOT / "artifacts",
    ])
    for base in candidates:
        if all((base / rel).exists() for rel in REQUIRED_MODEL_FILES):
            return base
    return None


def load_detector(artifacts_dir: str | Path | None = None, force_mock: bool = False) -> tuple[Any, dict[str, Any]]:
    """Load real `ScamDetector` when models & dependencies exist, else fall back to `MockScamDetector`."""
    if not force_mock:
        found_dir = resolve_artifacts_dir(artifacts_dir)
        if found_dir is not None:
            try:
                from scam_baseline.predict import ScamDetector

                detector = ScamDetector(found_dir)
                return detector, {
                    "mode": "real",
                    "artifacts_dir": str(found_dir),
                    "has_tier2_en": detector.tier2_en is not None,
                    "reason": "",
                }
            except Exception as exc:
                return MockScamDetector(), {
                    "mode": "mock",
                    "artifacts_dir": str(found_dir),
                    "has_tier2_en": True,
                    "reason": f"Không nạp được model thật ({type(exc).__name__}: {exc}). Đang chạy chế độ Mock.",
                }
    return MockScamDetector(), {
        "mode": "mock",
        "artifacts_dir": None,
        "has_tier2_en": True,
        "reason": "Chưa tìm thấy bộ model `.joblib` (artifacts/ hoặc demo_bundle/models/). Đang chạy chế độ Mock.",
    }


CUSTOM_CSS = """
.gradio-container {
  max-width: 1200px !important;
  margin: 0 auto !important;
  font-family: "Inter", "Segoe UI", Roboto, -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
}

.sms-header {
  padding: 6px 0 12px 0;
  margin-bottom: 10px;
  border-bottom: 1px solid #e2e8f0;
}
.sms-header-title {
  font-size: 1.75rem;
  font-weight: 800;
  line-height: 1.25;
  margin: 0 0 4px 0;
  color: #0f172a;
}
.sms-header-sub {
  font-size: 0.96rem;
  color: #475569;
  margin: 0 0 10px 0;
}
.sms-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.sms-pill {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  color: #334155;
}
.sms-pill--accent {
  background: #eff6ff;
  border-color: #bfdbfe;
  color: #1d4ed8;
}

.sms-banner,
.sms-card,
.sms-explain,
.sms-sysinfo {
  border-radius: 10px;
  line-height: 1.5;
  font-family: inherit;
}
.sms-banner {
  padding: 10px 14px;
  border-width: 1px;
  border-style: solid;
  margin-bottom: 10px;
}
.sms-card {
  padding: 16px;
  border-width: 2px;
  border-style: solid;
}
.sms-badge {
  font-size: 0.82em;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.sms-title {
  font-size: 1.35em;
  font-weight: 700;
  margin: 4px 0;
}
.sms-meta {
  font-size: 0.92em;
}
.sms-tier2 {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed rgba(239, 68, 68, 0.45);
}
.sms-tier2-group {
  font-size: 0.92em;
  margin-top: 2px;
}
.sms-box {
  margin-top: 8px;
  padding: 9px 12px;
  border-radius: 7px;
  border-width: 1px;
  border-style: solid;
}
.sms-note {
  margin-top: 6px;
  font-size: 0.88em;
}

/* Empty state 3-step pipeline */
.sms-empty-title {
  font-size: 1.08rem;
  font-weight: 700;
  margin-bottom: 4px;
}
.sms-empty-sub {
  font-size: 0.92rem;
  opacity: 0.88;
}
.sms-steps {
  display: flex;
  align-items: stretch;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 14px;
}
.sms-step {
  flex: 1 1 155px;
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid #cbd5e1;
  background: #ffffff;
}
.sms-step-num {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 800;
  letter-spacing: 0.06em;
  padding: 1px 6px;
  border-radius: 4px;
  background: #dbeafe;
  color: #1d4ed8 !important;
  margin-bottom: 4px;
}
.sms-step-title {
  font-size: 0.92rem;
  font-weight: 700;
  margin-bottom: 2px;
}
.sms-step-desc {
  font-size: 0.82rem;
  opacity: 0.85;
}
.sms-step-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 1.1rem;
  opacity: 0.65;
  padding: 0 2px;
}

/* Explanation panel: chips & diverging SVM bar charts */
.sms-explain {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.sms-explain-section {
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid #e2e8f0;
  background: #ffffff;
  color: #0f172a;
}
.sms-section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.sms-section-title {
  font-size: 0.95rem;
  font-weight: 700;
  color: #0f172a;
}
.sms-section-note {
  font-size: 0.82rem;
  color: #64748b;
  margin-bottom: 8px;
}
.sms-margin-pill {
  font-size: 0.78rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  color: #334155;
}
.sms-chips-group {
  margin-top: 6px;
}
.sms-chips-label {
  font-size: 0.84rem;
  font-weight: 600;
  color: #334155;
  margin-bottom: 6px;
}
.sms-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.sms-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid #cbd5e1;
  font-size: 0.84rem;
  font-weight: 600;
}
.sms-chip-score {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.78rem;
  opacity: 0.88;
}
.sms-chip--legitimate {
  background: #ecfdf5;
  border-color: #6ee7b7;
  color: #065f46;
}
.sms-chip--spam {
  background: #fffbeb;
  border-color: #fcd34d;
  color: #92400e;
}
.sms-chip--scam {
  background: #fef2f2;
  border-color: #fca5a5;
  color: #991b1b;
}
.sms-chip-empty {
  font-size: 0.84rem;
  font-style: italic;
  color: #64748b;
}

.sms-bar-card {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed #e2e8f0;
}
.sms-bar-card:first-of-type {
  margin-top: 0;
  padding-top: 0;
  border-top: none;
}
.sms-bar-list {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.sms-bar-row {
  display: grid;
  grid-template-columns: minmax(145px, 1.35fr) minmax(130px, 2fr) 74px;
  gap: 10px;
  align-items: center;
  padding: 4px 6px;
  border-radius: 6px;
}
.sms-bar-row--winner {
  background: #f8fafc;
  font-weight: 700;
}
.sms-bar-label {
  font-size: 0.85rem;
  line-height: 1.3;
  color: #1e293b;
}
.sms-bar-code {
  display: inline-block;
  font-size: 0.74rem;
  color: #64748b;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.sms-bar-track {
  position: relative;
  height: 16px;
  border-radius: 6px;
  background: #f1f5f9;
  border: 1px solid #e2e8f0;
  display: flex;
  overflow: hidden;
}
.sms-bar-half {
  width: 50%;
  height: 100%;
  display: flex;
  align-items: center;
}
.sms-bar-half--neg {
  justify-content: flex-end;
}
.sms-bar-half--pos {
  justify-content: flex-start;
}
.sms-bar-zero {
  position: absolute;
  left: 50%;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #94a3b8;
  transform: translateX(-50%);
  z-index: 2;
}
.sms-bar-fill {
  height: 100%;
  min-width: 2px;
}
.sms-bar-fill--neg {
  background: #94a3b8;
  border-radius: 4px 0 0 4px;
}
.sms-bar-fill--pos {
  background: #3b82f6;
  border-radius: 0 4px 4px 0;
}
.sms-bar-fill--winner-legitimate {
  background: #10b981;
}
.sms-bar-fill--winner-spam {
  background: #f59e0b;
}
.sms-bar-fill--winner-scam {
  background: #ef4444;
}
.sms-bar-val {
  text-align: right;
  font-size: 0.82rem;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  color: #334155;
}

.sms-sysinfo {
  padding: 10px 12px;
  margin-bottom: 10px;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  font-size: 0.86rem;
  color: #334155;
}
.sms-footer {
  margin-top: 14px;
  padding-top: 10px;
  border-top: 1px solid #e2e8f0;
  text-align: center;
  font-size: 0.84rem;
  color: #64748b;
}

@media (max-width: 640px) {
  .sms-bar-row {
    grid-template-columns: 1fr 70px;
  }
  .sms-bar-track {
    grid-column: 1 / -1;
    order: 3;
  }
}

/* Light mode status & verdict palettes */
.sms-card--legitimate {
  background: #ecfdf5 !important;
  border-color: #10b981 !important;
  color: #064e3b !important;
}
.sms-card--legitimate * {
  color: #064e3b !important;
}
.sms-banner--mock,
.sms-card--spam {
  background: #fffbeb !important;
  border-color: #f59e0b !important;
  color: #78350f !important;
}
.sms-banner--mock *,
.sms-card--spam * {
  color: #78350f !important;
}
.sms-card--scam {
  background: #fef2f2 !important;
  border-color: #ef4444 !important;
  color: #7f1d1d !important;
}
.sms-card--scam * {
  color: #7f1d1d !important;
}
.sms-card--empty {
  background: #f8fafc !important;
  border-color: #cbd5e1 !important;
  color: #1e293b !important;
}
.sms-card--empty * {
  color: #1e293b !important;
}
.sms-advice {
  background: #ffffff !important;
  border-color: #fca5a5 !important;
  border-left: 4px solid #ef4444 !important;
  color: #7f1d1d !important;
}
.sms-advice * {
  color: #7f1d1d !important;
}
.sms-unsure {
  background: #fef3c7 !important;
  border-color: #f59e0b !important;
  color: #78350f !important;
  font-size: 0.92em;
}
.sms-unsure * {
  color: #78350f !important;
}
.sms-warn {
  background: #fff7ed !important;
  border-color: #fb923c !important;
  border-left: 4px solid #ea580c !important;
  color: #7c2d12 !important;
}
.sms-warn * {
  color: #7c2d12 !important;
}
.sms-note {
  color: #475569 !important;
}
.sms-banner code,
.sms-card code,
.sms-sysinfo code {
  background: rgba(15, 23, 42, 0.08) !important;
  color: inherit !important;
  padding: 1px 6px;
  border-radius: 4px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

/* Dark mode (Gradio sets .dark on body / .gradio-container) */
.dark .sms-header {
  border-bottom-color: #334155;
}
.dark .sms-header-title {
  color: #f8fafc;
}
.dark .sms-header-sub {
  color: #cbd5e1;
}
.dark .sms-pill {
  background: #1e293b;
  border-color: #475569;
  color: #e2e8f0;
}
.dark .sms-pill--accent {
  background: #172554;
  border-color: #1d4ed8;
  color: #bfdbfe;
}
.dark .sms-step {
  background: #0f172a !important;
  border-color: #334155 !important;
}
.dark .sms-step-num {
  background: #1e3a8a !important;
  color: #bfdbfe !important;
}
.dark .sms-explain-section {
  background: #0f172a;
  border-color: #334155;
  color: #f1f5f9;
}
.dark .sms-section-title {
  color: #f1f5f9 !important;
}
.dark .sms-bar-label {
  color: #f1f5f9 !important;
}
.dark .sms-section-note {
  color: #94a3b8 !important;
}
.dark .sms-bar-code {
  color: #94a3b8 !important;
}
.dark .sms-chip-empty {
  color: #94a3b8 !important;
}
.dark .sms-footer {
  color: #94a3b8 !important;
  border-top-color: #334155;
}
.dark .sms-chips-label {
  color: #cbd5e1 !important;
}
.dark .sms-bar-val {
  color: #e2e8f0 !important;
}
.dark .sms-margin-pill {
  background: #1e293b;
  border-color: #475569;
  color: #e2e8f0;
}
.dark .sms-chip--legitimate {
  background: #052e16;
  border-color: #10b981;
  color: #a7f3d0;
}
.dark .sms-chip--spam {
  background: #451a03;
  border-color: #f59e0b;
  color: #fde68a;
}
.dark .sms-chip--scam {
  background: #450a0a;
  border-color: #ef4444;
  color: #fecaca;
}
.dark .sms-bar-card {
  border-top-color: #334155;
}
.dark .sms-bar-row--winner {
  background: #1e293b;
}
.dark .sms-bar-track {
  background: #1e293b;
  border-color: #334155;
}
.dark .sms-bar-zero {
  background: #64748b;
}
.dark .sms-bar-fill--neg {
  background: #64748b;
}
.dark .sms-sysinfo {
  background: #0f172a;
  border-color: #334155;
  color: #cbd5e1;
}
.dark .sms-footer {
  border-top-color: #334155;
}
.dark .sms-card--legitimate {
  background: #052e16 !important;
  border-color: #10b981 !important;
  color: #ecfdf5 !important;
}
.dark .sms-card--legitimate * {
  color: #ecfdf5 !important;
}
.dark .sms-banner--mock {
  background: #451a03 !important;
  border-color: #f59e0b !important;
  color: #fef3c7 !important;
}
.dark .sms-banner--mock * {
  color: #fef3c7 !important;
}
.dark .sms-card--spam {
  background: #451a03 !important;
  border-color: #f59e0b !important;
  color: #fef3c7 !important;
}
.dark .sms-card--spam * {
  color: #fef3c7 !important;
}
.dark .sms-card--scam {
  background: #450a0a !important;
  border-color: #f87171 !important;
  color: #fee2e2 !important;
}
.dark .sms-card--scam * {
  color: #fee2e2 !important;
}
.dark .sms-card--empty {
  background: #1e293b !important;
  border-color: #475569 !important;
  color: #f1f5f9 !important;
}
.dark .sms-card--empty * {
  color: #f1f5f9 !important;
}
.dark .sms-advice {
  background: #2b0909 !important;
  border-color: #ef4444 !important;
  border-left: 4px solid #f87171 !important;
  color: #fecaca !important;
}
.dark .sms-advice * {
  color: #fecaca !important;
}
.dark .sms-unsure {
  background: #422006 !important;
  border-color: #f59e0b !important;
  color: #fef08a !important;
}
.dark .sms-unsure * {
  color: #fef08a !important;
}
.dark .sms-warn {
  background: #431407 !important;
  border-color: #fb923c !important;
  border-left: 4px solid #fb923c !important;
  color: #ffedd5 !important;
}
.dark .sms-warn * {
  color: #ffedd5 !important;
}
.dark .sms-note {
  color: #cbd5e1 !important;
}
.dark .sms-banner code {
  background: rgba(255, 255, 255, 0.14) !important;
  color: #ffffff !important;
}
.dark .sms-card code {
  background: rgba(255, 255, 255, 0.14) !important;
  color: #ffffff !important;
}
.dark .sms-sysinfo code {
  background: rgba(255, 255, 255, 0.14) !important;
  color: #ffffff !important;
}
"""


def _render_header_html(meta: dict[str, Any]) -> str:
    pills = [
        "<span class='sms-pill sms-pill--accent'>Song ngữ VI–EN</span>",
        "<span class='sms-pill'>LangID · NB ký tự 1–3</span>",
        "<span class='sms-pill'>Tầng 1 · Linear SVM (3 lớp)</span>",
        "<span class='sms-pill'>Tầng 2 VI · 9 loại</span>",
    ]
    if meta.get("has_tier2_en"):
        pills.append("<span class='sms-pill'>Tầng 2 EN · 6 loại</span>")
    return (
        "<div class='sms-header'>"
        "<h1 class='sms-header-title'>Phát hiện tin nhắn lừa đảo song ngữ Việt–Anh</h1>"
        "<p class='sms-header-sub'>Hệ thống phân loại SMS 2 tầng tự huấn luyện từ đầu</p>"
        f"<div class='sms-pills'>{''.join(pills)}</div>"
        "</div>"
    )


def _render_fallback_banner(meta: dict[str, Any]) -> str:
    if meta.get("mode") == "real" and meta.get("has_tier2_en"):
        return ""
    if meta.get("mode") == "real":
        return (
            "<div class='sms-banner sms-banner--mock'>"
            "<strong>Lưu ý cấu hình:</strong> "
            "<span class='sms-meta'>Chưa có model Tầng 2 tiếng Anh (<code>tier2_en/final/model.joblib</code>) — "
            "tin tiếng Anh sẽ dừng ở phân loại Tầng 1.</span>"
            "</div>"
        )
    return (
        "<div class='sms-banner sms-banner--mock'>"
        "<strong>Chế độ xem trước (Mock):</strong> "
        f"<span class='sms-meta'>{html_lib.escape(str(meta.get('reason', '')))} "
        "Khi có <code>demo_bundle.zip</code> hoặc <code>artifacts/</code>, giao diện sẽ tự động nạp model thật.</span>"
        "</div>"
    )


def _render_system_info_html(meta: dict[str, Any]) -> str:
    mode_txt = "ScamDetector (đã nạp đầy đủ)" if meta.get("mode") == "real" else "MockScamDetector (xem trước)"
    src_txt = html_lib.escape(str(meta.get("artifacts_dir") or "Không có"))
    t2_en_txt = "Có (6 lớp)" if meta.get("has_tier2_en") else "Chưa có"
    return (
        "<div class='sms-sysinfo'>"
        f"<div><strong>Trạng thái nạp mô hình:</strong> {html_lib.escape(mode_txt)}</div>"
        f"<div><strong>Thư mục artifacts:</strong> <code>{src_txt}</code></div>"
        f"<div><strong>Thành phần:</strong> LangID (NB ký tự 1–3) · Tầng 1 (Linear SVM song ngữ) · "
        f"Tầng 2 VI (9 lớp) · Tầng 2 EN ({t2_en_txt})</div>"
        "</div>"
    )


def _render_footer_html() -> str:
    return (
        "<div class='sms-footer'>"
        "Kết quả chỉ mang tính tham khảo — hãy luôn xác minh qua kênh chính thức trước khi chuyển tiền hoặc cung cấp thông tin."
        "</div>"
    )


def _render_verdict_html(r: dict[str, Any]) -> str:
    if r.get("label") is None:
        return (
            "<div class='sms-card sms-card--empty'>"
            "<div class='sms-empty-title'>Sẵn sàng phân tích tin nhắn</div>"
            "<div class='sms-empty-sub'>Nhập tin nhắn SMS tiếng Việt (có dấu / không dấu) hoặc tiếng Anh ở cột bên trái, "
            "hoặc chọn nhanh một kịch bản mẫu.</div>"
            "<div class='sms-steps'>"
            "<div class='sms-step'>"
            "<div class='sms-step-num'>BƯỚC 01</div>"
            "<div class='sms-step-title'>Nhận diện ngôn ngữ</div>"
            "<div class='sms-step-desc'>Naive Bayes (1–3 ký tự) → <code>vi</code> / <code>en</code></div>"
            "</div>"
            "<div class='sms-step-arrow'>→</div>"
            "<div class='sms-step'>"
            "<div class='sms-step-num'>BƯỚC 02</div>"
            "<div class='sms-step-title'>Phân loại Tầng 1</div>"
            "<div class='sms-step-desc'>Linear SVM → Ham / Spam / Scam</div>"
            "</div>"
            "<div class='sms-step-arrow'>→</div>"
            "<div class='sms-step'>"
            "<div class='sms-step-num'>BƯỚC 03</div>"
            "<div class='sms-step-title'>Tầng 2 &amp; Khuyến nghị</div>"
            "<div class='sms-step-desc'>Loại lừa đảo (9 VI / 6 EN) + Cảnh báo luật</div>"
            "</div>"
            "</div>"
            "</div>"
        )

    badges = {
        "scam": ("sms-card--scam", "CẢNH BÁO LỪA ĐẢO"),
        "spam": ("sms-card--spam", "TIN RÁC / QUẢNG CÁO"),
        "legitimate": ("sms-card--legitimate", "TIN BÌNH THƯỜNG"),
    }
    variant_cls, badge = badges.get(r["label"], ("sms-card--empty", str(r["label"]).upper()))
    lang_name = "Tiếng Việt (vi)" if r["language"] == "vi" else "Tiếng Anh (en)"
    margin = float(r.get("label_margin") or 0.0)
    low_margin_html = ""
    if margin < LOW_MARGIN_THRESHOLD:
        low_margin_html = (
            "<div class='sms-box sms-unsure'>"
            f"<strong>Mô hình phân vân (margin = {margin:.3f} &lt; 0,30):</strong> "
            "độ chính xác thực tế ở vùng biên chỉ khoảng 50%, cần kiểm tra thủ công thêm."
            "</div>"
        )

    tier2_html = ""
    if r.get("scam_type"):
        t2_margin = r.get("scam_type_margin")
        t2_scores = r.get("scam_type_scores") or {}
        t2_m_str = f" · Margin tầng 2: <code>{float(t2_margin):.3f}</code>" if t2_margin is not None else ""
        if t2_margin is not None and float(t2_margin) < LOW_MARGIN_THRESHOLD and len(t2_scores) >= 2:
            top_two = sorted(t2_scores, key=t2_scores.get, reverse=True)[:2]
            kind_display = "Phân vân giữa: " + " / ".join(SCAM_TYPE_VI.get(t, t) for t in top_two)
            code_display = " / ".join(top_two)
        else:
            kind_display = str(r["scam_type_vi"])
            code_display = str(r["scam_type"])
        tier2_html = (
            "<div class='sms-tier2'>"
            f"<div><strong>Loại lừa đảo (Tầng 2):</strong> {html_lib.escape(kind_display)} "
            f"(<code>{html_lib.escape(code_display)}</code>)</div>"
            f"<div class='sms-tier2-group'><strong>Nhóm:</strong> "
            f"{html_lib.escape(str(r['scam_group_vi']))}{t2_m_str}</div>"
            f"<div class='sms-box sms-advice'><strong>Khuyến nghị:</strong> {html_lib.escape(str(r['advice']))}</div>"
            "</div>"
        )

    warnings_html = "".join(
        f"<div class='sms-box sms-warn'><strong>Cảnh báo luật an toàn:</strong> {html_lib.escape(w)}</div>"
        for w in r.get("warnings", [])
    )
    notes_html = "".join(
        f"<div class='sms-note'>ℹ {html_lib.escape(n)}</div>"
        for n in r.get("notes", [])
    )

    return (
        f"<div class='sms-card {variant_cls}'>"
        f"<div class='sms-badge'>{badge}</div>"
        f"<div class='sms-title'>{html_lib.escape(str(r['label_vi']))}</div>"
        f"<div class='sms-meta'>Ngôn ngữ: <strong>{lang_name}</strong> "
        f"(độ tin cậy LangID: {float(r['language_confidence']):.2%}) · "
        f"Margin tầng 1: <code>{margin:.4f}</code></div>"
        f"{low_margin_html}{tier2_html}{warnings_html}{notes_html}</div>"
    )


def _render_word_chips(words: list[tuple[str, float]], tone: str, label: str, empty_msg: str) -> str:
    tone_cls = f"sms-chip--{tone}" if tone in ("legitimate", "spam", "scam") else "sms-chip--scam"
    if words:
        chips = "".join(
            f"<span class='sms-chip {tone_cls}'>"
            f"<span>{html_lib.escape(str(w))}</span>"
            f"<span class='sms-chip-score'>{float(s):+.3f}</span>"
            "</span>"
            for w, s in words
        )
        body = f"<div class='sms-chips'>{chips}</div>"
    else:
        body = f"<div class='sms-chip-empty'>{html_lib.escape(empty_msg)}</div>"
    return (
        "<div class='sms-chips-group'>"
        f"<div class='sms-chips-label'>{html_lib.escape(label)}</div>"
        f"{body}"
        "</div>"
    )


def _render_svm_bars(
    scores: dict[str, float],
    winner: str | None,
    label_map: dict[str, str],
    title: str,
    margin: float | None,
    winner_tone: str,
) -> str:
    if not scores:
        return ""
    max_abs = max(max(abs(float(v)) for v in scores.values()), 0.5)
    margin_html = f"<span class='sms-margin-pill'>Margin: {float(margin):.3f}</span>" if margin is not None else ""
    winner_cls_suffix = winner_tone if winner_tone in ("legitimate", "spam", "scam") else "scam"

    rows: list[str] = []
    for cls_name, raw_val in sorted(scores.items(), key=lambda kv: -kv[1]):
        val = float(raw_val)
        pct = min(abs(val) / max_abs * 100.0, 100.0)
        is_winner = cls_name == winner
        row_cls = "sms-bar-row sms-bar-row--winner" if is_winner else "sms-bar-row"
        display_name = label_map.get(cls_name, cls_name)

        neg_bar = ""
        pos_bar = ""
        if val < 0:
            neg_bar = f"<div class='sms-bar-fill sms-bar-fill--neg' style='width: {pct:.1f}%;'></div>"
        else:
            pos_cls = f"sms-bar-fill sms-bar-fill--pos sms-bar-fill--winner-{winner_cls_suffix}" if is_winner else "sms-bar-fill sms-bar-fill--pos"
            pos_bar = f"<div class='{pos_cls}' style='width: {pct:.1f}%;'></div>"

        rows.append(
            f"<div class='{row_cls}'>"
            f"<div class='sms-bar-label'>{html_lib.escape(display_name)} "
            f"<span class='sms-bar-code'>{html_lib.escape(cls_name)}</span></div>"
            "<div class='sms-bar-track'>"
            f"<div class='sms-bar-half sms-bar-half--neg'>{neg_bar}</div>"
            "<div class='sms-bar-zero'></div>"
            f"<div class='sms-bar-half sms-bar-half--pos'>{pos_bar}</div>"
            "</div>"
            f"<div class='sms-bar-val'>{val:+.4f}</div>"
            "</div>"
        )

    return (
        "<div class='sms-bar-card'>"
        "<div class='sms-section-head'>"
        f"<div class='sms-section-title'>{html_lib.escape(title)}</div>"
        f"{margin_html}"
        "</div>"
        f"<div class='sms-bar-list'>{''.join(rows)}</div>"
        "</div>"
    )


def _render_explain_html(r: dict[str, Any]) -> str:
    if r.get("label") is None:
        return ""

    t1_tone = str(r.get("label") or "scam")
    chips_blocks = [
        _render_word_chips(
            r.get("tier1_top_words") or [],
            tone=t1_tone,
            label="Tầng 1 (Ham / Spam / Scam)",
            empty_msg="Không có từ n-gram nổi bật (mô hình chủ yếu dựa vào n-gram ký tự).",
        )
    ]
    if r.get("scam_type"):
        chips_blocks.append(
            _render_word_chips(
                r.get("tier2_top_words") or [],
                tone="scam",
                label="Tầng 2 (Loại lừa đảo)",
                empty_msg="Không có từ khóa n-gram nổi bật cho Tầng 2.",
            )
        )

    bars_blocks = [
        _render_svm_bars(
            scores=r.get("label_scores") or {},
            winner=r.get("label"),
            label_map=TIER1_SHORT_VI,
            title="Điểm SVM Tầng 1",
            margin=r.get("label_margin"),
            winner_tone=t1_tone,
        )
    ]
    if r.get("scam_type_scores"):
        bars_blocks.append(
            _render_svm_bars(
                scores=r["scam_type_scores"],
                winner=r.get("scam_type"),
                label_map=SCAM_TYPE_VI,
                title="Điểm SVM Tầng 2",
                margin=r.get("scam_type_margin"),
                winner_tone="scam",
            )
        )

    return (
        "<div class='sms-explain'>"
        "<div class='sms-explain-section'>"
        "<div class='sms-section-head'>"
        "<div class='sms-section-title'>Từ / cụm từ đẩy quyết định của mô hình</div>"
        "</div>"
        f"{''.join(chips_blocks)}"
        "</div>"
        "<div class='sms-explain-section'>"
        "<div class='sms-section-note'>Khoảng cách có dấu tới siêu phẳng SVM (lớn hơn = khả năng cao hơn) — không phải xác suất %.</div>"
        f"{''.join(bars_blocks)}"
        "</div>"
        "</div>"
    )


def format_outputs(result: dict[str, Any]) -> tuple[str, str, str, dict[str, Any]]:
    """Map raw detector `dict` to Gradio output components."""
    verdict_html = _render_verdict_html(result)
    explain_html = _render_explain_html(result)
    debug_text = (
        f"tier1_text: {result.get('tier1_text') or ''}\n"
        f"tier2_text: {result.get('tier2_text') or ''}"
    )
    return verdict_html, explain_html, debug_text, result


def build_app(artifacts_dir: str | Path | None = None, force_mock: bool = False):
    """Create and configure the Gradio Blocks application."""
    os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    try:
        import gradio as gr
    except ImportError as exc:
        raise RuntimeError(
            "Chưa cài đặt `gradio`. Chạy `pip install gradio` (hoặc cài theo demo/README.md) rồi khởi động lại."
        ) from exc

    detector, meta = load_detector(artifacts_dir=artifacts_dir, force_mock=force_mock)

    def analyze(text: str):
        return format_outputs(detector.predict(text))

    def clear_all():
        return "", _render_verdict_html({"label": None}), "", "", {}

    with gr.Blocks(title="Phát hiện tin nhắn lừa đảo song ngữ Việt–Anh") as demo:
        gr.HTML(_render_header_html(meta), apply_default_css=False)
        fallback_banner = _render_fallback_banner(meta)
        if fallback_banner:
            gr.HTML(fallback_banner, apply_default_css=False)

        with gr.Row():
            with gr.Column(scale=5):
                sms_input = gr.Textbox(
                    lines=5,
                    label="Nội dung tin nhắn SMS (Tiếng Việt có dấu / không dấu hoặc Tiếng Anh)",
                    placeholder="Ví dụ: Vietcombank thong bao tai khoan bi tam khoa, xac minh tai...",
                )
                with gr.Row():
                    analyze_btn = gr.Button("Phân tích tin nhắn", variant="primary")
                    clear_btn = gr.Button("Xóa")

                gr.Examples(
                    examples=EXAMPLE_MESSAGES,
                    example_labels=EXAMPLE_LABELS,
                    inputs=[sms_input],
                    label="7 kịch bản mẫu kiểm thử (bấm để nạp vào ô nhập)",
                )

            with gr.Column(scale=7):
                verdict_out = gr.HTML(
                    value=_render_verdict_html({"label": None}),
                    label="Kết quả phân loại",
                    apply_default_css=False,
                )
                explain_out = gr.HTML(value="", apply_default_css=False)
                with gr.Accordion("Chi tiết kỹ thuật (văn bản đã che số & JSON thô)", open=False):
                    gr.HTML(_render_system_info_html(meta), apply_default_css=False)
                    debug_text_out = gr.Textbox(lines=3, interactive=False, label="Văn bản đưa vào mô hình")
                    raw_json_out = gr.JSON(label="Kết quả dict thô (predict_pipeline)")

        gr.HTML(_render_footer_html(), apply_default_css=False)

        analyze_btn.click(analyze, inputs=[sms_input], outputs=[verdict_out, explain_out, debug_text_out, raw_json_out])
        sms_input.submit(analyze, inputs=[sms_input], outputs=[verdict_out, explain_out, debug_text_out, raw_json_out])
        clear_btn.click(clear_all, inputs=[], outputs=[sms_input, verdict_out, explain_out, debug_text_out, raw_json_out])

    return demo


def main() -> None:
    import gradio as gr

    parser = argparse.ArgumentParser(description="Run the Gradio demo UI for Bilingual SMS Scam Detection.")
    parser.add_argument("--artifacts", type=Path, help="Path to models/artifacts directory.")
    parser.add_argument("--mock", action="store_true", help="Force Mock preview mode even if models exist.")
    parser.add_argument("--share", action="store_true", help="Create a public Gradio share link.")
    parser.add_argument("--server-name", default="127.0.0.1")
    parser.add_argument("--server-port", type=int, default=7860)
    args = parser.parse_args()

    theme = gr.themes.Soft(
        primary_hue="blue",
        neutral_hue="slate",
        font=[
            gr.themes.GoogleFont("Inter", weights=(400, 500, 600, 700, 800)),
            "Segoe UI",
            "Roboto",
            "-apple-system",
            "BlinkMacSystemFont",
            "Helvetica Neue",
            "Arial",
            "sans-serif",
        ],
        font_mono=[
            gr.themes.GoogleFont("JetBrains Mono", weights=(400, 600)),
            "Cascadia Code",
            "Consolas",
            "ui-monospace",
            "monospace",
        ],
    )
    app = build_app(artifacts_dir=args.artifacts, force_mock=args.mock)
    app.launch(
        server_name=args.server_name,
        server_port=args.server_port,
        share=args.share,
        theme=theme,
        css=CUSTOM_CSS,
    )


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
