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

    import re
    for rule in rules:
        rule_text = rule.get('rule', '').lower()
        matched_keywords = [kw for kw in rule.get('keywords', []) if kw.lower() in document_text.lower()]
        found = len(matched_keywords) > 0
        status = 'Missing'
        remark = ''

        # Dynamic analysis for specific rules
        if 'board meetings' in rule_text:
            # Count number of meetings in the document (look for 'meeting' and a year)
            meetings = re.findall(r'board meeting[s]? held on [\w\s,\-]+', document_text, re.IGNORECASE)
            count = len(meetings)
            if count >= 4:
                status = 'Compliant'
                remark = f"{count} board meetings found for the year — meets quarterly requirement."
            elif count > 0:
                status = 'Partial'
                remark = f"Only {count} board meeting(s) found for the year."
            else:
                status = 'Missing'
                remark = "No board meetings found for the year."
        elif 'csr' in rule_text and '2%' in rule_text:
            # Look for CSR spend percentage
            percent_match = re.search(r'(\d+(\.\d+)?)% of profits', document_text)
            if percent_match:
                percent = float(percent_match.group(1))
                if percent >= 2.0:
                    status = 'Compliant'
                    remark = f"CSR spend is {percent}% of profits."
                else:
                    status = 'Partial'
                    remark = f"CSR spend is only {percent}% of profits."
            else:
                status = 'Missing'
                remark = "No CSR spend percentage found."
        elif 'csr policy' in rule_text or 'disclose' in rule_text:
            # Check for disclosure on website
            if re.search(r'csr (policy|activities) (disclosed|published|available) on (the )?website', document_text, re.IGNORECASE):
                status = 'Compliant'
                remark = "CSR policy and activities disclosed on website."
            else:
                status = 'Missing'
                remark = "No CSR policy disclosure found on website."
        elif 'unspent csr' in rule_text:
            # Check for transfer of unspent CSR funds
            if re.search(r'unspent csr (amount|funds) transferred', document_text, re.IGNORECASE):
                status = 'Compliant'
                remark = "Unspent CSR funds transferred as required."
            elif re.search(r'unspent csr', document_text, re.IGNORECASE):
                status = 'Partial'
                remark = "Unspent CSR mentioned but transfer not confirmed."
            else:
                status = 'Missing'
                remark = "No mention of unspent CSR funds transfer."
        elif 'kyc' in rule_text:
            # Check for KYC completion
            if re.search(r'kyc (completed|done|fulfilled)', document_text, re.IGNORECASE):
                status = 'Compliant'
                remark = "KYC completed for all directors."
            elif re.search(r'kyc pending|kyc not done|kyc incomplete', document_text, re.IGNORECASE):
                status = 'Risk'
                remark = "KYC pending or incomplete for one or more directors."
            else:
                status = 'Missing'
                remark = "No mention of KYC completion."
        else:
            # Fallback: use keyword match
            if found:
                status = 'Compliant'
                remark = f"Found keywords: {', '.join(matched_keywords)}"
            else:
                status = 'Missing'
                remark = rule.get('details', '').strip() or "No supporting text found in the document."

        # Human-friendly display status (emoji + label)
        if status == 'Compliant':
            display_status = '✅ Compliant'
        elif status == 'Partial':
            display_status = '⚠️ Partial'
        elif status == 'Risk':
            display_status = '❌ Risk'
        else:
            display_status = '⚠️ Missing'

        flag = {
            "rule_name": rule.get('rule'),
            "law_reference": rule.get('law_reference'),
            "status": status,
            "display_status": display_status,
            "remark": remark,
            "matched_keywords": matched_keywords,
            "compliant": status == 'Compliant',
            "partial": status == 'Partial'
        }
        detailed_flags.append(flag)
        if status == 'Compliant':
            compliant_areas.append(rule.get('rule'))
        else:
            risk_areas.append(rule.get('rule'))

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
