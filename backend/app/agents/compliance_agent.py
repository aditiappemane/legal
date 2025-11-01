import json
import os
import google.generativeai as genai

RULES_PATH = os.path.join(os.path.dirname(__file__), '../data/compliance_rules.json')


def analyze_compliance(document_text: str, api_key: str):
    print("[compliance] Rule check started...")
    # Load rules
    with open(RULES_PATH, 'r', encoding='utf-8') as f:
        rules = json.load(f)

    detailed_flags = []
    compliant_areas = []
    risk_areas = []

    for rule in rules:
        found = any(kw.lower() in document_text.lower() for kw in rule['keywords'])
        # Optionally, you can add partial match logic here if needed
        if found:
            status = 'Compliant'
            remark = rule.get('details', 'Requirement met.')
            compliant_areas.append(rule['rule'])
            partial = False
        else:
            status = 'Missing'
            remark = rule.get('details', 'Requirement not found in document.')
            risk_areas.append(rule['rule'])
            partial = False
        flag = {
            "rule_name": rule['rule'],
            "status": status,
            "remark": remark,
            "compliant": found,
            "partial": partial
        }
        detailed_flags.append(flag)

    # Summarize with Gemini
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        summary_prompt = f"""
        You are a compliance expert. Given the following compliance check results:
        Compliant: {compliant_areas}
        Risks: {risk_areas}
        Please summarize:
        - Key compliant areas
        - Key risk areas
        - Short recommendations for improvement
        """
        resp = model.generate_content(summary_prompt)
        summary = resp.text if hasattr(resp, 'text') else str(resp)
        print("[compliance] Gemini summary generated successfully")
    except Exception as e:
        print(f"[compliance] Gemini summary failed: {e}")
        summary = "Could not generate summary. Please check Gemini API key."

    return {
        "detailed_flags": detailed_flags,
        "summary": summary
    }
