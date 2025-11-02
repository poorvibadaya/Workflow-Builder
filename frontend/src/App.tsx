import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import HomePage from './pages/HomePage';
import WorkflowPage from './pages/WorkflowPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/workflow/new" element={<WorkflowPage />} />
        <Route path="/workflow/:id" element={<WorkflowPage />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;

