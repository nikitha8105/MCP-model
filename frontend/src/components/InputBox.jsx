function InputBox(
  {
    message,
    setMessage,
    sendMessage
  }
) {

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleFileUpload = () => {
    // File upload functionality can be added later
    alert("File upload feature coming soon!");
  };

  return (

    <div className="input-box">

      <button
        className="file-upload-btn"
        onClick={handleFileUpload}
        title="Upload file"
      >
        +
      </button>

      <input
        value={message}
        onChange={(e)=>
          setMessage(e.target.value)
        }
        onKeyPress={handleKeyPress}
        placeholder="Type your message..."
      />

      <button
        onClick={sendMessage}
      >
        Send
      </button>

    </div>

  );
}

export default InputBox;