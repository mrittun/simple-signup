import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const APP_BASE_URL = process.env.REACT_APP_BASE_URL;

export default function Signup() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [msg, setMsg] = useState("");
  const navigate = useNavigate();

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      // 1. Construct the full API URL using the base URL
      const fullUrl = `${APP_BASE_URL}/api/signup`;

      // 2. Use the constructed URL in the axios request
      await axios.post(fullUrl, { email, password, name });
      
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
