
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
        <Container component="main" maxWidth="lg">
            <Box sx={{ 
                    marginTop: 4, 
                    display: 'flex', 
                    flexDirection: 'column', 
                    alignItems: 'center',
                    width: '100%',
                    maxWidth: '1200px',
                    margin: '0 auto'
                }}>
                <Paper elevation={3} sx={{ 
                    padding: 4, 
                    width: '100%',
                    borderRadius: 2,
                    background: 'var(--paper-color)'
                }}>
                    <Typography 
                        component="h1" 
                        variant="h4" 
                        align="center" 
                        sx={{ 
                            mb: 4,
                            color: 'var(--primary-color)',
                            fontWeight: 600
                        }}
                    >
                        Your Legal Documents
                    </Typography>
                    {loading ? (
                        <Box sx={{ 
                            display: 'flex', 
                            justifyContent: 'center',
                            alignItems: 'center',
                            minHeight: '200px'
                        }}>
                            <CircularProgress size={40} />
                        </Box>
                    ) : error ? (
                        <Box sx={{
                            p: 3,
                            textAlign: 'center',
                            backgroundColor: 'error.light',
                            borderRadius: 1,
                            mb: 2
                        }}>
                            <Typography color="error">{error}</Typography>
                        </Box>
                    ) : (
                        <List sx={{ width: '100%' }}>
                            {documents.length === 0 ? (
                                <Box sx={{ 
                                    textAlign: 'center', 
                                    py: 4,
                                    backgroundColor: 'rgba(0, 0, 0, 0.02)',
                                    borderRadius: 2
                                }}>
                                    <Typography variant="h6" color="textSecondary">
                                        No documents found
                                    </Typography>
                                    <Typography color="textSecondary" sx={{ mt: 1 }}>
                                        Upload your first document to get started
                                    </Typography>
                                </Box>
                            ) : (
                                documents.map(doc => (
                                    <ListItem
                                        key={doc.id}
                                        sx={{
                                            mb: 2,
                                            borderRadius: 2,
                                            backgroundColor: 'background.paper',
                                            boxShadow: 1,
                                            '&:hover': {
                                                backgroundColor: 'action.hover'
                                            }
                                        }}
                                    >
                                        <ListItemText
                                            primary={
                                                <Typography variant="h6" color="primary">
                                                    {doc.title}
                                                </Typography>
                                            }
                                            secondary={
                                                <Box sx={{ mt: 1 }}>
                                                    <Typography variant="body2" color="textSecondary">
                                                        Type: {doc.document_type.toUpperCase()}
                                                    </Typography>
                                                    <Typography variant="body2" color="textSecondary">
                                                        Uploaded: {new Date(doc.created_at).toLocaleString()}
                                                    </Typography>
                                                </Box>
                                            }
                                        />
                                        <Button 
                                            variant="contained" 
                                            onClick={() => handleAsk(doc.id)}
                                            sx={{
                                                ml: 2,
                                                minWidth: '140px',
                                                backgroundColor: 'var(--primary-color)',
                                                '&:hover': {
                                                    backgroundColor: 'var(--primary-light)'
                                                }
                                            }}
                                        >
                                            Ask Questions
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
