import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { ApiService } from '../../core/services/api.service';
import { Incidente } from '../../shared/models/dominio.model';

const PRIORIDAD_BADGE: Record<string, string> = {
  baja: 'badge-neutral',
  media: 'badge-info',
  alta: 'badge-warning',
  critica: 'badge-danger',
};

const ESTADO_BADGE: Record<string, string> = {
  reportado: 'badge-info',
  en_revision: 'badge-warning',
  asignado: 'badge-primary',
  en_atencion: 'badge-primary',
  resuelto: 'badge-success',
  cancelado: 'badge-neutral',
};

@Component({
  selector: 'app-incidentes',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Incidentes / Emergencias</h1>
        <p class="page-subtitle">Listado y trazabilidad de emergencias vehiculares.</p>
      </div>
      <a class="btn btn-primary" routerLink="/incidentes/nuevo">+ Reportar emergencia</a>
    </div>

    <div class="filters card">
      <select [(ngModel)]="estado" (change)="cargar()">
        <option value="">Todos los estados</option>
        <option value="reportado">Reportado</option>
        <option value="en_revision">En revisión</option>
        <option value="asignado">Asignado</option>
        <option value="en_atencion">En atención</option>
        <option value="resuelto">Resuelto</option>
        <option value="cancelado">Cancelado</option>
      </select>
      <select [(ngModel)]="prioridad" (change)="cargar()">
        <option value="">Todas las prioridades</option>
        <option value="baja">Baja</option>
        <option value="media">Media</option>
        <option value="alta">Alta</option>
        <option value="critica">Crítica</option>
      </select>
    </div>

    <table class="data-table">
      <thead>
        <tr>
          <th>#</th>
          <th>Título</th>
          <th>Categoría</th>
          <th>Prioridad</th>
          <th>Estado</th>
          <th>Confianza IA</th>
          <th>Reportado</th>
        </tr>
      </thead>
      <tbody>
        <tr *ngFor="let i of incidentes()">
          <td>#{{ i.id }}</td>
          <td>
            <strong>{{ i.titulo }}</strong>
            <div *ngIf="i.requiere_revision_manual" class="badge badge-warning" style="margin-top:4px">
              Revisión manual
            </div>
          </td>
          <td><span class="badge badge-neutral">{{ i.categoria }}</span></td>
          <td><span class="badge" [class]="prio(i.prioridad)">{{ i.prioridad }}</span></td>
          <td><span class="badge" [class]="est(i.estado)">{{ i.estado }}</span></td>
          <td>{{ i.confianza_ia != null ? (i.confianza_ia * 100 | number:'1.0-0') + '%' : '—' }}</td>
          <td>{{ i.creado_en | date:'short' }}</td>
        </tr>
        <tr *ngIf="!incidentes().length">
          <td colspan="7" style="text-align:center;padding:24px">Sin incidentes</td>
        </tr>
      </tbody>
    </table>
  `,
  styles: [
    `
      .filters { display:flex; gap:12px; margin-bottom:14px; }
      .filters select { padding:8px 10px; border-radius:8px; border:1px solid var(--color-border); }
    `,
  ],
})
export class IncidentesComponent {
  private api = inject(ApiService);
  incidentes = signal<Incidente[]>([]);
  estado = '';
  prioridad = '';

  constructor() {
    this.cargar();
  }

  cargar() {
    this.api
      .get<Incidente[]>('/incidentes', { estado: this.estado, prioridad: this.prioridad })
      .subscribe((res) => this.incidentes.set(res));
  }

  prio(p: string) { return PRIORIDAD_BADGE[p] || 'badge-neutral'; }
  est(e: string) { return ESTADO_BADGE[e] || 'badge-neutral'; }
}
