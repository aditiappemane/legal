
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Provider } from 'react-redux';
import store from './store';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import Upload from './pages/Upload.jsx';
import Chatbot from './pages/Chatbot.jsx';
import DocumentList from './pages/DocumentList.jsx';

function App() {
  return (
    <Provider store={store}>
      <Router>
        <Routes>
          <Route path="/" element={<Navigate to="/login" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/documents" element={<DocumentList />} />
          <Route path="/chatbot/:docId" element={<Chatbot />} />
        </Routes>
      </Router>
    </Provider>
  );
}

export default App;
