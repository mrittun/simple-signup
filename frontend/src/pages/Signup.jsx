import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

export default function Signup() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [msg, setMsg] = useState("");
  const navigate = useNavigate();

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      const res = await axios.post("http://localhost:5000/api/signup", { email, password, name });
      setMsg("Signup successful. Please login.");
      navigate("/login");
    } catch (err) {
      setMsg(err.response?.data?.msg || "Error");
    }
  }

  return (
    <div style={{padding:20}}>
      <h2>Sign up</h2>
      <form onSubmit={handleSubmit}>
        <div><input placeholder="Name (optional)" value={name} onChange={e=>setName(e.target.value)} /></div>
        <div><input placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} /></div>
        <div><input placeholder="Password" type="password" value={password} onChange={e=>setPassword(e.target.value)} /></div>
        <button type="submit">Sign up</button>
      </form>
      {msg && <p>{msg}</p>}
    </div>
  )
}
