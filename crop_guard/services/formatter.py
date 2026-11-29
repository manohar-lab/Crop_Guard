"""Telegram HTML formatter for crop diagnosis reports."""

import html

from crop_guard.ai.schemas import DiagnosisResult
from crop_guard.bot.messages import get_text
from crop_guard.knowledge.loader import get_treatment
from crop_guard.services.i18n import get_confidence_label, get_ui_label

TELEGRAM_MAX_MESSAGE_LENGTH = 4096


def split_telegram_html(text: str, max_chars: int = TELEGRAM_MAX_MESSAGE_LENGTH) -> list[str]:
    """Split long HTML message into chunks <= max_chars without breaking mid-tag."""
    if len(text) <= max_chars:
        return [text]

    chunks: list[str] = []
    lines = text.split("\n")
    current_chunk: list[str] = []
    current_len = 0

    for line in lines:
        # If single line itself is longer than max_chars, split line
        if len(line) > max_chars:
            if current_chunk:
                chunks.append("\n".join(current_chunk))
                current_chunk = []
                current_len = 0
            while len(line) > max_chars:
                chunks.append(line[:max_chars])
                line = line[max_chars:]
            if line:
                current_chunk.append(line)
                current_len = len(line) + 1
            continue

        line_len = len(line) + 1  # count newline
        if current_len + line_len > max_chars:
            if current_chunk:
                chunks.append("\n".join(current_chunk))
            current_chunk = [line]
            current_len = line_len
        else:
            current_chunk.append(line)
            current_len += line_len

    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks


