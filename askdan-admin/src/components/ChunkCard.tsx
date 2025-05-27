import React from "react";
import { Chunk } from "../api/chunks";

interface ChunkCardProps {
  chunk: Chunk;
}

const ChunkCard: React.FC<ChunkCardProps> = ({ chunk }) => {
  return (
    <div className="rounded-xl p-6 shadow-lg bg-gradient-to-br from-blue-100 to-green-100 border border-blue-200 hover:shadow-xl transition-shadow duration-300">
      <div className="text-xs text-blue-900 font-bold mb-2 uppercase tracking-widest">
        Chunk ID: <span className="text-green-700">{chunk.id}</span>
      </div>

      <pre className="text-sm text-gray-900 font-mono bg-white bg-opacity-80 p-3 rounded-lg overflow-x-auto max-h-40 whitespace-pre-wrap shadow-inner">
        {chunk.text.slice(0, 500)}
      </pre>

      <div className="text-sm text-gray-700 mt-3">
        <div className="font-semibold text-blue-800 mb-1">Metadata:</div>
        {Object.entries(chunk.metadata || {}).map(([key, value]) => (
          <div key={key} className="inline-block mr-4 mb-1 bg-green-200 text-green-900 px-2 py-1 rounded-full text-xs font-medium shadow-sm">
            {key}: {String(value)}
          </div>
        ))}
      </div>

      <div className="text-xs text-right text-blue-500 mt-4 italic">
        Embedding size: {chunk.embedding_size}
      </div>
    </div>
  );
};

export default ChunkCard;
