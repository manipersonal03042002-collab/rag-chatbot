import React, { useState, useCallback, useEffect } from 'react';
import { Upload, File, X, CheckCircle, Loader, AlertCircle, FileText, Trash2 } from 'lucide-react';
import { useDropzone } from 'react-dropzone';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { cn } from '../utils/cn';

const UploadPage = () => {
    const navigate = useNavigate();
    const [files, setFiles] = useState([]);
    const [uploading, setUploading] = useState(false);
    const [loadingList, setLoadingList] = useState(true);

    // Load existing files on mount
    useEffect(() => {
        loadExistingFiles();
    }, []);

    const loadExistingFiles = async () => {
        try {
            setLoadingList(true);
            const response = await api.get('/documents/list');
            if (response.data.documents) {
                const existingFiles = response.data.documents.map((doc) => ({
                    id: doc.id,
                    name: doc.filename,
                    size: doc.size,
                    status: 'indexed'
                }));
                setFiles(existingFiles);
            }
        } catch (error) {
            console.error('Failed to load existing files:', error);
        } finally {
            setLoadingList(false);
        }
    };

    const onDrop = useCallback(async (acceptedFiles) => {
        setUploading(true);

        for (const file of acceptedFiles) {
            // Optimistic add
            const tempId = Date.now() + Math.random().toString();
            setFiles(prev => [...prev, {
                id: tempId,
                name: file.name,
                size: file.size,
                status: 'uploading'
            }]);

            try {
                const formData = new FormData();
                formData.append('file', file);

                const response = await api.post('/documents/upload', formData, {
                    headers: { 'Content-Type': 'multipart/form-data' }
                });

                // Update with real ID from backend
                setFiles(prev => prev.map(f =>
                    f.id === tempId ? {
                        ...f,
                        id: response.data.file_id,
                        status: 'indexed'
                    } : f
                ));
            } catch (error) {
                setFiles(prev => prev.map(f =>
                    f.id === tempId ? { ...f, status: 'failed' } : f
                ));
            }
        }
        setUploading(false);
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'application/pdf': ['.pdf'],
            'text/plain': ['.txt'],
            'text/markdown': ['.md'],
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
        },
        multiple: true
    });

    const handleRemove = async (fileId) => {
        try {
            // Optimistic remove
            setFiles(prev => prev.filter(f => f.id !== fileId));
            await api.delete(`/documents/${fileId}`);
        } catch (error) {
            console.error('Delete error:', error);
            // Reload if failed to ensure sync
            loadExistingFiles();
        }
    };

    const formatFileSize = (bytes) => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
    };

    return (
        <div className="p-8 max-w-4xl mx-auto">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-white mb-2">Document Management</h1>
                <p className="text-slate-400">Upload documents to enhance the RAG chatbot's knowledge base</p>
            </div>

            {/* Upload Area */}
            <div
                {...getRootProps()}
                className={cn(
                    "bg-slate-900/50 p-8 rounded-2xl border-2 border-dashed transition-all cursor-pointer text-center mb-8",
                    isDragActive
                        ? 'border-blue-500 bg-blue-500/10'
                        : 'border-slate-700 hover:border-blue-500/50 hover:bg-slate-900/70'
                )}
            >
                <input {...getInputProps()} />
                <div className="w-16 h-16 bg-blue-600/20 text-blue-500 rounded-full flex items-center justify-center mx-auto mb-4">
                    {uploading ? (
                        <Loader className="w-8 h-8 animate-spin" />
                    ) : (
                        <Upload className="w-8 h-8" />
                    )}
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">
                    {isDragActive ? 'Drop files here' : 'Upload Documents'}
                </h3>
                <p className="text-slate-400 mb-4">
                    {uploading
                        ? 'Uploading and indexing...'
                        : 'Drag and drop your files here, or click to browse'
                    }
                </p>
                <p className="text-xs text-slate-500">Supported formats: PDF, TXT, MD, DOCX</p>
            </div>

            {/* Uploaded Files List */}
            <div>
                <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                    Uploaded Files
                    <span className="text-sm font-normal text-slate-500 bg-slate-800 px-2 py-0.5 rounded-full">
                        {files.length}
                    </span>
                </h2>

                {loadingList ? (
                    <div className="flex items-center justify-center py-12 text-slate-500">
                        <Loader className="w-6 h-6 animate-spin mr-2" />
                        Loading documents...
                    </div>
                ) : files.length === 0 ? (
                    <div className="text-center py-12 bg-slate-900/30 rounded-xl border border-slate-800 border-dashed">
                        <FileText className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                        <p className="text-slate-500">No documents uploaded yet</p>
                    </div>
                ) : (
                    <div className="grid gap-3">
                        {files.map((file) => (
                            <div
                                key={file.id}
                                className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex items-center justify-between group hover:border-slate-700 transition-colors"
                            >
                                <div className="flex items-center gap-4">
                                    <div className="w-10 h-10 bg-slate-800 rounded-lg flex items-center justify-center text-blue-400">
                                        <FileText className="w-5 h-5" />
                                    </div>
                                    <div>
                                        <h4 className="font-medium text-slate-200 truncate max-w-[300px]">{file.name}</h4>
                                        <div className="flex items-center gap-2 text-xs text-slate-500">
                                            <span>{formatFileSize(file.size)}</span>
                                            {file.status === 'indexed' && (
                                                <span className="flex items-center gap-1 text-emerald-500">
                                                    <CheckCircle className="w-3 h-3" /> Indexed
                                                </span>
                                            )}
                                            {file.status === 'uploading' && (
                                                <span className="flex items-center gap-1 text-blue-500">
                                                    <Loader className="w-3 h-3 animate-spin" /> Uploading...
                                                </span>
                                            )}
                                            {file.status === 'failed' && (
                                                <span className="flex items-center gap-1 text-red-500">
                                                    <AlertCircle className="w-3 h-3" /> Failed
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                </div>

                                <button
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        handleRemove(file.id);
                                    }}
                                    className="p-2 text-slate-500 hover:text-red-400 hover:bg-slate-800 rounded-lg transition-colors opacity-0 group-hover:opacity-100"
                                    title="Delete document"
                                >
                                    <Trash2 className="w-5 h-5" />
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
};

export default UploadPage;
