import { useState } from 'react';
import api from '../services/api';
import { useParams } from 'react-router-dom';
import { Box, Button, Typography, Container, Paper, TextField } from '@mui/material';


import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';

const Chatbot = () => {
    const [question, setQuestion] = useState("");
    const [chatHistory, setChatHistory] = useState([]); // [{role: 'user'|'bot', text: string}]
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const { docId } = useParams();
    const [complianceLoading, setComplianceLoading] = useState(false);
    const [complianceResult, setComplianceResult] = useState(null);
    const [complianceError, setComplianceError] = useState(null);
    const [summaryLoading, setSummaryLoading] = useState(false);
    const [summaryResult, setSummaryResult] = useState(null);
    const [summaryError, setSummaryError] = useState(null);

    const handleAsk = async (e) => {
        e.preventDefault();
        if (!question.trim()) return;
        setLoading(true);
        setError(null);
        setChatHistory(prev => [...prev, { role: 'user', text: question }]);
        try {
            const response = await api.post('/queries/ask', { query: question, document_ids: [docId] });
            setChatHistory(prev => [...prev, { role: 'bot', text: response.data.answer }]);
            setQuestion("");
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to get answer');
        } finally {
            setLoading(false);
        }
    };

    const handleComplianceCheck = async () => {
        setComplianceLoading(true);
        setComplianceError(null);
        setComplianceResult(null);
        try {
            const response = await api.post(`/queries/compliance-check?document_id=${docId}`);
            setComplianceResult(response.data);
        } catch (err) {
            setComplianceError(err.response?.data?.detail || 'Compliance check failed');
        } finally {
            setComplianceLoading(false);
        }
    };

    const handleGenerateSummary = async () => {
        setSummaryLoading(true);
        setSummaryError(null);
        setSummaryResult(null);
        try {
            const response = await api.post(`/queries/document-summary?document_id=${docId}`);
            setSummaryResult(response.data);
        } catch (err) {
            setSummaryError(err.response?.data?.detail || 'Summary generation failed');
        } finally {
            setSummaryLoading(false);
        }
    };

    return (
        <Container component="main" maxWidth="lg">
            <Box sx={{ marginTop: 6, display: 'flex', flexDirection: 'column', alignItems: 'center', width: '100%', maxWidth: '1100px', margin: '0 auto' }}>
                <Paper elevation={3} sx={{ padding: 5, width: '100%' }}>
                    <Typography component="h1" variant="h5" align="center">
                        Document Chatbot
                    </Typography>
                    <Box className="chat-box" sx={{ 
                            mt: 3, 
                            mb: 3, 
                            maxHeight: 600, 
                            overflowY: 'auto', 
                            backgroundColor: 'rgba(0, 0, 0, 0.02)', 
                            borderRadius: 2, 
                            p: 3,
                            boxShadow: 'inset 0 2px 4px rgba(0, 0, 0, 0.06)'
                        }}>
                        {chatHistory.length === 0 && (
                            <Box sx={{ 
                                display: 'flex', 
                                flexDirection: 'column', 
                                alignItems: 'center', 
                                gap: 2, 
                                py: 4 
                            }}>
                                <Typography variant="h6" color="textSecondary" sx={{ fontWeight: 500 }}>
                                    Welcome to Legal Document Chat
                                </Typography>
                                <Typography align="center" color="textSecondary">
                                    Ask questions about your document and get detailed answers!
                                </Typography>
                            </Box>
                        )}
                        {chatHistory.map((msg, idx) => (
                            <Box key={idx} sx={{ 
                                mb: 2,
                                display: 'flex',
                                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start'
                            }}>
                                <Box sx={{
                                    maxWidth: '80%',
                                    backgroundColor: msg.role === 'user' ? 'primary.main' : 'background.paper',
                                    color: msg.role === 'user' ? 'white' : 'text.primary',
                                    p: 2,
                                    borderRadius: 2,
                                    boxShadow: 1,
                                }}>
                                    <Typography variant="body1">
                                        {msg.text}
                                    </Typography>
                                </Box>
                            </Box>
                        ))}
                    </Box>
                    <Box component="form" onSubmit={handleAsk} sx={{ mt: 2 }}>
                        <TextField
                            label="Ask a question about your document"
                            fullWidth
                            required
                            value={question}
                            onChange={e => setQuestion(e.target.value)}
                            sx={{ mb: 2 }}
                        />
                        <Button
                            type="submit"
                            variant="contained"
                            fullWidth
                            disabled={loading}
                        >
                            {loading ? 'Thinking...' : 'Ask'}
                        </Button>
                    </Box>
                    <Box sx={{ display: 'flex', gap: 2, mt: 2, mb: 2 }}>
                        <Button
                            variant="outlined"
                            color="secondary"
                            fullWidth
                            onClick={handleComplianceCheck}
                            disabled={complianceLoading}
                        >
                            {complianceLoading ? 'Checking Compliance...' : 'Run Compliance Check'}
                        </Button>
                        <Button
                            variant="outlined"
                            color="info"
                            fullWidth
                            onClick={handleGenerateSummary}
                            disabled={summaryLoading}
                        >
                            {summaryLoading ? 'Generating Summary...' : 'Generate Summary'}
                        </Button>
                    </Box>
                    {complianceError && (
                        <Typography sx={{ mt: 2 }} color="error">
                            {complianceError}
                        </Typography>
                    )}
                    {summaryResult && (
                        <Box sx={{ mt: 3, p: 2, border: '1px solid #eee', borderRadius: 2, background: '#fafafa' }}>
                            <Typography variant="h6" sx={{ mb: 2 }}>
                                Document Summary
                            </Typography>
                            
                            <Box sx={{ mb: 3 }}>
                                <Typography variant="subtitle1" sx={{ fontWeight: 500, mb: 1 }}>
                                    1️⃣ Executive Summary
                                </Typography>
                                <Typography variant="body2" sx={{ whiteSpace: 'pre-line' }}>
                                    {summaryResult.executive_summary}
                                </Typography>
                            </Box>
                            
                            <Box sx={{ mb: 3 }}>
                                <Typography variant="subtitle1" sx={{ fontWeight: 500, mb: 1 }}>
                                    2️⃣ Key Clauses
                                </Typography>
                                <Typography variant="body2" sx={{ whiteSpace: 'pre-line' }}>
                                    {summaryResult.key_clauses}
                                </Typography>
                            </Box>
                            
                            <Box sx={{ mb: 3 }}>
                                <Typography variant="subtitle1" sx={{ fontWeight: 500, mb: 1 }}>
                                    3️⃣ Risks or Missing Clauses
                                </Typography>
                                <Typography variant="body2" sx={{ whiteSpace: 'pre-line' }}>
                                    {summaryResult.risks}
                                </Typography>
                            </Box>
                            
                            <Box sx={{ mb: 1 }}>
                                <Typography variant="subtitle1" sx={{ fontWeight: 500, mb: 1 }}>
                                    4️⃣ Recommendations
                                </Typography>
                                <Typography variant="body2" sx={{ whiteSpace: 'pre-line' }}>
                                    {summaryResult.recommendations}
                                </Typography>
                            </Box>
                        </Box>
                    )}
                    
                    {complianceResult && (
                        <Box sx={{ mt: 3, p: 2, border: '1px solid #eee', borderRadius: 2, background: '#fafafa' }}>
                            <Typography variant="h6" sx={{ mb: 1 }}>
                                Compliance Check Results
                            </Typography>
                            {complianceResult.detailed_flags && complianceResult.detailed_flags.length > 0 && (
                                <Box sx={{ mb: 2 }}>
                                    <Box component="table" sx={{ width: '100%', borderCollapse: 'collapse', background: 'white', mb: 2 }}>
                                        <Box component="thead">
                                            <Box component="tr">
                                                <Box component="th" sx={{ textAlign: 'left', borderBottom: '1px solid #ddd', py: 1, pr: 2 }}>Check</Box>
                                                <Box component="th" sx={{ textAlign: 'left', borderBottom: '1px solid #ddd', py: 1, pr: 2 }}>Status</Box>
                                                <Box component="th" sx={{ textAlign: 'left', borderBottom: '1px solid #ddd', py: 1 }}>Remark</Box>
                                            </Box>
                                        </Box>
                                        <Box component="tbody">
                                            {complianceResult.detailed_flags.map((flag, idx) => {
                                                const ruleName = flag.rule_name && flag.rule_name.trim() ? flag.rule_name : `Rule ${idx + 1}`;
                                                // Prefer backend-provided display_status (emoji + label) when available
                                                const display = flag.display_status || (flag.status ? `${flag.status}` : 'Missing');
                                                let color = '#fbc02d';
                                                if (display.includes('✅') || display.toLowerCase().includes('compliant')) color = 'green';
                                                if (display.includes('❌') || display.toLowerCase().includes('risk')) color = 'red';

                                                return (
                                                    <Box component="tr" key={idx} sx={{ borderBottom: '1px solid #f0f0f0' }}>
                                                        <Box component="td" sx={{ py: 1, pr: 2 }}>{ruleName}</Box>
                                                        <Box component="td" sx={{ py: 1, pr: 2, color: color }}>
                                                            <Typography component="span">{display}</Typography>
                                                        </Box>
                                                        <Box component="td" sx={{ py: 1 }}>{flag.remark || ''}</Box>
                                                    </Box>
                                                );
                                            })}
                                        </Box>
                                    </Box>
                                </Box>
                            )}
                            {complianceResult.summary && (
                                <Box sx={{ mt: 2 }}>
                                    <Typography variant="subtitle1" sx={{ fontWeight: 500 }}>
                                        Gemini Summary
                                    </Typography>
                                    <Typography variant="body2" sx={{ whiteSpace: 'pre-line' }}>
                                        {complianceResult.summary}
                                    </Typography>
                                </Box>
                            )}
                        </Box>
                    )}
                    {error && (
                        <Typography sx={{ mt: 3 }} color="error">
                            {error}
                        </Typography>
                    )}
                </Paper>
            </Box>
        </Container>
    );
};

export default Chatbot;
