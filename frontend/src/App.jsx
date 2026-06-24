import { useState } from "react";

import axios from "axios";

import ChatBox from "./components/ChatBox";

import InputBox from "./components/InputBox";

function App() {

  const [message,setMessage] =
    useState("");

  const [messages,setMessages] =
    useState([]);

  const sendMessage = async () => {

    if(!message.trim()) return;

    const userMessage = {
      sender:"user",
      text:message
    };

    setMessages(prev => [
      ...prev,
      userMessage
    ]);

    try {
      const response =
        await axios.post(
          "http://127.0.0.1:8000/chat",
          {
            message
          }
        );

      const botMessage = {

        sender:"bot",

        text:response.data.answer
      };

      setMessages(prev => [
        ...prev,
        botMessage
      ]);

      setMessage("");
    } catch (error) {
      console.error("Error sending message:", error);
      const errorMessage = {
        sender:"bot",
        text:"Error: Could not connect to the server. Please make sure the backend is running."
      };
      setMessages(prev => [
        ...prev,
        errorMessage
      ]);
      setMessage("");
    }
  };

  return (

    <div className="container">

      <h1>AI Assistant</h1>

      <ChatBox
        messages={messages}
      />

      <InputBox
        message={message}
        setMessage={setMessage}
        sendMessage={sendMessage}
      />

    </div>

  );
}

export default App;