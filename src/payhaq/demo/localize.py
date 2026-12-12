"""English/Hindi presentation strings for the PayHaq demo.

The rule citations remain in English; only the summary and letter framing
are localized. This is a UI localization, not a claim that the model was
trained in Hindi.
"""

from __future__ import annotations

from ..formatting import format_inr
from ..schema import Audit, Payslip
from .redact import redact_name


def summary(audit: Audit, language: str = "English") -> str:
    if language != "हिंदी":
        return audit.summary
    if audit.clean:
        return "कोई समस्या नहीं मिली। यह सैलरी स्लिप जाँचे गए नियमों से मेल खाती है।"
    return (
        f"{len(audit.findings)} समस्या(एँ) मिलीं; "
        f"{format_inr(audit.total_underpayment)} बकाया हो सकता है। "
        "यह ऑडिट है, कानूनी सलाह नहीं।"
    )


def build_letter(payslip: Payslip, audit: Audit, language: str = "English") -> str:
    if audit.clean:
        if language == "हिंदी":
            return "इस सैलरी स्लिप में जाँचे गए नियमों के अनुसार कोई सुधार आवश्यक नहीं है।"
        return (
            "No correction is needed on this payslip based on the checked rules.\n\n"
            "Keep this audit with your records."
        )

    if language == "हिंदी":
        lines = [
            "प्रति: मानव संसाधन / पेरोल टीम,",
            "",
            (
                f"मैं {payslip.pay_month} की अपनी सैलरी स्लिप के बारे में लिख रहा/रही हूँ। "
                "मुझे निम्नलिखित बातें मिलीं:"
            ),
            "",
        ]
        for finding in audit.findings:
            lines.append(
                f"- {finding.error_type}: {format_inr(finding.delta)} — {finding.evidence}"
            )
        lines += [
            "",
            f"कुल संभावित बकाया: {format_inr(audit.total_underpayment)}।",
            "कृपया समीक्षा करें और आवश्यक सुधार करें।",
            "",
            "नियम/धाराएँ अंग्रेज़ी में दी गई हैं।",
            "",
            "धन्यवाद,",
            redact_name(payslip.employee.name),
        ]
        return "\n".join(lines)

    lines = [
        "Dear HR / Payroll Team,",
        "",
        (
            f"I am writing about my payslip for {payslip.pay_month}. "
            "I found the following:"
        ),
        "",
    ]
    for finding in audit.findings:
        lines.append(
            f"- {finding.error_type}: {format_inr(finding.delta)} — {finding.evidence}"
        )
    lines += [
        "",
        f"Total amount I believe is owed: {format_inr(audit.total_underpayment)}.",
        "",
        "Please review and correct the payslip. I am happy to share the calculation.",
        "",
        "Regards,",
        redact_name(payslip.employee.name),
    ]
    return "\n".join(lines)
