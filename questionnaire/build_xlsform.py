"""
Builds the MCH (Maternal and Child Health) XLSForm questionnaire.
Compatible with KoboToolbox, ODK Collect, and SurveyCTO (XLSForm standard).
Output: mch_questionnaire.xlsx
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

wb = Workbook()
HEADER_FILL = PatternFill("solid", start_color="1D9E75")
HEADER_FONT = Font(bold=True, color="FFFFFF")
GROUP_FILL = PatternFill("solid", start_color="E1F5EE")

def style_header(ws, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")

def autosize(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

# ---------------------------------------------------------------- survey ---
ws = wb.active
ws.title = "survey"
headers = ["type", "name", "label::English", "label::Bangla", "hint::English",
           "required", "relevant", "constraint", "constraint_message", "calculation", "appearance"]
ws.append(headers)
style_header(ws, len(headers))

rows = [
    ("start", "start", "", "", "", "", "", "", "", "", ""),
    ("end", "end", "", "", "", "", "", "", "", "", ""),
    ("today", "today", "", "", "", "", "", "", "", "", ""),

    ("begin_group", "grp_identification", "Identification", "পরিচিতি তথ্য", "", "", "", "", "", "", ""),
    ("text", "enumerator_id", "Enumerator ID", "তথ্য সংগ্রাহকের আইডি", "Your assigned ID code", "yes", "", "", "", "", ""),
    ("select_one cluster_list", "cluster_id", "Cluster / village", "ক্লাস্টার / গ্রাম", "", "yes", "", "", "", "", ""),
    ("text", "household_id", "Household ID", "পরিবারের আইডি", "Unique HH code on the roster", "yes", "", "", "", "", ""),
    ("geopoint", "gps_location", "GPS location", "জিপিএস স্থানাঙ্ক", "Capture at the household entrance", "yes", "", "", "", "", ""),
    ("date", "interview_date", "Date of interview", "সাক্ষাৎকারের তারিখ", "", "yes", "", ". <= today()", "Date cannot be in the future", "", ""),
    ("end_group", "", "", "", "", "", "", "", "", "", ""),

    ("begin_group", "grp_mother", "Mother / respondent information", "মাতার তথ্য", "", "", "", "", "", "", ""),
    ("text", "mother_name", "Mother's name", "মাতার নাম", "", "yes", "", "", "", "", ""),
    ("integer", "mother_age", "Mother's age (years)", "মাতার বয়স (বছর)", "", "yes", "", ". >= 13 and . <= 49", "Age must be between 13 and 49", "", ""),
    ("select_one consent_options", "consent", "Consent obtained?", "সম্মতি নেওয়া হয়েছে কি?", "", "yes", "", "", "", "", ""),
    ("select_one education_level", "mother_education", "Mother's highest education level", "মাতার শিক্ষাগত যোগ্যতা", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("select_one yes_no", "anc_attended", "Attended ANC visit during this pregnancy?", "এই গর্ভাবস্থায় এএনসি ভিজিট করেছেন কি?", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("integer", "anc_visits_count", "Number of ANC visits", "এএনসি ভিজিটের সংখ্যা", "", "yes", "${anc_attended}='yes'", ". >= 0 and . <= 20", "Enter a realistic number of visits", "", ""),
    ("end_group", "", "", "", "", "", "", "", "", "", ""),

    ("begin_group", "grp_child", "Child information", "শিশুর তথ্য", "", "", "", "", "", "", ""),
    ("text", "child_name", "Child's name", "শিশুর নাম", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("select_one sex", "child_sex", "Child's sex", "শিশুর লিঙ্গ", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("date", "child_dob", "Child's date of birth", "শিশুর জন্ম তারিখ", "", "yes", "${consent}='yes'", ". <= today()", "Date of birth cannot be in the future", "", ""),
    ("decimal", "birth_weight_kg", "Birth weight (kg)", "জন্মকালীন ওজন (কেজি)", "From health card if available", "no", "${consent}='yes'", ". >= 0.5 and . <= 6", "Enter a plausible weight (0.5-6 kg)", "", ""),
    ("select_one yes_no", "breastfed_within_1hr", "Breastfed within 1 hour of birth?", "জন্মের ১ ঘণ্টার মধ্যে বুকের দুধ দেওয়া হয়েছিল কি?", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("select_one yes_no", "exclusive_bf_6mo", "Exclusively breastfed for first 6 months?", "প্রথম ৬ মাস শুধুমাত্র বুকের দুধ?", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("select_one vaccination_status", "vaccination_status", "Vaccination status (per EPI card)", "টিকাদানের অবস্থা (ইপিআই কার্ড অনুযায়ী)", "", "yes", "${consent}='yes'", "", "", "", ""),
    ("decimal", "muac_cm", "MUAC (cm), if child 6-59 months", "এমইউএসি (সেমি)", "Mid-upper arm circumference", "no", "${consent}='yes'", ". >= 5 and . <= 25", "Enter a plausible MUAC value", "", ""),
    ("end_group", "", "", "", "", "", "", "", "", "", ""),

    ("begin_group", "grp_household", "Household characteristics", "পরিবারের তথ্য", "", "", "", "", "", "", ""),
    ("integer", "household_size", "Total household members", "পরিবারের সদস্য সংখ্যা", "", "yes", "", ". >= 1 and . <= 25", "Enter a realistic household size", "", ""),
    ("select_one water_source", "drinking_water_source", "Main drinking water source", "পানীয় জলের উৎস", "", "yes", "", "", "", "", ""),
    ("select_one sanitation_type", "sanitation_facility", "Sanitation facility type", "স্যানিটেশন সুবিধার ধরন", "", "yes", "", "", "", "", ""),
    ("select_one wealth_proxy", "house_roof_material", "Roof material (wealth proxy)", "ঘরের ছাদের উপকরণ", "", "no", "", "", "", "", ""),
    ("end_group", "", "", "", "", "", "", "", "", "", ""),

    ("begin_group", "grp_qc", "Interview quality / QC metadata", "মান যাচাই তথ্য", "", "", "", "", "", "", ""),
    ("select_one yes_no", "respondent_present_full", "Was respondent present for the full interview?", "সম্পূর্ণ সাক্ষাৎকারে উত্তরদাতা উপস্থিত ছিলেন কি?", "", "yes", "", "", "", "", ""),
    ("note", "note_supervisor", "For supervisor use only", "শুধুমাত্র সুপারভাইজারের জন্য", "", "", "", "", "", "", ""),
    ("end_group", "", "", "", "", "", "", "", "", "", ""),
]
for r in rows:
    ws.append(r)
autosize(ws, [16, 20, 30, 30, 28, 9, 22, 22, 26, 16, 14])

# ---------------------------------------------------------------- choices --
ws2 = wb.create_sheet("choices")
headers2 = ["list_name", "name", "label::English", "label::Bangla"]
ws2.append(headers2)
style_header(ws2, len(headers2))

choice_rows = [
    ("yes_no", "yes", "Yes", "হ্যাঁ"),
    ("yes_no", "no", "No", "না"),
    ("consent_options", "yes", "Consent given", "সম্মতি প্রদান করেছেন"),
    ("consent_options", "no", "Consent refused", "সম্মতি প্রদান করেননি"),
    ("sex", "male", "Male", "ছেলে"),
    ("sex", "female", "Female", "মেয়ে"),
    ("education_level", "none", "No formal education", "প্রাতিষ্ঠানিক শিক্ষা নেই"),
    ("education_level", "primary", "Primary", "প্রাথমিক"),
    ("education_level", "secondary", "Secondary", "মাধ্যমিক"),
    ("education_level", "higher_secondary", "Higher secondary", "উচ্চ মাধ্যমিক"),
    ("education_level", "tertiary", "Tertiary / above", "স্নাতক বা তদূর্ধ্ব"),
    ("vaccination_status", "fully", "Fully vaccinated for age", "বয়স অনুযায়ী সম্পূর্ণ টিকাপ্রাপ্ত"),
    ("vaccination_status", "partial", "Partially vaccinated", "আংশিক টিকাপ্রাপ্ত"),
    ("vaccination_status", "none", "Not vaccinated", "টিকাপ্রাপ্ত নয়"),
    ("vaccination_status", "unknown", "Unknown / no card", "অজানা / কার্ড নেই"),
    ("water_source", "piped", "Piped water", "পাইপলাইনের পানি"),
    ("water_source", "tubewell", "Tubewell", "নলকূপ"),
    ("water_source", "pond_river", "Pond / river", "পুকুর / নদী"),
    ("water_source", "other", "Other", "অন্যান্য"),
    ("sanitation_type", "improved", "Improved latrine", "উন্নত ল্যাট্রিন"),
    ("sanitation_type", "unimproved", "Unimproved latrine", "অনুন্নত ল্যাট্রিন"),
    ("sanitation_type", "open", "Open defecation", "খোলা স্থানে মলত্যাগ"),
    ("wealth_proxy", "tin", "Tin / corrugated sheet", "টিনের চাল"),
    ("wealth_proxy", "concrete", "Concrete / RCC", "কংক্রিট / আরসিসি"),
    ("wealth_proxy", "straw_mud", "Straw / mud", "খড় / মাটি"),
]
for r in choice_rows:
    ws2.append(r)
autosize(ws2, [20, 16, 30, 30])

# add cluster_list separately (10 sample clusters)
for i in range(1, 11):
    ws2.append(("cluster_list", f"cluster_{i:02d}", f"Cluster {i:02d}", f"ক্লাস্টার {i:02d}"))

# ---------------------------------------------------------------- settings -
ws3 = wb.create_sheet("settings")
ws3.append(["form_title", "form_id", "version", "default_language", "instance_name"])
style_header(ws3, 5)
ws3.append(["MCH Household Survey", "mch_household_survey", "2026062401", "English", "${household_id}"])
autosize(ws3, [24, 24, 14, 18, 18])

wb.save("/home/claude/mch-data-pipeline/questionnaire/mch_questionnaire.xlsx")
print("XLSForm saved.")
