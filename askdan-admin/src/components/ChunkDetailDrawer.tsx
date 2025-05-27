import React from "react";
import { Chunk } from "../api/chunks";

interface ChunkDetailDrawerProps {
  chunk: Chunk;
  onClose: () => void;
}

const ChunkDetailDrawer: React.FC<ChunkDetailDrawerProps> = ({ chunk, onClose }) => {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 flex justify-end z-50">
      <div className="w-full max-w-xl h-full bg-white shadow-xl p-6 overflow-y-auto">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold text-blue-900">Chunk Detail</h2>
          <button
            onClick={onClose}
            className="text-sm text-blue-600 hover:text-blue-800 font-semibold"
          >
            ✕ Close
          </button>
        </div>

        <div className="text-xs text-blue-700 mb-2">
          <strong>ID:</strong> {chunk.id}
        </div>

        <div className="mb-4">
          <h3 className="text-sm font-medium text-gray-700 mb-1">Text:</h3>
          <pre className="text-sm bg-gray-50 border p-3 rounded max-h-96 overflow-auto whitespace-pre-wrap">
            {chunk.text}
          </pre>
        </div>

        <div className="mb-4">
          <h3 className="text-sm font-medium text-gray-700 mb-2">Metadata:</h3>
          <ul className="text-sm text-gray-800 space-y-1">
            {Object.entries(chunk.metadata || {}).map(([key, value]) => (
              <li key={key}>
                <strong>{key}:</strong> {String(value)}
              </li>
            ))}
          </ul>
        </div>

        <div className="text-xs text-gray-500 italic">
          Embedding size: {chunk.embedding_size}
        </div>
      </div>
    </div>
  );
};

export default ChunkDetailDrawer;
