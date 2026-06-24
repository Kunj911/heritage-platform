export interface BaseResponse<T> {
  data: T;
  metadata: {
    request_id: string;
    correlation_id: string;
    timestamp: string;
  };
}

export interface ErrorDetails {
  field: string;
  issue: string;
}

export interface ErrorResponse {
  error: {
    code: string;
    message: string;
    details?: ErrorDetails[];
  };
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

export interface CursorPaginatedResponse<T> {
  items: T[];
  next_cursor: string | null;
  limit: number;
}
