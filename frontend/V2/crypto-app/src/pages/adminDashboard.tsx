import "./adminDashboard.css"
import { Client } from "../Client"



type projectDashboardParams = {
  client: Client
}




export default function AdminDashboard({ client }: projectDashboardParams) { 
    return (
        <>
            <h1>Admin Dashboard for {client.username}</h1>
        </>
    )
}