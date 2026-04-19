import { HttpClient } from '@angular/common/http';
import { Injectable, computed, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';

import { environment } from '../../../environments/environment';
import { AuthenticatedUser, LoginRequest, TokenResponse } from '../../shared/models/auth.model';

const TOKEN_KEY = 'av_token';
const USER_KEY = 'av_user';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly api = `${environment.apiUrl}/auth`;

  readonly currentUser = signal<AuthenticatedUser | null>(this.readUser());
  readonly isAuthenticated = computed(() => !!this.currentUser());
  readonly rol = computed(() => this.currentUser()?.rol ?? null);
  readonly permisos = computed(() => this.currentUser()?.permisos ?? []);

  constructor(private http: HttpClient, private router: Router) {}

  login(payload: LoginRequest): Observable<TokenResponse> {
    return this.http.post<TokenResponse>(`${this.api}/login`, payload).pipe(
      tap((res) => {
        localStorage.setItem(TOKEN_KEY, res.access_token);
        localStorage.setItem(USER_KEY, JSON.stringify(res.user));
        this.currentUser.set(res.user);
      })
    );
  }

  logout(redirect = true): void {
    if (this.isDemoMode()) {
      this.cleanup(redirect);
      return;
    }
    this.http.post(`${this.api}/logout`, {}).subscribe({
      next: () => this.cleanup(redirect),
      error: () => this.cleanup(redirect),
    });
  }

  /**
   * Activa una sesión simulada (sin backend) para recorrer toda la UI.
   * Crea un usuario "demo" con rol Administrador y todos los permisos.
   */
  enterDemoMode(rol: 'Administrador' | 'Cliente' | 'Taller' | 'Tecnico' = 'Administrador'): void {
    const fakeUser: AuthenticatedUser = {
      id: 0,
      username: 'demo',
      email: 'demo@ayudavehicular.local',
      nombre_completo: `Usuario Demo (${rol})`,
      rol,
      permisos: [
        'usuarios.gestionar',
        'roles.gestionar',
        'bitacora.consultar',
        'vehiculos.gestionar',
        'incidentes.reportar',
        'incidentes.gestionar',
        'solicitudes.gestionar',
        'talleres.gestionar',
        'reportes.consultar',
        'comunicaciones.usar',
        'pagos.gestionar',
      ],
      ultimo_login: new Date().toISOString(),
    };
    localStorage.setItem(TOKEN_KEY, 'demo-token');
    localStorage.setItem(USER_KEY, JSON.stringify(fakeUser));
    localStorage.setItem('av_demo', '1');
    this.currentUser.set(fakeUser);
  }

  isDemoMode(): boolean {
    return localStorage.getItem('av_demo') === '1';
  }

  private cleanup(redirect: boolean) {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    localStorage.removeItem('av_demo');
    this.currentUser.set(null);
    if (redirect) {
      this.router.navigate(['/login']);
    }
  }

  getToken(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  }

  hasRole(...roles: string[]): boolean {
    const r = this.rol();
    return r != null && roles.includes(r);
  }

  hasPermission(code: string): boolean {
    return this.permisos().includes(code);
  }

  private readUser(): AuthenticatedUser | null {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? (JSON.parse(raw) as AuthenticatedUser) : null;
  }
}
