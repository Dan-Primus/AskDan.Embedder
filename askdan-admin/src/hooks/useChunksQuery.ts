import { useQuery } from "@tanstack/react-query";
import { fetchChunks, ChunkResponse, ChunkQueryParams } from "../api/chunks";

export function useChunksQuery(params: ChunkQueryParams) {
  return useQuery<ChunkResponse, Error>({
    queryKey: ["chunks", params],
    queryFn: () => fetchChunks(params),
    staleTime: 1000 * 10, // cache results for 10 seconds
  });
}


//const { data, isLoading, isError } = useChunksQuery({ file, type, q, name });
