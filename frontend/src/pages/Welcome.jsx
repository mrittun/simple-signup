import React, { useEffect, useState } from "react";
import axios from "axios";
import { getToken, clearToken } from "../utils/auth";
import { useNavigate } from "react-router-dom";

const APP_BASE_URL = process.env.REACT_APP_BASE_URL;

export default function Welcome(){
  const [userMsg, setUserMsg] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    async function fetchWelcome(){
      try {
        const token = getToken();
        // 1. Construct the full API URL using the base URL
        const fullUrl = `${APP_BASE_URL}/api/welcome`;

        // 2. Use the constructed URL in the axios request        
        const res = await axios.get(fullUrl, {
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
