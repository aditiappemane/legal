
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Provider } from 'react-redux';
import { Box } from '@mui/material';
import store from './store';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import Upload from './pages/Upload.jsx';
import Chatbot from './pages/Chatbot.jsx';
import DocumentList from './pages/DocumentList.jsx';
import Header from './components/Header.jsx';

function App() {
  return (
    <Provider store={store}>
      <Router>
        <Box sx={{ 
          minHeight: '100vh',
          backgroundColor: 'var(--background-color)',
          backgroundImage: 'linear-gradient(135deg, var(--background-color) 0%, #e9f2ff 100%)'
        }}>
          <Header />
          <Box sx={{ 
            pt: '64px', // Height of AppBar
            minHeight: 'calc(100vh - 64px)',
            width: '100%',
            boxSizing: 'border-box'
          }}>
            <Routes>
              <Route path="/" element={<Navigate to="/login" />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/upload" element={<Upload />} />
              <Route path="/documents" element={<DocumentList />} />
              <Route path="/chatbot/:docId" element={<Chatbot />} />
            </Routes>
          </Box>
        </Box>
      </Router>
    </Provider>
  );
}

export default App;
