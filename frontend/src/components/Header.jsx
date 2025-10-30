import { AppBar, Toolbar, Typography, Button, Box } from '@mui/material';
import { useNavigate, useLocation } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { logout } from '../store/authSlice';

const Header = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const dispatch = useDispatch();

    const handleLogout = () => {
        dispatch(logout());
        navigate('/login');
    };

    // Don't show header on login/register pages
    if (location.pathname === '/login' || location.pathname === '/register') {
        return null;
    }

    return (
        <AppBar position="fixed" sx={{ 
            backgroundColor: 'var(--paper-color)',
            boxShadow: 'var(--shadow)',
            borderBottom: '1px solid rgba(0, 0, 0, 0.1)'
        }}>
            <Toolbar sx={{ justifyContent: 'space-between' }}>
                <Typography 
                    variant="h6" 
                    sx={{ 
                        color: 'var(--primary-color)',
                        fontWeight: 600,
                        cursor: 'pointer'
                    }}
                    onClick={() => navigate('/documents')}
                >
                    Legal Document System
                </Typography>
                <Box sx={{ display: 'flex', gap: 2 }}>
                    <Button 
                        color="inherit"
                        onClick={() => navigate('/documents')}
                        sx={{ 
                            color: 'var(--text-color)',
                            '&:hover': { color: 'var(--primary-color)' }
                        }}
                    >
                        Documents
                    </Button>
                    <Button 
                        color="inherit"
                        onClick={() => navigate('/upload')}
                        sx={{ 
                            color: 'var(--text-color)',
                            '&:hover': { color: 'var(--primary-color)' }
                        }}
                    >
                        Upload
                    </Button>
                    <Button 
                        onClick={handleLogout}
                        sx={{ 
                            color: 'var(--accent-color)',
                            '&:hover': { 
                                color: 'var(--accent-color)',
                                opacity: 0.8
                            }
                        }}
                    >
                        Logout
                    </Button>
                </Box>
            </Toolbar>
        </AppBar>
    );
};

export default Header;