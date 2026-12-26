import { useState } from 'react'
import './App.css'
import Dashboard from './pages/dashboard'
import Login from './pages/login'
import { Client } from './Client'


function App() {

  const [client, setClient] = useState<Client | null>(null);

  if (client == null) {
    return (
      <div className='app'>
        <Login setClient={setClient}/>
      </div>
    );
  }

  return (
    <div className='app'>
      <Dashboard client={client}/>
    </div>
  );
}

export default App
