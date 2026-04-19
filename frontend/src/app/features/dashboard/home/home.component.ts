import { CommonModule } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';

import { ApiService } from '../../../core/services/api.service';
import { AuthService } from '../../../core/services/auth.service';
import { ReporteGeneral } from '../../../shared/models/dominio.model';

interface KpiCard {
  label: string;
  value: string | number;
  hint?: string;
  color: 'primary' | 'success' | 'warning' | 'danger' | 'info';
}

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule],
  template: `
    <h1 class="page-title">Panel principal</h1>
    <p class="page-subtitle">Resumen del estado actual del sistema.</p>

    <div *ngIf="error()" class="alert alert-info">
      {{ error() }}
    </div>

    <div class="grid grid-cards">
      <div *ngFor="let k of kpis()" class="card kpi" [class]="'kpi-' + k.color">
        <div class="label">{{ k.label }}</div>
        <div class="value">{{ k.value }}</div>
        <div class="hint" *ngIf="k.hint">{{ k.hint }}</div>
      </div>
    </div>

    <div class="grid two" *ngIf="reporte()">
      <div class="card">
        <h3>Incidentes por estado</h3>
        <ul class="rows">
          <li *ngFor="let kv of estadosIncidentes()">
            <span>{{ kv[0] }}</span>
            <strong>{{ kv[1] }}</strong>
          </li>
        </ul>
      </div>
      <div class="card">
        <h3>Pagos por método</h3>
        <ul class="rows">
          <li *ngFor="let kv of pagosMetodo()">
            <span>{{ kv[0] }}</span>
            <strong>{{ kv[1] }}</strong>
          </li>
        </ul>
      </div>
    </div>

    <div class="card welcome" *ngIf="!isAdmin()">
      <h3>Hola, {{ auth.currentUser()?.nombre_completo }} 👋</h3>
      <p>
        Estás en tu panel de <strong>{{ auth.rol() }}</strong>. Usa el menú lateral para acceder a tus funciones.
      </p>
    </div>
  `,
  styles: [
    `
      .grid.two { grid-template-columns: 1fr 1fr; margin-top: 22px; }
      .kpi { display: flex; flex-direction: column; gap: 4px; }
      .kpi .label { font-size: 12px; color: var(--color-text-soft); text-transform: uppercase; letter-spacing: .04em; }
      .kpi .value { font-size: 28px; font-weight: 700; }
      .kpi .hint { font-size: 11px; color: var(--color-text-muted); }
      .kpi-primary { border-left: 4px solid var(--color-primary); }
      .kpi-success { border-left: 4px solid var(--color-success); }
      .kpi-warning { border-left: 4px solid var(--color-warning); }
      .kpi-danger { border-left: 4px solid var(--color-danger); }
      .kpi-info { border-left: 4px solid var(--color-info); }
      .rows { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
      .rows li { display: flex; justify-content: space-between; padding: 8px 12px; background: var(--color-surface-soft); border-radius: 8px; }
      .welcome { margin-top: 24px; }
      @media (max-width: 720px) { .grid.two { grid-template-columns: 1fr; } }
    `,
  ],
})
export class HomeComponent {
  auth = inject(AuthService);
  private api = inject(ApiService);

  reporte = signal<ReporteGeneral | null>(null);
  error = signal<string | null>(null);

  isAdmin = computed(() => this.auth.hasRole('Administrador'));

  kpis = computed<KpiCard[]>(() => {
    const r = this.reporte();
    if (!r) {
      return [
        { label: 'Sesión', value: this.auth.rol() ?? '-', color: 'primary' },
        { label: 'Permisos', value: this.auth.permisos().length, color: 'info' },
      ];
    }
    return [
      { label: 'Incidentes totales', value: r.incidentes.total, color: 'primary' },
      { label: 'Requieren revisión', value: r.incidentes.requieren_revision, color: 'warning', hint: 'Confianza IA baja' },
      { label: 'Talleres activos', value: r.talleres.activos, color: 'success', hint: `${r.talleres.total_talleres} totales` },
      { label: 'Tiempo promedio', value: `${r.tiempos.tiempo_promedio_min} min`, color: 'info' },
      { label: 'Pagado (Bs)', value: r.pagos.total_pagado.toFixed(2), color: 'success' },
      { label: 'Pendiente (Bs)', value: r.pagos.total_pendiente.toFixed(2), color: 'danger' },
    ];
  });

  estadosIncidentes = computed(() => Object.entries(this.reporte()?.incidentes.por_estado ?? {}));
  pagosMetodo = computed(() => Object.entries(this.reporte()?.pagos.pagos_por_metodo ?? {}));

  constructor() {
    if (this.isAdmin()) {
      this.api.get<ReporteGeneral>('/reportes/general').subscribe({
        next: (r) => this.reporte.set(r),
        error: () => this.error.set('No se pudieron cargar las métricas generales.'),
      });
    }
  }
}
