import React, { useState, useRef, useEffect } from 'react'
import ChatInterface from './components/ChatInterface'
import './App.css'

function App() {
  return (
    <div className="app">
      <div className="app-header">
        <h1>Fly Your Tech</h1>
        <p>Intelligent Chatbot with Tool Calling</p>
      </div>
      <ChatInterface />
    </div>
  )
}

export default App
