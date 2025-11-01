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

    return (
        <Container component="main" maxWidth="sm">
            <Box sx={{ marginTop: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <Paper elevation={3} sx={{ padding: 4, width: '100%' }}>
                    <Typography component="h1" variant="h5" align="center">
                        Document Chatbot
                    </Typography>
                    <Box className="chat-box" sx={{ 
                            mt: 3, 
                            mb: 3, 
                            maxHeight: 400, 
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
                    <Button
                        variant="outlined"
                        color="secondary"
                        fullWidth
                        sx={{ mt: 2, mb: 2 }}
                        onClick={handleComplianceCheck}
                        disabled={complianceLoading}
                    >
                        {complianceLoading ? 'Checking Compliance...' : 'Run Compliance Check'}
                    </Button>
                    {complianceError && (
                        <Typography sx={{ mt: 2 }} color="error">
                            {complianceError}
                        </Typography>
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
                                                let statusIcon, statusText, statusColor;
                                                // Normalize status from backend
                                                let status = (flag.status || '').toLowerCase();
                                                if (status === 'compliant') {
                                                    statusIcon = <CheckCircleIcon sx={{ color: 'green', verticalAlign: 'middle', mr: 1 }} />;
                                                    statusText = 'Compliant';
                                                    statusColor = 'green';
                                                } else if (status === 'partial' || status === 'partially compliant') {
                                                    statusIcon = <WarningAmberIcon sx={{ color: '#fbc02d', verticalAlign: 'middle', mr: 1 }} />;
                                                    statusText = 'Partial';
                                                    statusColor = '#fbc02d';
                                                } else if (status === 'risk' || status === 'at risk' || status === 'non-compliant') {
                                                    statusIcon = <span style={{ color: 'red', fontSize: 20, marginRight: 8 }}>❌</span>;
                                                    statusText = 'Risk';
                                                    statusColor = 'red';
                                                } else {
                                                    statusIcon = <WarningAmberIcon sx={{ color: '#fbc02d', verticalAlign: 'middle', mr: 1 }} />;
                                                    statusText = 'Missing';
                                                    statusColor = '#fbc02d';
                                                }
                                                return (
                                                    <Box component="tr" key={idx} sx={{ borderBottom: '1px solid #f0f0f0' }}>
                                                        <Box component="td" sx={{ py: 1, pr: 2 }}>{ruleName}</Box>
                                                        <Box component="td" sx={{ py: 1, pr: 2, color: statusColor }}>
                                                            {statusIcon}{statusText}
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
