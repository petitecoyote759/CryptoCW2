import { useState } from "react"
import type { SetStateAction, Dispatch } from "react"
import "./login.css"
import "../apiHandler"
import { attemptLogin } from "../apiHandler"
import { Client } from "../Client"



type LoginParams = {
    setClient: Dispatch<SetStateAction<Client | null>>;
}



export default function Login({ setClient }: LoginParams) {

    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e: React.SubmitEvent<HTMLFormElement>) => {
        e.preventDefault();

        setLoading(true)

        try {
            const result: Client = await attemptLogin(username, password)
            setClient(result);
        }
        catch (err) {
            console.log(err)
        }
        finally {
            setLoading(false)
        }
    }


    const [username, setUsername] = useState<string>('')
    const [password, setPassword] = useState<string>('')

    return (
    <>

        <div className="login-window">
            <div className="login-logo">C</div>

            <h1>Welcome Back</h1>
            <p>Sign in to your account</p>

            <form
                onSubmit={handleSubmit}
            >
                <label>Username</label>
                <input
                    type="username"
                    placeholder="Enter your username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    required
                    disabled={loading}
                />

                <label>Password</label>
                <input
                    type="password"
                    placeholder="Enter your password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    disabled={loading}
                />

                <button type="submit">Sign in</button>
            </form>
        </div>

    </>
  )
}