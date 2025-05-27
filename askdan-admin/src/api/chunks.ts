import axios from "axios";

export interface Chunk {
  id: string;
  text: string;
  metadata: Record<string, any>;
  embedding_size: number;
}

export interface ChunkResponse {
  chunks: Chunk[];
  total: number;
  hasNext: boolean;
  limit: number;
  offset: number;
}

export interface ChunkQueryParams {
  q?: string;
  file?: string;
  type?: string;
  name?: string;
  offset?: number;
  limit?: number;
}

export async function fetchChunks(params: ChunkQueryParams): Promise<ChunkResponse> {
  const queryParams: Record<string, any> = {
    offset: params.offset ?? 0,
    limit: params.limit ?? 10,
  };

  if (params.q) queryParams.q = params.q;
  if (params.file) queryParams.file = params.file;
  if (params.type) queryParams.type = params.type;
  if (params.name) queryParams.Name = params.name; // match FastAPI alias

  console.log("🛰️ Sending request with:", queryParams);

  const response = await axios.get<ChunkResponse>("http://localhost:8001/chunks", {
    params: queryParams,
  });

  console.log("✅ Response:", response.data);
  return response.data;
}

