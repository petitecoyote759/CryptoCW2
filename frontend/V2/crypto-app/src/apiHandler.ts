import { Client } from "./Client";



const url: string = "https://localhost:5000"


export async function attemptLogin(username: string, password: string): Promise<Client> {

    const response = await fetch(`${url}/api/login`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({username, password})
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || 'Login failed');
    }

    console.log(`Logged in as ${username} successfully. Response = '${JSON.stringify(data)}'`);

    const client: Client = new Client(username, data.csrf_token, data.roles)

    return client
}


export async function restoreSession(): Promise<Client | null> {

    const response = await fetch(`${url}/api/session`, {
        method: 'GET',
        credentials: 'include'
    });

    if (!response.ok) {return null;}

    const data = await response.json()

    return new Client(
        data.username,
        data.csrf_token,
        data.roles
    )
}






export type ProjectInfo = {
    project_name: string,
    owner: string
}

export async function getProjects(client: Client): Promise<ProjectInfo[]> {

    const response = await fetch(`${url}/api/projects`, {
        method: 'GET',
        headers: {
            'X-CSRF-Token': client.csrf_token
        },
        credentials: 'include'
    })

    const data = await response.json();

    console.log(`Getting projects. Response: '${JSON.stringify(data)}'`)

    const projects: ProjectInfo[] = data.projects

    return projects;
}


export type ProjectFile = {
    name: string,
    file_hash: string,
    signature: string | null,
    signer: string | null
}

export async function getProjectFiles(client: Client, project: string): Promise<ProjectFile[]> {

    const response = await fetch(`${url}/api/project/${project}/files`, {
        method: 'GET',
        headers: {
            'X-CSRF-Token': client.csrf_token
        },
        credentials: 'include'
    });

    const data = await response.json();

    console.log(`Getting project files for '${project}', got: '${JSON.stringify(data)}'`);

    return data.files
}



export async function requestFileSignature(client: Client, project: string, file: string): Promise<string | null> {

    const response = await fetch(`${url}/api/project/${project}/sign`, {
        method: 'POST',
        headers: {
            'X-CSRF-Token': client.csrf_token,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({file_name: file}),
        credentials: 'include'
    })

    const data = await response.json()

    console.log(`Request to sign returned '${JSON.stringify(data)}'`)

    return data.signature
}


export async function unsignFile(client: Client, project: string, file: string): Promise<boolean> {

    const response = await fetch(`${url}/api/project/${project}/sign`, {
        method: 'DELETE',
        headers: {
            'X-CSRF-Token': client.csrf_token,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({file_name: file}),
        credentials: 'include'
    })

    const data = await response.json()

    console.log(`Request to unsign returned '${JSON.stringify(data)}'`)

    return "success" in data
}