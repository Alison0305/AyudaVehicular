import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { AuthService } from '../../core/services/auth.service';
import { Asignacion } from '../../shared/models/dominio.model';

const ESTADO_BADGE: Record<string, string> = {
  propuesta: 'badge-info',
  pendiente: 'badge-warning',
  aceptada: 'badge-primary',
  en_camino: 'badge-primary',
  en_sitio: 'badge-primary',
  completada: 'badge-success',
  rechazada: 'badge-danger',
  cancelada: 'badge-neutral',
};

const ACCIONES_POR_ESTADO: Record<string, { estado: string; label: string }[]> = {
  pendiente: [
    { estado: 'aceptada', label: 'Aceptar' },
    { estado: 'rechazada', label: 'Rechazar' },
  ],
  aceptada: [{ estado: 'en_camino', label: 'En camino' }],
  en_camino: [{ estado: 'en_sitio', label: 'Llegué al sitio' }],
  en_sitio: [{ estado: 'completada', label: 'Marcar completada' }],
};

@Component({
  selector: 'app-solicitudes',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Solicitudes</h1>
        <p class="page-subtitle">Asignaciones de talleres y técnicos a incidentes.</p>
      </div>
      <select [(ngModel)]="estado" (change)="cargar()" style="padding:8px 10px; border-radius:8px; border:1px solid var(--color-border)">
        <option value="">Todos los estados</option>
        <option *ngFor="let e of estados" [value]="e">{{ e }}</option>
      </select>
    </div>

    <div *ngIf="errorMsg()" class="alert alert-error">{{ errorMsg() }}</div>

    <table class="data-table">
      <thead>
        <tr>
          <th>#</th>
          <th>Incidente</th>
          <th>Taller</th>
          <th>Técnico</th>
          <th>Estado</th>
          <th>Score</th>
          <th>Distancia</th>
          <th>Acciones</th>
        </tr>
      </thead>
      <tbody>
        <tr *ngFor="let a of solicitudes()">
          <td>#{{ a.id }}</td>
          <td>#{{ a.incidente_id }}</td>
          <td>{{ a.taller_id }}</td>
          <td>{{ a.tecnico_id || '—' }}</td>
          <td><span class="badge" [class]="badge(a.estado)">{{ a.estado }}</span></td>
          <td>{{ a.score_asignacion ?? '—' }}</td>
          <td>{{ a.distancia_km != null ? (a.distancia_km + ' km') : '—' }}</td>
          <td>
            <ng-container *ngFor="let act of acciones(a.estado)">
              <button class="btn btn-outline" style="margin-right:6px" (click)="cambiar(a, act.estado)">
                {{ act.label }}
              </button>
            </ng-container>
          </td>
        </tr>
        <tr *ngIf="!solicitudes().length">
          <td colspan="8" style="text-align:center; padding:24px">Sin solicitudes</td>
        </tr>
      </tbody>
    </table>
  `,
})
export class SolicitudesComponent {
  private api = inject(ApiService);
  auth = inject(AuthService);

  solicitudes = signal<Asignacion[]>([]);
  errorMsg = signal<string | null>(null);
  estado = '';
  estados = ['pendiente', 'aceptada', 'en_camino', 'en_sitio', 'completada', 'rechazada', 'cancelada'];

  constructor() {
    this.cargar();
  }

  cargar() {
    this.api.get<Asignacion[]>('/solicitudes', { estado: this.estado }).subscribe((r) => this.solicitudes.set(r));
  }

  badge(e: string) { return ESTADO_BADGE[e] ?? 'badge-neutral'; }

  acciones(e: string) {
    if (this.auth.hasRole('Cliente')) return [];
    return ACCIONES_POR_ESTADO[e] || [];
  }

  cambiar(a: Asignacion, nuevo: string) {
    const motivo = nuevo === 'rechazada' ? prompt('Motivo de rechazo:') ?? '' : '';
    this.api
      .post<Asignacion>(`/solicitudes/${a.id}/estado`, { nuevo_estado: nuevo, motivo_rechazo: motivo })
      .subscribe({
        next: () => this.cargar(),
        error: (err) => this.errorMsg.set(err?.error?.detail ?? 'No se pudo cambiar el estado'),
      });
  }
}
