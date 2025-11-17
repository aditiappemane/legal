import google.generativeai as genai
import os

def analyze_document_summary(document_text: str, api_key: str):
    """
    Analyzes a legal document and produces a structured executive summary using Gemini.
    """
    print("[summary] Document analysis started...")
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        summary_prompt = f"""
        You are a Legal Audit AI Assistant. Analyze this document and provide a structured summary:

        Document Text:
        {document_text}

        Please provide a structured analysis in this exact format:

        1️⃣ Executive Summary
        Provide a concise overview covering:
        - Document purpose
        - Key parties involved
        - Scope of agreement
        - Duration/timeline

        2️⃣ Key Clauses
        Analyze and summarize these major clauses:
        - Duration and renewal terms
        - Payment terms and financial obligations
        - Confidentiality requirements
        - Termination conditions
        - Indemnity and liability provisions
        - Dispute resolution and governing law

        3️⃣ Risks or Missing Clauses
        List any:
        - Potential legal risks identified
        - Standard clauses that appear to be missing
        - Ambiguous or unclear terms

        4️⃣ Recommendations
        Provide:
        - Suggested improvements
        - Areas needing legal review
        - Next steps for stakeholders

        Use plain business English. Be concise but thorough.
        """
        
        resp = model.generate_content(summary_prompt)
        summary = resp.text if hasattr(resp, 'text') else str(resp)
        print("[summary] Generated successfully")
        
        # Format the response into sections
        sections = summary.split('\n\n')
        formatted_response = {
            "executive_summary": sections[0] if len(sections) > 0 else "Error processing executive summary",
            "key_clauses": sections[1] if len(sections) > 1 else "Error processing key clauses",
            "risks": sections[2] if len(sections) > 2 else "Error processing risks",
            "recommendations": sections[3] if len(sections) > 3 else "Error processing recommendations"
        }
        
        return formatted_response

    except Exception as e:
        print(f"[summary] Error generating summary: {e}")
        return {
            "executive_summary": "Error generating summary",
            "key_clauses": "Summary generation failed",
            "risks": "Please check the API key and try again",
            "recommendations": str(e)
        }