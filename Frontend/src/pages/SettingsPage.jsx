import React from 'react';
import { Save, Sparkles, Database, Sliders } from 'lucide-react';

const SettingsPage = () => {
    return (
        <div className="p-8 max-w-3xl mx-auto">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Settings</h1>
                <p className="text-slate-400">Configure your RAG chatbot preferences</p>
            </div>

            <div className="glass-dark rounded-2xl border border-slate-800 divide-y divide-slate-800">
                {/* Model Configuration */}
                <div className="p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="w-10 h-10 rounded-lg bg-blue-600/20 flex items-center justify-center">
                            <Sparkles className="w-5 h-5 text-blue-400" />
                        </div>
                        <h3 className="text-xl font-semibold text-white">Model Configuration</h3>
                    </div>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">LLM Model</label>
                            <select className="w-full p-3 rounded-xl bg-slate-900 border border-slate-700 text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none">
                                <option className="bg-slate-900 text-white">GPT-4o</option>
                                <option className="bg-slate-900 text-white">Claude 3.5 Sonnet</option>
                                <option className="bg-slate-900 text-white">Llama 3 70B</option>
                                <option className="bg-slate-900 text-white">Mixtral 8x7B</option>
                            </select>
                        </div>

                        <div>
                            <div className="flex items-center justify-between mb-2">
                                <label className="text-sm font-medium text-slate-300">Temperature</label>
                                <span className="text-sm text-blue-400 font-medium">0.7</span>
                            </div>
                            <input
                                type="range"
                                min="0"
                                max="1"
                                step="0.1"
                                defaultValue="0.7"
                                className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-600"
                            />
                            <div className="flex justify-between text-xs text-slate-500 mt-1">
                                <span>Precise</span>
                                <span>Creative</span>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Retrieval Settings */}
                <div className="p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="w-10 h-10 rounded-lg bg-purple-600/20 flex items-center justify-center">
                            <Database className="w-5 h-5 text-purple-400" />
                        </div>
                        <h3 className="text-xl font-semibold text-white">Retrieval Settings</h3>
                    </div>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">Top K Documents</label>
                            <input
                                type="number"
                                defaultValue="5"
                                min="1"
                                max="20"
                                className="w-full p-3 rounded-xl bg-slate-900 border border-slate-700 text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
                            />
                            <p className="text-xs text-slate-500 mt-1">Number of documents to retrieve for context</p>
                        </div>

                        <div className="flex items-center gap-3 p-4 bg-slate-900/50 rounded-xl border border-slate-800">
                            <input
                                type="checkbox"
                                id="rerank"
                                defaultChecked
                                className="w-5 h-5 rounded border-slate-600 bg-slate-800 text-blue-600 focus:ring-blue-500"
                            />
                            <div className="flex-1">
                                <label htmlFor="rerank" className="text-sm font-medium text-white cursor-pointer">Enable Reranking</label>
                                <p className="text-xs text-slate-500 mt-0.5">Improve relevance by reordering retrieved documents</p>
                            </div>
                        </div>

                        <div className="flex items-center gap-3 p-4 bg-slate-900/50 rounded-xl border border-slate-800">
                            <input
                                type="checkbox"
                                id="hallucination"
                                defaultChecked
                                className="w-5 h-5 rounded border-slate-600 bg-slate-800 text-blue-600 focus:ring-blue-500"
                            />
                            <div className="flex-1">
                                <label htmlFor="hallucination" className="text-sm font-medium text-white cursor-pointer">Hallucination Reduction</label>
                                <p className="text-xs text-slate-500 mt-0.5">Validate responses against source documents</p>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Advanced Settings */}
                <div className="p-6">
                    <div className="flex items-center gap-3 mb-6">
                        <div className="w-10 h-10 rounded-lg bg-green-600/20 flex items-center justify-center">
                            <Sliders className="w-5 h-5 text-green-400" />
                        </div>
                        <h3 className="text-xl font-semibold text-white">Advanced</h3>
                    </div>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">Confidence Threshold</label>
                            <div className="flex items-center gap-4">
                                <input
                                    type="range"
                                    min="0"
                                    max="100"
                                    step="5"
                                    defaultValue="40"
                                    className="flex-1 h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-blue-600"
                                />
                                <span className="text-sm text-blue-400 font-medium w-12 text-right">40%</span>
                            </div>
                            <p className="text-xs text-slate-500 mt-1">Minimum confidence to display response</p>
                        </div>
                    </div>
                </div>

                {/* Save Button */}
                <div className="p-6 bg-slate-900/30 rounded-b-2xl flex justify-end gap-3">
                    <button className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 transition-colors">
                        Cancel
                    </button>
                    <button className="flex items-center gap-2 px-6 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-500 transition-colors shadow-lg shadow-blue-600/20">
                        <Save size={18} />
                        Save Changes
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SettingsPage;
