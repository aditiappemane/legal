import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { Box, Button, Typography, Container, Paper, TextField } from '@mui/material';
import api from '../services/api';

const Upload = () => {

    const [file, setFile] = useState(null);
    const [title, setTitle] = useState("");
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState(null);
    const [success, setSuccess] = useState(null);
    const dispatch = useDispatch();
    const navigate = useNavigate();

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError(null);
        setSuccess(null);
    };

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file) {
            setError('Please select a file to upload');
            return;
        }
        setUploading(true);
        setError(null);
        setSuccess(null);
        try {
            const formData = new FormData();
            formData.append('file', file); // backend expects 'file'
            formData.append('title', title); // backend expects 'title'
            const response = await api.post('/documents/upload', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            if (response.data && response.data.id) {
                setSuccess('File uploaded successfully!');
                setTimeout(() => {
                    navigate(`/chatbot/${response.data.id}`);
                }, 1200);
            } else {
                setError('Upload failed');
            }
        } catch (err) {
            setError(err.response?.data?.detail || 'Upload failed');
        } finally {
            setUploading(false);
        }
    };

    return (
        <Container component="main" maxWidth="sm">
            <Box sx={{ 
                marginTop: 4,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                width: '100%'
            }}>
                <Paper elevation={3} sx={{ 
                    padding: 4,
                    width: '100%',
                    borderRadius: 2,
                    backgroundColor: 'var(--paper-color)'
                }}>
                    <Typography 
                        component="h1" 
                        variant="h4" 
                        align="center"
                        sx={{
                            color: 'var(--primary-color)',
                            fontWeight: 600,
                            mb: 4
                        }}
                    >
                        Upload Legal Document
                    </Typography>
                    {error && (
                        <Box sx={{
                            p: 2,
                            mb: 3,
                            backgroundColor: 'error.light',
                            borderRadius: 1,
                            textAlign: 'center'
                        }}>
                            <Typography color="error">
                                {error}
                            </Typography>
                        </Box>
                    )}
                    {success && (
                        <Box sx={{
                            p: 2,
                            mb: 3,
                            backgroundColor: 'success.light',
                            borderRadius: 1,
                            textAlign: 'center'
                        }}>
                            <Typography color="success.dark">
                                {success}
                            </Typography>
                        </Box>
                    )}
                    <Box 
                        component="form" 
                        onSubmit={handleUpload} 
                        sx={{
                            mt: 2,
                            display: 'flex',
                            flexDirection: 'column',
                            gap: 3
                        }}
                    >
                        <TextField
                            required
                            fullWidth
                            label="Document Title"
                            value={title}
                            onChange={e => setTitle(e.target.value)}
                            variant="outlined"
                            sx={{
                                backgroundColor: 'background.paper',
                                borderRadius: 1
                            }}
                        />
                        <Box sx={{
                            border: '2px dashed',
                            borderColor: 'primary.main',
                            borderRadius: 2,
                            p: 3,
                            textAlign: 'center',
                            backgroundColor: 'rgba(0, 0, 0, 0.02)',
                            transition: 'all 0.2s ease-in-out',
                            '&:hover': {
                                backgroundColor: 'rgba(0, 0, 0, 0.04)',
                                cursor: 'pointer'
                            }
                        }}>
                            <Button
                                variant="outlined"
                                component="label"
                                sx={{
                                    mb: 2,
                                    color: 'var(--primary-color)',
                                    borderColor: 'var(--primary-color)'
                                }}
                            >
                                Choose File
                                <input type="file" hidden onChange={handleFileChange} />
                            </Button>
                            {file ? (
                                <Typography sx={{ mt: 1, color: 'success.main' }}>
                                    Selected: {file.name}
                                </Typography>
                            ) : (
                                <Typography color="textSecondary">
                                    Drag and drop a file here or click to select
                                </Typography>
                            )}
                        </Box>
                        <Button
                            type="submit"
                            fullWidth
                            variant="contained"
                            disabled={uploading}
                            sx={{
                                mt: 2,
                                py: 1.5,
                                backgroundColor: 'var(--primary-color)',
                                '&:hover': {
                                    backgroundColor: 'var(--primary-light)'
                                }
                            }}
                        >
                            {uploading ? 'Uploading...' : 'Upload Document'}
                        </Button>
                    </Box>
                </Paper>
            </Box>
        </Container>
    );
};

export default Upload;
