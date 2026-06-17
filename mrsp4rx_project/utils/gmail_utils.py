import html
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


SECTIONS = [
    {
        "title": "1. Contact & Identity",
        "fields": ["full_name", "email", "__phone__", "address1", "address2",
                   "pincode", "state", "city"],
    },
    {
        "title": "2. About You",
        "fields": ["__dob__", "gender", "height", "current_weight", "target_weight",
                   "profession", "profession_other", "home_support"],
    },
    {
        "title": "3. Medical & Health",
        "fields": ["conditions", "conditions_other", "medications", "supplements",
                   "specialist", "specialist_other", "specialist_when",
                   "allergies", "allergies_other", "skin_hair", "skin_hair_other",
                   "past_conditions", "past_conditions_other",
                   "hereditary", "hereditary_other", "blood_reports"],
    },
    {
        "title": "4. Menstrual & Hormonal",
        "fields": ["cycle_status", "bc_type", "cycle_length", "period_duration",
                   "pain_level", "pms", "heavy_flow"],
    },
    {
        "title": "5. Symptoms & Daily Energy",
        "fields": ["fatigue_freq", "bloating_freq", "brain_fog", "joint_pain", "energy_dip"],
    },
    {
        "title": "6. Diet & Food Preferences",
        "fields": ["diet_type", "cuisine", "cuisine_other", "foods_dislike",
                   "meal_prep", "eating_out", "beverages", "beverages_other",
                   "water_intake", "first_meal", "last_meal", "alcohol",
                   "smoking", "bowel"],
    },
    {
        "title": "7. Stress, Cravings & Eating Patterns",
        "fields": ["stress_eating", "cravings", "craving_peak", "skip_meals", "skip_meal_type"],
    },
    {
        "title": "8. Goals & Motivation",
        "fields": ["primary_goal", "change_goals", "past_diet", "plan_structure",
                   "followup", "additional_context", "success_definition",
                   "workout_bg", "activity_pref"],
    },
    {
        "title": "9. Daily Activity & Sleep",
        "fields": ["sleep_duration", "sleep_quality", "wearable"],
    },
    {
        "title": "10. Mental Well-being",
        "fields": ["mental_interest", "emotional_state", "safe_space", "overwhelmed",
                   "irritable", "mood_rating", "stress_rating", "struggles",
                   "struggles_other", "mh_focus", "mh_focus_other",
                   "life_changes", "life_changes_other"],
    },
    {
        "title": "11. Workout & Physical Activity",
        "fields": ["activity_level", "injuries", "workout_pref", "session_attendance",
                   "workout_slots", "yoga_slots", "low_energy", "body_focus"],
    },
    {
        "title": "12. Progress Photos & Closing",
        "fields": ["photo_front", "photo_back", "photo_left", "photo_right",
                   "referral_source", "referral_other"],
    },
]

FILE_FIELDS = {"blood_reports", "photo_front", "photo_back", "photo_left", "photo_right"}


OTHER_SUFFIX = "_other"

FREE_TEXT_FIELDS = {
    "full_name", "email", "phone", "address1", "address2", "city", "pincode",
    "medications", "supplements", "foods_dislike",
    "additional_context", "success_definition",
    "profession_other", "conditions_other", "specialist_other",
    "allergies_other", "skin_hair_other", "past_conditions_other",
    "hereditary_other", "cuisine_other", "beverages_other",
    "struggles_other", "mh_focus_other", "life_changes_other",
    "referral_other",
}

