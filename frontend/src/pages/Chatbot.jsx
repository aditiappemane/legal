import { useState } from 'react';
import api from '../services/api';
import { useParams } from 'react-router-dom';
import { Box, Button, Typography, Container, Paper, TextField } from '@mui/material';

const Chatbot = () => {
    const [question, setQuestion] = useState("");
    const [chatHistory, setChatHistory] = useState([]); // [{role: 'user'|'bot', text: string}]
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const { docId } = useParams();

    const handleAsk = async (e) => {
        e.preventDefault();
        if (!question.trim()) return;
        setLoading(true);
        setError(null);
        // Add user question to chat history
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

    return (
        <Container component="main" maxWidth="sm">
            <Box sx={{ marginTop: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <Paper elevation={3} sx={{ padding: 4, width: '100%' }}>
                    <Typography component="h1" variant="h5" align="center">
                        Document Chatbot
                    </Typography>
                    <Box sx={{ mt: 2, mb: 2, maxHeight: 350, overflowY: 'auto', background: '#f9f9f9', borderRadius: 2, p: 2 }}>
                        {chatHistory.length === 0 && (
                            <Typography align="center" color="textSecondary">Start chatting about your document!</Typography>
                        )}
                        {chatHistory.map((msg, idx) => (
                            <Box key={idx} sx={{ mb: 2, textAlign: msg.role === 'user' ? 'right' : 'left' }}>
                                <Typography variant="body2" color={msg.role === 'user' ? 'primary' : 'secondary'}>
                                    <strong>{msg.role === 'user' ? 'You' : 'Bot'}:</strong> {msg.text}
                                </Typography>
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