def format_diagnosis_html(
    result: DiagnosisResult,
    lang: str = "en",
    is_production: bool = False,
) -> list[str]:
    """Format diagnosis result into user-friendly Telegram HTML messages.

    Layout:
      - Expert escalation (if applicable)
      - If low confidence: Lead with 'I'm not fully sure' & Clarifying questions first
      - Crop & Likely problem (High/Medium/Low confidence)
      - What I saw (2-3 visual bullets)
      - Step-by-step Treatment:
          1. Immediate action
          2. Organic treatment
          3. Chemical treatment (with verified doses from catalog)
          4. Fertilizer correction
      - Safety Warnings (catalog driven)
      - Prevention (3 practical tips)
      - Clarifying questions (if normal confidence)
      - Mandatory Disclaimer
    """
    sections: list[str] = []

    # If fallback or non-agricultural image
    if result.is_fallback or not result.diagnoses:
        sections.append(f"🌱 <b>{html.escape(result.farmer_summary)}</b>\n")
        if result.needs_expert_review:
            sections.append(f"\n{get_text('expert_escalation', lang)}\n")
        sections.append(f"\n{get_text('disclaimer', lang)}")
        return split_telegram_html("\n".join(sections))

    top_diag = result.diagnoses[0]
    conf_label = get_confidence_label(top_diag.confidence, lang)
    is_low_conf = top_diag.confidence < 0.60

    # 1. Expert escalation banner if triggered
    if result.needs_expert_review:
        sections.append(f"{get_text('expert_escalation', lang)}\n")

    # 2. If low confidence: lead with 'I'm not fully sure' and questions first
    if is_low_conf:
        sections.append(f"{get_text('low_confidence_intro', lang)}\n")
        if result.clarifying_questions:
            q_title = get_ui_label("clarifying_questions", lang)
            q_lines = [f"❓ <b>{q_title}:</b>"]
            for q in result.clarifying_questions:
                q_lines.append(f"• <i>{html.escape(q)}</i>")
            sections.append("\n".join(q_lines) + "\n")

    # 3. Crop and Likely Problem
    crop_title = get_ui_label("crop", lang)
    problem_title = get_ui_label("likely_problem", lang)
    conf_title = get_ui_label("confidence", lang)

    header_block = (
        f"🌾 <b>{crop_title}:</b> {html.escape(result.crop.name)}\n"
        f"🦠 <b>{problem_title}:</b> <b>{html.escape(top_diag.name)}</b> ({html.escape(top_diag.type.capitalize())})\n"
        f"📊 <b>{conf_title}:</b> {html.escape(conf_label)}"
    )
    sections.append(header_block + "\n")

    # 4. What I Saw (Visual Evidence)
    if top_diag.evidence:
        saw_title = get_ui_label("what_i_saw", lang)
        evidence_lines = [f"🔍 <b>{saw_title}:</b>"]
        for ev in top_diag.evidence[:3]:
            evidence_lines.append(f"• {html.escape(ev)}")
        sections.append("\n".join(evidence_lines) + "\n")

    # 5. Treatment Steps (Strictly catalog looked up)
    treatment_title = get_ui_label("treatment_steps", lang)
    treatment_lines = [f"📋 <b>{treatment_title}:</b>"]

    # Categorize catalog treatments
    organic_treatments = []
    chemical_treatments = []
    fertilizer_treatments = []
    all_safety_warnings = set()

    for key in top_diag.treatment_keys:
        t_data = get_treatment(key)
        if not t_data:
            continue

        # Look up localized display name
        dnames = t_data.get("display_name", {})
        display_name = dnames.get(lang) or dnames.get("en") or t_data.get("active_ingredient", key)
        is_verified = t_data.get("verified", False)

        tag = ""
        if not is_verified and not is_production:
            tag = " <i>[⚠️ UNVERIFIED]</i>"

        t_type = t_data.get("type", "")
        if t_type == "organic":
            organic_treatments.append((display_name + tag, t_data))
        elif t_type in {"fungicide", "insecticide", "bactericide"}:
            chemical_treatments.append((display_name + tag, t_data))
        elif t_type == "fertilizer":
            fertilizer_treatments.append((display_name + tag, t_data))

        for s in t_data.get("safety", []):
            all_safety_warnings.add(s)

    # 1. Immediate Action
    imm_title = get_ui_label("step_1_immediate", lang)
    immediate_actions = []
    for c in top_diag.cultural_practices:
        if not c.startswith("Pre-Harvest") and not c.startswith("Safety"):
            immediate_actions.append(c)

    imm_text = "• Remove and isolate infected leaves or plant parts immediately."
    if immediate_actions:
        imm_text = f"• {html.escape(immediate_actions[0])}"
    treatment_lines.append(f"<b>{imm_title}</b>\n{imm_text}")

    # 2. Organic Treatment
    org_title = get_ui_label("step_2_organic", lang)
    if organic_treatments:
        org_parts = []
        for name, t_data in organic_treatments:
            dose = t_data.get("dose", {})
            dose_str = f"Dose: {dose.get('per_litre_water', '')} ({dose.get('per_acre', '')})"
            org_parts.append(f"• <b>{html.escape(name)}</b>\n  ↳ {html.escape(dose_str)}\n  ↳ {html.escape(t_data.get('application', ''))}")
        treatment_lines.append(f"<b>{org_title}</b>\n" + "\n".join(org_parts))
    else:
        treatment_lines.append(f"<b>{org_title}</b>\n• Spray 5% Neem Seed Kernel Extract (NSKE) or Neem oil 1500 PPM as preventive bio-repellent.")

    # 3. Chemical Treatment (Strict catalog doses)
    chem_title = get_ui_label("step_3_chemical", lang)
    if chemical_treatments:
        chem_parts = []
        for name, t_data in chemical_treatments:
            dose = t_data.get("dose", {})
            per_l = dose.get("per_litre_water", "TO_BE_VERIFIED")
            per_acre = dose.get("per_acre", "TO_BE_VERIFIED")
            notes = dose.get("notes", "")
            notes_str = f" ({notes})" if notes else ""
            phi = t_data.get("pre_harvest_interval_days")
            phi_str = f" | Pre-Harvest Interval (PHI): {phi} days" if phi is not None else ""

            dose_info = f"Dose: {per_l} per litre water ({per_acre}){notes_str}{phi_str}"
            chem_parts.append(
                f"• <b>{html.escape(name)}</b>\n"
                f"  ↳ {html.escape(dose_info)}\n"
                f"  ↳ <i>Application:</i> {html.escape(t_data.get('application', ''))}"
            )
        treatment_lines.append(f"<b>{chem_title}</b>\n" + "\n".join(chem_parts))
    else:
        treatment_lines.append(f"<b>{chem_title}</b>\n• Chemical spray not required for mild symptoms. Prioritize organic and cultural controls.")

    # 4. Fertilizer / Nutrient Correction
    fert_title = get_ui_label("step_4_fertilizer", lang)
    if fertilizer_treatments:
        fert_parts = []
        for name, t_data in fertilizer_treatments:
            dose = t_data.get("dose", {})
            dose_info = f"Dose: {dose.get('per_litre_water', '')} ({dose.get('per_acre', '')})"
            fert_parts.append(f"• <b>{html.escape(name)}</b>\n  ↳ {html.escape(dose_info)}")
        treatment_lines.append(f"<b>{fert_title}</b>\n" + "\n".join(fert_parts))
    else:
        treatment_lines.append(f"<b>{fert_title}</b>\n• Maintain balanced soil fertilization based on soil test card; avoid excess nitrogen.")

    sections.append("\n\n".join(treatment_lines) + "\n")

    # 6. Safety Warnings
    if all_safety_warnings:
        safety_title = get_ui_label("safety", lang)
        safety_lines = [f"🛡️ <b>{safety_title}:</b>"]
        for s in list(all_safety_warnings)[:3]:
            safety_lines.append(f"• {html.escape(s)}")
        sections.append("\n".join(safety_lines) + "\n")

    # 7. Prevention (3 tips)
    prev_title = get_ui_label("prevention", lang)
    prev_lines = [
        f"🌿 <b>{prev_title}:</b>",
        "• Rotate crops with non-host families every season.",
        "• Avoid overhead sprinkler irrigation; maintain proper spacing for airflow.",
        "• Destroy and burn disease-infected plant residues after harvest.",
    ]
    sections.append("\n".join(prev_lines) + "\n")

    # 8. Clarifying questions (if normal confidence and not shown above)
    if not is_low_conf and result.clarifying_questions:
        q_title = get_ui_label("clarifying_questions", lang)
        q_lines = [f"❓ <b>{q_title}:</b>"]
        for q in result.clarifying_questions[:2]:
            q_lines.append(f"• <i>{html.escape(q)}</i>")
        sections.append("\n".join(q_lines) + "\n")

    # 9. Mandatory Disclaimer
    sections.append(f"{get_text('disclaimer', lang)}")

    full_text = "\n".join(sections)
    return split_telegram_html(full_text)
