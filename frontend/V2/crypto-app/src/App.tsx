import { useState } from 'react'
import './App.css'
import Dashboard from './pages/dashboard'
import Login from './pages/login'
import { Client } from './Client'

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'


function App() {

  const [client, setClient] = useState<Client | null>(null);

  return (
    <BrowserRouter>
      <div className="app">
        <Routes>

          {/* Login */}
          <Route
            path="/login"
            element={
              client == null 
                ? <Login setClient={setClient}/>
                : <Navigate to="/dashboard" replace />
            }
          />

          { /* Dashboard */ }
          <Route
            path="/dashboard/:projectName?"
            element={
              client != null
                ? <Dashboard client={client}/>
                : <Navigate to="/login" replace />
            }
          />


          <Route
            path="*"
            element={<Navigate to="/login" replace />}
          />

        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
