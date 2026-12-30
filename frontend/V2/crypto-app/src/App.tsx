import { useEffect, useState } from 'react'
import './App.css'
import ProjectDashboard from './pages/projectDashboard'
import Login from './pages/login'
import { Client } from './Client'
import { restoreSession } from './apiHandler'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Dashboard from './pages/dashboard'
import AdminDashboard from './pages/adminDashboard'


function App() {

  const [client, setClient] = useState<Client | null>(null);

  useEffect(() => {

    console.log(`Attempting to restore session.`)
    restoreSession().then(data => {
      console.log(`Session response was ${data}`)
      if (data == null) { return; }
      setClient(data)
    })

  }, [])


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
            path="/dashboard"
            element={(() => {
              if (client == null) {
                console.log(`Client is null, going to login`)
                return <Navigate to="/login" replace/>;
              }

              if (client.roles.length > 1 && client.roles.includes("admin")) {
                return <Dashboard client={client}/>
              }

              if (client.roles.includes("admin")) { // only admin
                return <Navigate to="/dashboard/admin"/>
              }
              return <Navigate to="/dashboard/projects"/>
              

            })()
            }
          />

          { /* Project Dashboard */ }
          <Route
            path="/dashboard/projects/:projectName?"
            element={
              client != null
                ? <ProjectDashboard client={client}/>
                : <Navigate to="/login" replace />
            }
          />

          { /* Admin Dashboard */ } 
          <Route
            path="dashboard/admin"
            element={
              client != null
                ? <AdminDashboard client={client}/>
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
