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
        <Container component="main" maxWidth="xs">
            <Box sx={{ marginTop: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <Paper elevation={3} sx={{ padding: 4, width: '100%' }}>
                    <Typography component="h1" variant="h5" align="center">
                        Upload Document
                    </Typography>
                    {error && (
                        <Typography color="error" align="center" sx={{ mt: 2 }}>
                            {error}
                        </Typography>
                    )}
                    {success && (
                        <Typography color="primary" align="center" sx={{ mt: 2 }}>
                            {success}
                        </Typography>
                    )}
                    <Box component="form" onSubmit={handleUpload} sx={{ mt: 1 }}>
                        <TextField
                            margin="normal"
                            required
                            fullWidth
                            label="Document Title"
                            value={title}
                            onChange={e => setTitle(e.target.value)}
                        />
                        <Button
                            variant="contained"
                            component="label"
                            fullWidth
                            sx={{ mb: 2 }}
                        >
                            Choose File
                            <input type="file" hidden onChange={handleFileChange} />
                        </Button>
                        {file && <Typography align="center">Selected: {file.name}</Typography>}
                        <Button
                            type="submit"
                            fullWidth
                            variant="contained"
                            sx={{ mt: 3, mb: 2 }}
                            disabled={uploading}
                        >
                            {uploading ? 'Uploading...' : 'Upload'}
                        </Button>
                    </Box>
                </Paper>
            </Box>
        </Container>
    );
};

export default Upload;
