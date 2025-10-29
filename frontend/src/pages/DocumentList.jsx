
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Box, Button, Typography, Container, Paper, List, ListItem, ListItemText, CircularProgress } from '@mui/material';
import api from '../services/api';

const DocumentList = () => {
    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchDocuments = async () => {
            setLoading(true);
            setError(null);
            try {
                const response = await api.get('/documents/list');
                setDocuments(response.data);
            } catch (err) {
                setError(err.response?.data?.detail || 'Failed to fetch documents');
            } finally {
                setLoading(false);
            }
        };
        fetchDocuments();
    }, []);

    const handleAsk = (docId) => {
        navigate(`/chatbot/${docId}`);
    };

    return (
        <Container component="main" maxWidth="sm">
            <Box sx={{ marginTop: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <Paper elevation={3} sx={{ padding: 4, width: '100%' }}>
                    <Typography component="h1" variant="h5" align="center" sx={{ mb: 2 }}>
                        Your Documents
                    </Typography>
                    {loading ? (
                        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 2 }}>
                            <CircularProgress />
                        </Box>
                    ) : error ? (
                        <Typography color="error" align="center">{error}</Typography>
                    ) : (
                        <List>
                            {documents.length === 0 ? (
                                <Typography align="center">No documents found.</Typography>
                            ) : (
                                documents.map(doc => (
                                    <ListItem key={doc.id} divider>
                                        <ListItemText
                                            primary={doc.title}
                                            secondary={`Type: ${doc.document_type} | Uploaded: ${new Date(doc.created_at).toLocaleString()}`}
                                        />
                                        <Button variant="contained" onClick={() => handleAsk(doc.id)}>
                                            Ask about this document
                                        </Button>
                                    </ListItem>
                                ))
                            )}
                        </List>
                    )}
                </Paper>
            </Box>
        </Container>
    );
};

export default DocumentList;
