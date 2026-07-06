import React, { createContext, useState, useContext } from 'react';

const ChatContext = createContext();

export const ChatProvider = ({ children }) => {
    const [ragMessages, setRagMessages] = useState([
        {
            role: 'assistant',
            content: 'Hello! I am your RAG AI assistant. Upload documents and ask me questions about them.',
            type: 'text'
        }
    ]);

    const [llmMessages, setLlmMessages] = useState([
        {
            role: 'assistant',
            content: 'Hello! I am your general AI assistant. Ask me anything!',
            type: 'text'
        }
    ]);

    const [activeMode, setActiveMode] = useState(localStorage.getItem('chatMode') || 'rag'); // 'rag' or 'llm'

    // Sync mode to localStorage
    React.useEffect(() => {
        localStorage.setItem('chatMode', activeMode);
    }, [activeMode]);

    const clearRagChat = () => {
        setRagMessages([
            {
                role: 'assistant',
                content: 'Hello! I am your RAG AI assistant. Upload documents and ask me questions about them.',
                type: 'text'
            }
        ]);
    };

    const clearLlmChat = () => {
        setLlmMessages([
            {
                role: 'assistant',
                content: 'Hello! I am your general AI assistant. Ask me anything!',
                type: 'text'
            }
        ]);
    };

    return (
        <ChatContext.Provider value={{
            ragMessages,
            setRagMessages,
            llmMessages,
            setLlmMessages,
            activeMode,
            setActiveMode,
            clearRagChat,
            clearLlmChat
        }}>
            {children}
        </ChatContext.Provider>
    );
};

export const useChat = () => useContext(ChatContext);
