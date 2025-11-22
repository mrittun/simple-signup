import React, { useEffect, useState } from "react";
import axios from "axios";
import { getToken, clearToken } from "../utils/auth";
import { useNavigate } from "react-router-dom";

export default function Welcome(){
  const [userMsg, setUserMsg] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    async function fetchWelcome(){
      try {
        const token = getToken();
        const res = await axios.get("http://localhost:5000/api/welcome", {
          headers: { Authorization: `Bearer ${token}` }
        });
        setUserMsg(res.data.msg);
      } catch (err) {
        console.error(err);
        clearToken();
        navigate("/login");
      }
    }
    fetchWelcome();
  }, [navigate]);

  function logout(){
    clearToken();
    navigate("/login");
  }

  return (
    <div style={{padding:20}}>
      <h2>{userMsg || "Welcome"}</h2>
      <button onClick={logout}>Logout</button>
    </div>
  )
}
