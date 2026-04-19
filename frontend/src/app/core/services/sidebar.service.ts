import { Injectable } from '@angular/core';

export interface MenuItem {
  label: string;
  icon: string;
  route: string;
  roles?: string[];
}

const ALL_MENU: MenuItem[] = [
  { label: 'Inicio', icon: '🏠', route: '/dashboard', roles: ['Administrador', 'Cliente', 'Taller', 'Tecnico'] },
  { label: 'Usuarios', icon: '👥', route: '/usuarios', roles: ['Administrador'] },
  { label: 'Roles y permisos', icon: '🔐', route: '/roles-permisos', roles: ['Administrador'] },
  { label: 'Bitácora', icon: '📜', route: '/bitacora', roles: ['Administrador'] },
  { label: 'Reportes', icon: '📊', route: '/reportes', roles: ['Administrador'] },
  { label: 'Talleres y técnicos', icon: '🛠️', route: '/talleres', roles: ['Administrador', 'Taller'] },
  { label: 'Solicitudes', icon: '📥', route: '/solicitudes', roles: ['Taller', 'Administrador'] },
  { label: 'Solicitudes asignadas', icon: '🧾', route: '/solicitudes', roles: ['Tecnico'] },
  { label: 'Vehículos', icon: '🚗', route: '/vehiculos', roles: ['Cliente'] },
  { label: 'Reportar emergencia', icon: '🚨', route: '/incidentes/nuevo', roles: ['Cliente'] },
  { label: 'Mis solicitudes', icon: '📨', route: '/solicitudes', roles: ['Cliente'] },
  { label: 'Incidentes', icon: '⚠️', route: '/incidentes', roles: ['Administrador', 'Cliente', 'Taller', 'Tecnico'] },
  { label: 'Comunicación', icon: '💬', route: '/comunicaciones', roles: ['Taller', 'Tecnico', 'Cliente', 'Administrador'] },
  { label: 'Pagos', icon: '💳', route: '/pagos', roles: ['Cliente', 'Administrador', 'Taller'] },
  { label: 'Historial', icon: '📚', route: '/incidentes', roles: ['Cliente', 'Taller'] },
  { label: 'Perfil', icon: '👤', route: '/perfil', roles: ['Administrador', 'Cliente', 'Taller', 'Tecnico'] },
];

@Injectable({ providedIn: 'root' })
export class SidebarService {
  buildForRole(rol: string | null): MenuItem[] {
    if (!rol) {
      return [];
    }
    const seen = new Set<string>();
    const result: MenuItem[] = [];
    for (const item of ALL_MENU) {
      if (!item.roles || item.roles.includes(rol)) {
        const key = `${item.label}|${item.route}`;
        if (!seen.has(key)) {
          seen.add(key);
          result.push(item);
        }
      }
    }
    return result;
  }
}
