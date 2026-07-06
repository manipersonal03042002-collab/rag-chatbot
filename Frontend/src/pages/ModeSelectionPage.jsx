import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Brain, Sparkles, ArrowRight } from 'lucide-react';
import { motion } from 'framer-motion';
import { cn } from '../utils/cn';
import { useChat } from '../context/ChatContext';

const ModeSelectionPage = () => {
    const navigate = useNavigate();
    const { setActiveMode } = useChat();
    const [selectedMode, setSelectedMode] = useState(null);

    const handleModeSelect = (mode) => {
        setSelectedMode(mode);
        setActiveMode(mode);
        // localStorage.setItem('chatMode', mode); // Context handles state now, but keeping for persistence if needed later
        setTimeout(() => navigate('/chat'), 500);
    };

    const modes = [
        {
            id: 'rag',
            title: 'RAG Chatbot',
            description: 'Chat with AI using your uploaded documents as knowledge base',
            icon: Brain,
            gradient: 'from-blue-600 to-purple-600',
            features: ['Document-powered answers', 'Source citations', 'Confidence scoring']
        },
        {
            id: 'llm',
            title: 'Direct LLM',
            description: 'Chat directly with the language model without document context',
            icon: Sparkles,
            gradient: 'from-purple-600 to-pink-600',
            features: ['Fast responses', 'General knowledge', 'No upload needed']
        }
    ];

    return (
        <div className="min-h-screen flex items-center justify-center bg-slate-950 relative overflow-hidden">
            {/* Background Gradients */}
            <div className="absolute top-0 left-0 w-full h-full overflow-hidden z-0 pointer-events-none">
                <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-600/20 rounded-full blur-[100px]" />
                <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-purple-600/20 rounded-full blur-[100px]" />
            </div>

            <div className="relative z-10 max-w-6xl mx-auto px-8">
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="text-center mb-12"
                >
                    <h1 className="text-4xl font-bold text-white mb-4">Choose Your Chat Mode</h1>
                    <p className="text-slate-400 text-lg">Select how you want to interact with the AI</p>
                </motion.div>

                <div className="grid md:grid-cols-2 gap-8">
                    {modes.map((mode, index) => {
                        const Icon = mode.icon;
                        const isSelected = selectedMode === mode.id;

                        return (
                            <motion.div
                                key={mode.id}
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: index * 0.1 }}
                                onClick={() => handleModeSelect(mode.id)}
                                className={cn(
                                    "glass-dark p-8 rounded-2xl border-2 cursor-pointer transition-all duration-300 group",
                                    isSelected
                                        ? "border-blue-500 scale-105"
                                        : "border-slate-800 hover:border-slate-700"
                                )}
                            >
                                <div className={cn(
                                    "w-16 h-16 rounded-2xl bg-gradient-to-br flex items-center justify-center mb-6 transition-transform group-hover:scale-110",
                                    mode.gradient
                                )}>
                                    <Icon className="w-8 h-8 text-white" />
                                </div>

                                <h2 className="text-2xl font-bold text-white mb-3">{mode.title}</h2>
                                <p className="text-slate-400 mb-6">{mode.description}</p>

                                <div className="space-y-2 mb-6">
                                    {mode.features.map((feature, i) => (
                                        <div key={i} className="flex items-center gap-2 text-sm text-slate-300">
                                            <div className="w-1.5 h-1.5 rounded-full bg-blue-500" />
                                            {feature}
                                        </div>
                                    ))}
                                </div>

                                <button className={cn(
                                    "w-full py-3 rounded-xl font-medium transition-all flex items-center justify-center gap-2",
                                    isSelected
                                        ? "bg-blue-600 text-white"
                                        : "bg-slate-800 text-slate-300 group-hover:bg-slate-700"
                                )}>
                                    {isSelected ? 'Starting...' : 'Select Mode'}
                                    <ArrowRight className="w-5 h-5" />
                                </button>
                            </motion.div>
                        );
                    })}
                </div>

                <motion.p
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.3 }}
                    className="text-center text-slate-500 mt-8 text-sm"
                >
                    You can change the mode anytime from Settings
                </motion.p>
            </div>
        </div>
    );
};

export default ModeSelectionPage;
