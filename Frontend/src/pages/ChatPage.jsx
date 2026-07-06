import React, { useState, useRef, useEffect } from 'react';
import { Send, User, Sparkles, Upload, File, X, Settings, Trash2, MessageSquare } from 'lucide-react';
import { cn } from '../utils/cn';
import api from '../services/api';
import { motion, AnimatePresence } from 'framer-motion';
import { useDropzone } from 'react-dropzone';
import { Link } from 'react-router-dom';
import { useChat } from '../context/ChatContext';

const ChatPage = () => {
    const {
        ragMessages, setRagMessages,
        llmMessages, setLlmMessages,
        activeMode, setActiveMode,
        clearRagChat, clearLlmChat
    } = useChat();

    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);

    // Derived state for current view
    const messages = activeMode === 'rag' ? ragMessages : llmMessages;

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, activeMode]);

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const userMsg = { role: 'user', content: input, type: 'text' };

        // Update correct history
        if (activeMode === 'rag') {
            setRagMessages(prev => [...prev, userMsg]);
        } else {
            setLlmMessages(prev => [...prev, userMsg]);
        }

        setInput('');
        setIsLoading(true);

        try {
            const endpoint = activeMode === 'rag' ? '/chat/message' : '/chat/llm';
            const response = await api.post(endpoint, {
                message: input,
                history: [] // We manage history on frontend for now or let backend handle context
            });

            const botMsg = {
                role: 'assistant',
                content: response.data.response,
                reasoning: response.data.reasoning,
                sources: response.data.sources,
                confidence: response.data.confidence,
                type: 'text'
            };

            if (activeMode === 'rag') {
                setRagMessages(prev => [...prev, botMsg]);
            } else {
                setLlmMessages(prev => [...prev, botMsg]);
            }

        } catch (error) {
            console.error("Chat error:", error);
            const errorMsg = {
                role: 'assistant',
                content: "I'm sorry, I encountered an error. Please try again.",
                type: 'error'
            };
            if (activeMode === 'rag') {
                setRagMessages(prev => [...prev, errorMsg]);
            } else {
                setLlmMessages(prev => [...prev, errorMsg]);
            }
        } finally {
            setIsLoading(false);
        }
    };

    const handleClearChat = () => {
        if (activeMode === 'rag') {
            clearRagChat();
        } else {
            clearLlmChat();
        }
    };

    return (
        <div className="flex flex-col h-full bg-slate-950 text-slate-100">
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800 bg-slate-900/50 backdrop-blur-md">
                <div className="flex items-center gap-3">
                    <div className={cn(
                        "p-2 rounded-lg",
                        activeMode === 'rag' ? "bg-blue-500/20 text-blue-400" : "bg-purple-500/20 text-purple-400"
                    )}>
                        {activeMode === 'rag' ? <File className="w-5 h-5" /> : <Sparkles className="w-5 h-5" />}
                    </div>
                    <div>
                        <h1 className="font-semibold text-lg">
                            {activeMode === 'rag' ? 'RAG Document Assistant' : 'General AI Assistant'}
                        </h1>
                        <p className="text-xs text-slate-400">
                            {activeMode === 'rag' ? 'Ask questions about your documents' : 'Chat freely with the AI'}
                        </p>
                    </div>
                </div>

                <div className="flex items-center gap-3">
                    <button
                        onClick={handleClearChat}
                        className="p-2 hover:bg-slate-800 rounded-lg text-slate-400 hover:text-red-400 transition-colors"
                        title="Clear Chat History"
                    >
                        <Trash2 className="w-5 h-5" />
                    </button>

                    <div className="flex bg-slate-900 p-1 rounded-lg border border-slate-800">
                        <button
                            onClick={() => setActiveMode('rag')}
                            className={cn(
                                "px-4 py-1.5 rounded-md text-sm font-medium transition-all",
                                activeMode === 'rag'
                                    ? "bg-blue-600 text-white shadow-lg"
                                    : "text-slate-400 hover:text-slate-200"
                            )}
                        >
                            RAG Mode
                        </button>
                        <button
                            onClick={() => setActiveMode('llm')}
                            className={cn(
                                "px-4 py-1.5 rounded-md text-sm font-medium transition-all",
                                activeMode === 'llm'
                                    ? "bg-purple-600 text-white shadow-lg"
                                    : "text-slate-400 hover:text-slate-200"
                            )}
                        >
                            LLM Mode
                        </button>
                    </div>
                </div>
            </div>

            {/* Chat Area */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6 scrollbar-thin scrollbar-thumb-slate-800">
                {messages.length === 0 && (
                    <div className="flex flex-col items-center justify-center h-full text-slate-500 opacity-50">
                        <MessageSquare className="w-16 h-16 mb-4" />
                        <p>Start a conversation...</p>
                    </div>
                )}

                {messages.map((msg, idx) => (
                    <motion.div
                        key={idx}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className={cn(
                            "flex gap-4 max-w-3xl mx-auto",
                            msg.role === 'user' ? "flex-row-reverse" : "flex-row"
                        )}
                    >
                        <div className={cn(
                            "w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0",
                            msg.role === 'user' ? "bg-blue-600" : (activeMode === 'rag' ? "bg-emerald-600" : "bg-purple-600")
                        )}>
                            {msg.role === 'user' ? <User className="w-5 h-5" /> : <Sparkles className="w-5 h-5" />}
                        </div>

                        <div className={cn(
                            "flex flex-col gap-2 max-w-[80%]",
                            msg.role === 'user' ? "items-end" : "items-start"
                        )}>
                            <div className={cn(
                                "p-4 rounded-2xl text-sm leading-relaxed shadow-md",
                                msg.role === 'user'
                                    ? "bg-blue-600 text-white rounded-tr-none"
                                    : "bg-slate-800 border border-slate-700 text-slate-200 rounded-tl-none"
                            )}>
                                <p className="whitespace-pre-wrap">{msg.content}</p>
                            </div>

                            {/* Reasoning & Sources (Only for Assistant) */}
                            {msg.role === 'assistant' && (msg.reasoning || (msg.sources && msg.sources.length > 0)) && (
                                <div className="flex flex-col gap-2 w-full">
                                    {msg.reasoning && (
                                        <div className="text-xs text-slate-400 bg-slate-900/50 p-2 rounded border border-slate-800/50">
                                            <span className="font-semibold text-slate-300">🧠 Reasoning:</span> {msg.reasoning}
                                        </div>
                                    )}

                                    {msg.sources && msg.sources.length > 0 && (
                                        <div className="flex flex-wrap gap-2">
                                            {msg.sources.map((source, i) => (
                                                <span key={i} className="text-xs bg-slate-800 text-slate-400 px-2 py-1 rounded border border-slate-700 flex items-center gap-1">
                                                    <File className="w-3 h-3" />
                                                    Document Context
                                                </span>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    </motion.div>
                ))}

                {isLoading && (
                    <div className="flex gap-4 max-w-3xl mx-auto">
                        <div className={cn(
                            "w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 animate-pulse",
                            activeMode === 'rag' ? "bg-emerald-600" : "bg-purple-600"
                        )}>
                            <Sparkles className="w-5 h-5" />
                        </div>
                        <div className="bg-slate-800 border border-slate-700 p-4 rounded-2xl rounded-tl-none flex items-center gap-2">
                            <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                            <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                            <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="p-4 bg-slate-900 border-t border-slate-800">
                <form onSubmit={handleSend} className="max-w-3xl mx-auto relative">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder={activeMode === 'rag' ? "Ask about your documents..." : "Ask anything..."}
                        className="w-full bg-slate-800 text-slate-100 placeholder-slate-500 rounded-xl py-3.5 pl-4 pr-12 border border-slate-700 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all"
                        disabled={isLoading}
                    />
                    <button
                        type="submit"
                        disabled={!input.trim() || isLoading}
                        className="absolute right-2 top-1/2 -translate-y-1/2 p-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    >
                        <Send className="w-4 h-4" />
                    </button>
                </form>
                <p className="text-center text-xs text-slate-500 mt-2">
                    {activeMode === 'rag' ? 'AI uses uploaded documents for context.' : 'AI uses general knowledge.'}
                </p>
            </div>
        </div>
    );
};

export default ChatPage;