FIELD_LABELS = {
    "full_name": "👤 Full Name",
    "email": "✉️ Email",
    "__phone__": "📞 Phone / WhatsApp",
    "address1": "🏠 Address Line 1",
    "address2": "🏠 Address Line 2",
    "pincode": "📍 Pincode",
    "state": "🗺️ State",
    "city": "🏙️ City",

    "__dob__": "🎂 Date of Birth",
    "gender": "⚧ Gender",
    "height": "📏 Height",
    "current_weight": "⚖️ Current Weight",
    "target_weight": "🎯 Target Weight",
    "profession": "💼 Profession",
    "profession_other": "↳ Profession (specify)",
    "home_support": "🏡 Support at Home",

    "conditions": "🩺 Current Medical Conditions",
    "conditions_other": "↳ Conditions (specify)",
    "medications": "💊 Current Medications",
    "supplements": "🧪 Current Supplements",
    "specialist": "👨‍⚕️ Specialist Visited (last 2 yrs)",
    "specialist_other": "↳ Specialist (specify)",
    "specialist_when": "🗓️ Last Specialist Visit",
    "allergies": "🚫 Food Allergies / Intolerances",
    "allergies_other": "↳ Allergies (specify)",
    "skin_hair": "💆 Skin & Hair Concerns",
    "skin_hair_other": "↳ Skin & Hair (specify)",
    "past_conditions": "📋 Past Medical Conditions",
    "past_conditions_other": "↳ Past Conditions (specify)",
    "hereditary": "🧬 Hereditary / Genetic Conditions",
    "hereditary_other": "↳ Hereditary (specify)",
    "blood_reports": "🧾 Blood Test Reports",

    "cycle_status": "🩸 Menstrual Cycle Status",
    "bc_type": "💊 Hormonal Birth Control Type",
    "cycle_length": "📆 Cycle Length",
    "period_duration": "⏳ Period Duration",
    "pain_level": "😣 Pain Level During Period",
    "pms": "🌙 PMS Symptoms",
    "heavy_flow": "🔴 Clotting / Heavy Flow",

    "fatigue_freq": "🥱 Fatigue Frequency",
    "bloating_freq": "🎈 Bloating Frequency",
    "brain_fog": "🌫️ Brain Fog / Concentration",
    "joint_pain": "🦴 Joint Pain / Stiffness",
    "energy_dip": "🔋 Energy Dip Time of Day",

    "diet_type": "🍽️ Diet Type",
    "cuisine": "🍛 Cuisine Preference",
    "cuisine_other": "↳ Cuisine (specify)",
    "foods_dislike": "🚫 Foods Disliked",
    "meal_prep": "👩‍🍳 Who Prepares Meals",
    "eating_out": "🍔 Eating Out Frequency",
    "beverages": "🥤 Daily Beverages",
    "beverages_other": "↳ Beverages (specify)",
    "water_intake": "💧 Daily Water Intake",
    "first_meal": "🌅 First Meal Time",
    "last_meal": "🌙 Last Meal Time",
    "alcohol": "🍷 Alcohol",
    "smoking": "🚬 Smoking",
    "bowel": "🚽 Bowel Movements",

    "stress_eating": "😟 Eats When Stressed/Bored",
    "cravings": "🍫 Most Common Cravings",
    "craving_peak": "⏰ Craving Peak Time",
    "skip_meals": "⏭️ Skips Meals Often?",
    "skip_meal_type": "↳ Meal Most Often Skipped",

    "primary_goal": "🎯 Primary Goal",
    "change_goals": "✅ Top 3 Things to Change",
    "past_diet": "📜 Past Diet Experience",
    "plan_structure": "🗂️ Plan Structure Preference",
    "followup": "📞 Follow-up Preference",
    "additional_context": "📝 Additional Context",
    "success_definition": "🏆 What Success Looks Like (30 days)",
    "workout_bg": "🏋️ Workout Background",
    "activity_pref": "🤸 Activity Type Preference",

    "sleep_duration": "😴 Sleep Duration",
    "sleep_quality": "🌙 Sleep Quality",
    "wearable": "⌚ Wearable / Health App",

    "mental_interest": "🧠 Interested In",
    "emotional_state": "💗 Current Emotional Well-being",
    "safe_space": "🗣️ Wants a Safe Space to Talk",
    "overwhelmed": "😮‍💨 Feels Overwhelmed Lately",
    "irritable": "😤 Feels Irritable Easily",
    "mood_rating": "📊 Mood Rating (past week)",
    "stress_rating": "📊 Stress Rating (past week)",
    "struggles": "🆘 Areas Currently Struggling With",
    "struggles_other": "↳ Struggles (specify)",
    "mh_focus": "🎯 Mental Health Session Focus",
    "mh_focus_other": "↳ Focus (specify)",
    "life_changes": "🔄 Major Life Changes (past year)",
    "life_changes_other": "↳ Life Changes (specify)",

    "activity_level": "🏃 Current Activity Level",
    "injuries": "🩹 Injuries / Physical Limitations",
    "workout_pref": "🏋️ Preference: Yoga / Workout",
    "session_attendance": "📅 Will Attend Sessions Regularly?",
    "workout_slots": "🕒 Preferred Workout Time Slots",
    "yoga_slots": "🧘 Preferred Yoga Time Slots",
    "low_energy": "🔋 Low Energy / Lack of Motivation",
    "body_focus": "🎯 Body Area to Focus On",

    "photo_front": "📸 Front View Photo",
    "photo_back": "📸 Back View Photo",
    "photo_left": "📸 Left Side Photo",
    "photo_right": "📸 Right Side Photo",
    "referral_source": "📢 How They Heard About Femly",
    "referral_other": "↳ Referral (specify)",
}

