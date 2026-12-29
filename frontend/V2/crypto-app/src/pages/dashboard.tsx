//import { useEffect, useState } from "react";
import "./dashboard.css"
//import { getProjects, getProjectFiles, type ProjectFile, requestFileSignature, type ProjectInfo, unsignFile } from "../apiHandler";
import { Client } from "../Client";
//import { DownloadSymbol, DeleteSymbol } from "../Symbols";
import { useNavigate } from "react-router-dom";


type dashboardParams = {
  client: Client
}

export default function Dashboard({ client }: dashboardParams) {

    const navigate = useNavigate()

    return (
        <>
            <h1>Dashboard for {client.username}</h1>
            <div className='dashboard-buttons-wrapper'>
                <button onClick={() => navigate("/dashboard/projects")}>Project Dashboard</button>
                <button onClick={() => navigate("/dashboard/admin")}>Admin Dasboard</button>
            </div>
        </>
    )
}   
