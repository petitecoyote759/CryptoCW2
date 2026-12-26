





export class Client {
    username: string
    csrf_token: string
    roles: string[]

    constructor(username: string, csrf_token: string, roles: string[]) {
        this.username = username;
        this.csrf_token = csrf_token;
        this.roles = roles;
    }

    IsProjectLeader(): boolean {
        return this.roles.includes("project_leader");
    } 
}