VALUE_OVERRIDES = {
    "na": "N/A",
    "high_bp": "High BP",
    "low_bp": "Low BP",
    "gerd": "GERD / Acidity",
    "iud": "IUD",
    "heart": "Heart Disease",
    "chronic": "Chronic Illness",
    "skipped": "Skipped / Absent",
    "hormonal_bc": "On Hormonal BC",
    "post_menopausal": "Post-menopausal",
    "under21": "Under 21 days",
    "21-35": "21\u201335 days",
    "over35": "Over 35 days",
    "1-3": "1\u20133 days",
    "4-5": "4\u20135 days",
    "6-7": "6\u20137 days",
    "7plus": "7+ days",
    "few_week": "A few times a week",
    "non_veg": "Non-Vegetarian",
    "oily": "Oily / Fried",
    "carbs": "Carbs / Bread",
    "chai": "Chai / Coffee",
    "post_dinner": "Post-dinner",
    "no_pattern": "No pattern",
    "belly_fat": "Lose Belly Fat",
    "old_clothes": "Fit Into Old Clothes",
    "hair_skin": "Stronger Hair & Skin",
    "health_condition": "Manage a Health Condition",
    "macro": "Macro-based",
    "micro": "Micro-nutrient-based",
    "option": "Option-based",
    "themed": "Themed Diet",
    "fixed": "Fixed Plan",
    "biweekly": "Bi-weekly",
    "not_done": "Open to start",
    "not_consistent": "Doing, not consistent",
    "regular_gym": "Regular at gym",
    "cant_do": "Can't do at all",
    "mfp": "MyFitnessPal",
    "samsung": "Samsung Health",
    "individual": "1-on-1 Sessions (45 min)",
    "group": "Group Workshops (60 min)",
    "work_life": "Work-life Balance",
    "already_gym": "Already doing gym",
    "prefer_not": "Prefer not to say",
    "youtube": "YouTube",
}

FIELD_VALUE_MAPS = {
    "pain_level": {"1": "1 \u2013 None", "2": "2 \u2013 Mild", "3": "3 \u2013 Moderate",
                   "4": "4 \u2013 Severe", "5": "5 \u2013 Debilitating"},
    "mood_rating": {"1": "1 \u2013 Very low", "2": "2 \u2013 Low", "3": "3 \u2013 Neutral",
                    "4": "4 \u2013 Good", "5": "5 \u2013 Very good"},
    "stress_rating": {"1": "1 \u2013 Very low", "2": "2 \u2013 Mild", "3": "3 \u2013 Moderate",
                       "4": "4 \u2013 High", "5": "5 \u2013 Very high"},
    "emotional_state": {"1": "\U0001F614 Struggling a lot", "2": "\U0001F61F Struggling a little",
                         "3": "\U0001F610 Managing okay", "4": "\U0001F642 Doing well",
                         "5": "\U0001F60A Thriving"},
    "primary_goal": {
        "pcos": "PCOS Management",
        "hormonal": "Hormonal Balance",
        "energy": "Energy Boost",
        "sleep": "Better Sleep",
        "postpartum": "Postpartum Recovery",
    },
    "conditions": {"pcos": "PCOS/PCOD", "hormonal": "Hormonal Imbalance"},
    "life_changes": {"relationship": "Relationship change", "postpartum": "Postpartum"},
    "struggles": {"relationship": "Relationship issues"},
    "injuries": {"none": "No limitations", "yes": "Yes, I have some"},
    "followup": {"daily": "Daily Check-ins"},
    "home_support": {
        "yes": "Yes, I have support at home",
        "no": "No, I don't have support at home",
    },
}

UNIT_SUFFIX = {
    "current_weight": " kg",
    "target_weight": " kg",
    "water_intake": " glasses",
}

DIGIT_AMPM_RE = re.compile(r"(\d{1,2})\s*(am|pm)\b", re.IGNORECASE)


def _humanize_token(field_name, token):
    """Turn one raw value (for one field) into a nice display string."""
    token = str(token).strip()
    if not token:
        return ""

    if field_name in FREE_TEXT_FIELDS:
        suffix = UNIT_SUFFIX.get(field_name, "")
        return token + suffix if suffix else token

    field_map = FIELD_VALUE_MAPS.get(field_name)
    if field_map and token.lower() in field_map:
        return field_map[token.lower()]

    key = token.lower()
    if key in VALUE_OVERRIDES:
        return VALUE_OVERRIDES[key]

    token = DIGIT_AMPM_RE.sub(lambda m: f"{m.group(1)} {m.group(2).upper()}", token)

    if "_" in token:
        token = " ".join(w[:1].upper() + w[1:] if w else w for w in token.split("_"))
    elif token.islower():
        token = token[:1].upper() + token[1:]

    suffix = UNIT_SUFFIX.get(field_name, "")
    return token + suffix if suffix else token


