import { BrowserRouter, Route, Routes } from 'react-router-dom';
import Main from './Components/Main'
import './App.css';
import { useState } from 'react';
import Loading from './Components/Loading';

function App() {
      const [loading, setLoading] = useState(false);
      const [stats, setStats] = useState([]);


  return (
    <BrowserRouter>
      <Routes>
        <Route path = "/" element={ loading ? 
          <Loading loading={loading} /> :
          <Main stats={stats} setStats={setStats} setLoading={setLoading} />} 
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
