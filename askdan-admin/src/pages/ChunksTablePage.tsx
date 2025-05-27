import React, { useState } from "react";
//import { useQuery } from "@tanstack/react-query";
//import axios from "axios";
import ChunkCard from "../components/ChunkCard";
import { useChunksQuery } from "../hooks/useChunksQuery";
import ChunkDetailDrawer from "../components/ChunkDetailDrawer";
export {};


interface Chunk {
  id: string;
  text: string;
  metadata: Record<string, any>;
  embedding_size: number;
}

interface ChunkResponse {
  chunks: Chunk[];
  total: number;
  hasNext: boolean;
  limit: number;
  offset: number;
}

export default function ChunksTablePage() {
  const [query, setQuery] = useState("");
  const [file, setFile] = useState("");
  const [type, setType] = useState("");
  const [name, setName] = useState("");
  const [offset, setOffset] = useState(0);
  const [selectedChunk, setSelectedChunk] = useState<Chunk | null>(null);
  const limit = 10;

  const { data, isLoading, isError } = useChunksQuery({
    file,
    type,
    name,
    q: query,
    offset,
    limit,
    });

  const chunks = data?.chunks || [];

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">ChromaBD Browser</h1>

      <div className="grid grid-cols-4 gap-4 mb-6">
        <input
          className="border p-2 rounded"
          placeholder="Full-text search..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <input
          className="border p-2 rounded"
          placeholder="File name..."
          value={file}
          onChange={(e) => setFile(e.target.value)}
        />
        <input
          className="border p-2 rounded"
          placeholder="Type (class, function, etc)"
          value={type}
          onChange={(e) => setType(e.target.value)}
        />
        <input
          className="border p-2 rounded"
          placeholder="Name (method or class)"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
      </div>

      {isLoading && <p>Loading chunks...</p>}
      {isError && <p className="text-red-500">Failed to load chunks.</p>}

      {!isLoading && !isError && (
        <div className="space-y-4">
          {chunks.map((chunk) => (
              <div key={chunk.id} onClick={() => setSelectedChunk(chunk)} className="cursor-pointer"> {/* for Detail */}
                <ChunkCard chunk={chunk} />
              </div>
            ))}

            {chunks.length === 0 && (
              <div className="text-gray-600 italic">No chunks found matching your criteria.</div>
            )}

            

          <div className="flex justify-between mt-4">
            <button
              className="px-4 py-2 bg-gray-200 rounded disabled:opacity-50"
              disabled={offset === 0}
              onClick={() => setOffset(offset - limit)}
            >
              Previous
            </button>
            <button
              className="px-4 py-2 bg-gray-200 rounded disabled:opacity-50"
              disabled={!data?.hasNext}
              onClick={() => setOffset(offset + limit)}
            >
              Next
            </button>
          </div>
        </div>
      )}
        {selectedChunk && ( // for Detail
        <ChunkDetailDrawer
          chunk={selectedChunk}
          onClose={() => setSelectedChunk(null)}
        />
      )}
    </div>
  );
}