def _humanize_value(field_name, raw_value):
    """raw_value can be a string or a list of strings (checkbox groups)."""
    if raw_value is None:
        return ""
    if isinstance(raw_value, (list, tuple)):
        parts = [_humanize_token(field_name, v) for v in raw_value if str(v).strip()]
        return ", ".join(p for p in parts if p)
    return _humanize_token(field_name, raw_value)


def _label_for(field_name):
    return FIELD_LABELS.get(field_name, field_name.replace("_", " ").title())


def _render_file_field(field_name, links):
    """links: list of {'filename': str, 'url': str}. Returns inline HTML text."""
    if not links:
        return ""
    anchors = []
    for i, item in enumerate(links, start=1):
        text = item["filename"] if len(links) == 1 else f"File {i}"
        anchors.append(f'<a href="{html.escape(item["url"])}">{html.escape(text)}</a>')
    return ", ".join(anchors)


def build_section_blocks(data, files, ref_id, submitted_at):
    """
    Returns a list of section text blocks (each already HTML-formatted
    and ready to be concatenated / chunked). The first block contains
    the header (name, reference id, timestamp).
    """
    # Synthetic combined fields
    enriched = dict(data)
    dob_parts = [data.get("dob_date", ""), data.get("dob_month", ""), data.get("dob_year", "")]
    dob_text = " ".join(p for p in dob_parts if p)
    enriched["__dob__"] = dob_text

    phone_parts = [data.get("phone_country", ""), data.get("phone", "")]
    enriched["__phone__"] = " ".join(p for p in phone_parts if p)

    blocks = []

    header = (
        "🌸 <b>New Eite diet care - MCM Health Profile Submitted to - Deeksha Singh</b>\n"
        f"🕒 <i>{html.escape(submitted_at)}</i>\n"
        f"🆔 Reference ID: <code>{html.escape(ref_id)}</code>"
    )
    blocks.append(header)

    for section in SECTIONS:
        lines = []
        for field_name in section["fields"]:
            if field_name in FILE_FIELDS:
                links = files.get(field_name) or []
                rendered = _render_file_field(field_name, links)
                if not rendered:
                    continue
                label = _label_for(field_name)
                lines.append(f"\u2022 <b>{html.escape(label)}:</b> {rendered}")
                continue

            raw = enriched.get(field_name)
            display = _humanize_value(field_name, raw)
            if not display:
                continue

            label = _label_for(field_name)
            if field_name.endswith(OTHER_SUFFIX):
                lines.append(f"   <i>{html.escape(label)}: {html.escape(display)}</i>")
            else:
                lines.append(f"\u2022 <b>{html.escape(label)}:</b> {html.escape(display)}")

        if not lines:
            continue

        block = f"<b>\u2500\u2500\u2500 {html.escape(section['title'])} \u2500\u2500\u2500</b>\n" + "\n".join(lines)
        blocks.append(block)

    return blocks


def build_email_html(data, files, ref_id, submitted_at):
    blocks = build_section_blocks(
        data=data,
        files=files,
        ref_id=ref_id,
        submitted_at=submitted_at
    )
    html_body = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
    </head>
    <body style="
        font-family: Arial, Helvetica, sans-serif;
        background:#f5f7fa;
        padding:20px;
        margin:0;
    ">
    """
    for block in blocks:
        html_body += f"""
        <div style="
            background:#ffffff;
            border:1px solid #dddddd;
            border-radius:10px;
            padding:18px;
            margin-bottom:15px;
            line-height:1.8;
            box-shadow:0 1px 3px rgba(0,0,0,0.08);
        ">
            {block.replace(chr(10), '<br>')}
        </div>
        """
    html_body += """
    </body>
    </html>
    """
    return html_body

def send_consultation_email(
    smtp_email,
    smtp_password,
    receiver_email,
    data,
    files,
    ref_id,
    submitted_at
):
    html_content = build_email_html(
        data=data,
        files=files,
        ref_id=ref_id,
        submitted_at=submitted_at
    )
    subject = (
        f"New Femly Health Consultation | "
        f"{data.get('full_name', 'Unknown User')}"
    )
    try:
        message = MIMEMultipart("alternative")

        message["From"] = smtp_email
        message["To"] = receiver_email
        message["Subject"] = subject

        html_part = MIMEText(
            html_content,
            "html",
            "utf-8"
        )
        message.attach(html_part)
        with smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=30
        ) as server:
            server.ehlo()

            server.starttls()

            server.ehlo()

            server.login(
                smtp_email,
                smtp_password
            )
            server.sendmail(
                smtp_email,
                receiver_email,
                message.as_string()
            )
        return (
            True,
            "Email sent successfully"
        )

    except Exception as e:

        return (
            False,
            str(e)
        )

