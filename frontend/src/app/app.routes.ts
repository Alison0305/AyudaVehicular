import { Routes } from '@angular/router';

import { authGuard } from './core/guards/auth.guard';
import { roleGuard } from './core/guards/role.guard';

export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
  },
  {
    path: '',
    loadComponent: () =>
      import('./layout/dashboard-layout/dashboard-layout.component').then((m) => m.DashboardLayoutComponent),
    canActivate: [authGuard],
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'dashboard' },
      {
        path: 'dashboard',
        loadComponent: () => import('./features/dashboard/home/home.component').then((m) => m.HomeComponent),
      },
      {
        path: 'perfil',
        loadComponent: () => import('./features/profiles/perfil.component').then((m) => m.PerfilComponent),
      },
      {
        path: 'usuarios',
        canActivate: [roleGuard('Administrador')],
        loadComponent: () => import('./features/users/usuarios.component').then((m) => m.UsuariosComponent),
      },
      {
        path: 'roles-permisos',
        canActivate: [roleGuard('Administrador')],
        loadComponent: () =>
          import('./features/roles-permissions/roles-permisos.component').then((m) => m.RolesPermisosComponent),
      },
      {
        path: 'bitacora',
        canActivate: [roleGuard('Administrador')],
        loadComponent: () => import('./features/audit/bitacora.component').then((m) => m.BitacoraComponent),
      },
      {
        path: 'reportes',
        canActivate: [roleGuard('Administrador')],
        loadComponent: () => import('./features/reports/reportes.component').then((m) => m.ReportesComponent),
      },
      {
        path: 'vehiculos',
        loadComponent: () => import('./features/vehicles/vehiculos.component').then((m) => m.VehiculosComponent),
      },
      {
        path: 'incidentes',
        loadComponent: () => import('./features/incidents/incidentes.component').then((m) => m.IncidentesComponent),
      },
      {
        path: 'incidentes/nuevo',
        loadComponent: () =>
          import('./features/incidents/incidente-nuevo.component').then((m) => m.IncidenteNuevoComponent),
      },
      {
        path: 'solicitudes',
        loadComponent: () => import('./features/requests/solicitudes.component').then((m) => m.SolicitudesComponent),
      },
      {
        path: 'talleres',
        canActivate: [roleGuard('Administrador', 'Taller')],
        loadComponent: () => import('./features/workshops/talleres.component').then((m) => m.TalleresComponent),
      },
      {
        path: 'comunicaciones',
        loadComponent: () =>
          import('./features/communications/comunicaciones.component').then((m) => m.ComunicacionesComponent),
      },
      {
        path: 'pagos',
        loadComponent: () => import('./features/payments/pagos.component').then((m) => m.PagosComponent),
      },
    ],
  },
  { path: '**', redirectTo: '' },
];
