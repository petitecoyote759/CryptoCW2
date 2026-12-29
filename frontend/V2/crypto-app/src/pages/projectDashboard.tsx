import { useEffect, useState } from "react";
import "./projectDashboard.css"
import { getProjects, getProjectFiles, type ProjectFile, requestFileSignature, type ProjectInfo, unsignFile } from "../apiHandler";
import { Client } from "../Client";
import { DownloadSymbol, DeleteSymbol } from "../Symbols";
import { useNavigate } from "react-router-dom";


type projectDashboardParams = {
  client: Client
}




export default function ProjectDashboard({ client }: projectDashboardParams) {

  const [projects, setProjects] = useState<ProjectInfo[]>([]);
  
  const [currentProject, setCurrentProject] = useState<ProjectInfo | null>(null);
  const [projectFiles, setProjectFiles] = useState<ProjectFile[] | null>(null);



  const navigate = useNavigate();



  useEffect(() => {

    getProjects(client)
      .then(data => setProjects(data));
  }, []);



  return (
    <>

      <header className='topbar'>
        <div className="topbar-left">
          <div className="logo">C</div>
          <span className="app-name">CryptoCW</span>
          <span className="topbar-divider">/</span>
          <span className="page-name">{currentProject?.project_name}</span>
        </div>
        <div className="topbar-right">
          <button className="light-mode-swap" 
            onPointerDown={(e) => e.stopPropagation()}
            onClick={() => {
              const html = document.documentElement;
              const isDark = html.dataset.theme == "dark";
              html.dataset.theme = isDark ? "light" : "dark";
              localStorage.setItem("theme", html.dataset.theme)
            }}
          >
            ☽
          </button>
        </div>
      </header>



      <div className="main-layout">
        <aside className="sidebar">
          {
            projects.map(
              (project) => (
              <button 
                className={`project ${project.project_name == currentProject?.project_name ? 'project-selected' : ''}`}
                key={project.project_name}
                onClick={() => {
                  setCurrentProject(project);
                  navigate(`/dashboard/projects/${encodeURIComponent(project.project_name)}`);
                  getProjectFiles(client, project.project_name).then(data => setProjectFiles(data))
                }}
              >
                <h1>{project.project_name}</h1>
              </button>
              )
            )
          }
        </aside>

        <main className="main">

          <table>
            <thead>
              <tr>
              <th>File Name</th>
              <th>File Hash</th>
              <th>Signed By</th>
              <th className="file-options">Options</th>
              </tr>
            </thead>

            <tbody>
              {projectFiles != null && (
                projectFiles.map((file) => (
                  <tr key={file.name}>
                    <td>{file.name}</td>
                    <td>{file.file_hash}</td>
                    <td className={file.signer == client.username ? 'no-padding': ''}>{ 
                      (() => {
                        if (file.signer != null) {
                          if (file.signer == client.username) {
                            return (
                              <div className="unsign-button-wrapper">
                                {file.signer}
                                <button className="unsign-button" 
                                  title="Unsign"
                                  onClick={() => unsignFile(client, currentProject!.project_name, file.name).then(result => 
                                  {
                                    if (result == null) {return;}
                                    setProjectFiles(prev => 
                                      prev ? prev.map(f =>
                                        f.name === file.name ? { ...f, signature: null, signer: null } : f
                                      ) 
                                      : null
                                    )
                                  }
                                  )}
                                  >
                                  X
                                </button>
                              </div>
                            )
                          }
                          return file.signer;
                        }

                        if (client.IsProjectLeader() && currentProject?.owner == client.username) {
                          return <button 
                            className="sign-button"
                            onClick={() => requestFileSignature(client, currentProject!.project_name, file.name).then(sig => 
                            {
                              if (sig == null) {return;}
                              const signer = client.username
                              setProjectFiles(prev => 
                                prev ? prev.map(f =>
                                  f.name === file.name ? { ...f, sig, signer } : f
                                )
                                : null
                              )
                            }
                            )}
                          >Sign File</button>
                        }
                        return <i style={{color: 'var(--text-muted)'}}>Unsigned</i>
                      })()
                      }</td>
                    <td className="file-options">
                      <button title="Download">
                        <DownloadSymbol/>
                      </button>
                      <button title="Delete">
                        <DeleteSymbol/>
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </main>
      </div>

    </>
  )
}