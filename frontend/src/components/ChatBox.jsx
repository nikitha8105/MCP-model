import { useEffect, useRef } from "react";
import Message from "./Message";

function ChatBox({ messages }) {

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  return (

    <div className="chat-box">

      {messages.length === 0 && (
        <div className="welcome-message">
          <h2>👋 Welcome to AI Assistant</h2>
          <p>Start a conversation by typing a message below.</p>
        </div>
      )}

      {
        messages.map(
          (msg,index)=>

          <Message
            key={index}
            text={msg.text}
            sender={msg.sender}
          />
        )
      }

      <div ref={messagesEndRef} />

    </div>

  );
}

export default ChatBox;