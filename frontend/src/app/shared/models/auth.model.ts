export interface AuthenticatedUser {
  id: number;
  username: string;
  email: string;
  nombre_completo: string;
  rol: string | null;
  permisos: string[];
  ultimo_login: string | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: AuthenticatedUser;
}

export interface LoginRequest {
  username: string;
  password: string;
}
