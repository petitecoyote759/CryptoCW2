import { useEffect, useState } from 'react'
import './App.css'
import ProjectDashboard from './pages/projectDashboard'
import Login from './pages/login'
import { Client } from './Client'
import { restoreSession } from './apiHandler'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Dashboard from './pages/dashboard'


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

              if (client.roles.includes("admin") == false) {
                console.log(`User is not an admin. Roles = '${client.roles}'. going to projects`)
                return <Navigate to="/dashboard/projects"/>
              }

              return <Dashboard client={client}/>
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
